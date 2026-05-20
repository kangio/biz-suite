
from datetime import date
from decimal import Decimal

from django.utils.dateparse import parse_date
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.documents.models import BusinessDocument
from apps.finance.models import InvoiceRecord, PaymentRecord
from apps.partners.models import Customer, Supplier


def money(value):
    return f"{Decimal(value or 0):.2f}"


def parse_optional_date(value):
    if not value:
        return None
    return parse_date(value)


def in_range(value: date, start_date: date | None, end_date: date | None):
    if start_date and value < start_date:
        return False
    if end_date and value > end_date:
        return False
    return True


def empty_reconciliation_summary():
    return {
        "opening_balance": money(0),
        "period_sales": money(0),
        "period_invoice": money(0),
        "period_receipt": money(0),
        "ending_balance": money(0),
    }


def append_opening_row(rows, opening_balance, start_date):
    rows.sort(key=lambda row: (row["sort_date"], row["sort_order"], row["document_no"]))

    opening_row_date = start_date
    if not opening_row_date and rows:
        opening_row_date = rows[0]["sort_date"]

    return [
        {
            "date": opening_row_date.isoformat() if opening_row_date else "",
            "business_type": "期初结余",
            "document_no": "",
            "item_name": "",
            "spec": "",
            "unit": "",
            "debit_quantity": "",
            "debit_unit_price": "",
            "debit_amount": "",
            "invoice_amount": "",
            "credit_amount": "",
            "direction": "平",
            "balance": money(opening_balance),
            "remark": "起算结余",
        }
    ]


def finalize_reconciliation_rows(rows, opening_balance, start_date):
    balance = opening_balance
    output_rows = append_opening_row(rows, opening_balance, start_date)

    for row in rows:
        balance += Decimal(row["debit_amount"] or 0)
        balance -= Decimal(row["credit_amount"] or 0)
        row["balance"] = money(balance)
        row.pop("sort_date")
        row.pop("sort_order")
        output_rows.append(row)

    return output_rows, balance


@api_view(["GET"])
@permission_classes([AllowAny])
def customer_reconciliation(request):
    customer_id = request.query_params.get("customer_id")
    start_date = parse_optional_date(request.query_params.get("start_date"))
    end_date = parse_optional_date(request.query_params.get("end_date"))
    balance_basis = request.query_params.get("basis")
    if balance_basis not in {"delivery", "invoice"}:
        balance_basis = "delivery"

    if not customer_id:
        return Response({"summary": empty_reconciliation_summary(), "rows": []})

    documents = BusinessDocument.objects.filter(
        document_type=BusinessDocument.DocumentType.FINISHED_SALE_OUT,
    ).prefetch_related("lines")
    payments = PaymentRecord.objects.filter(
        payment_type=PaymentRecord.PaymentType.RECEIVE,
    )
    invoices = InvoiceRecord.objects.all()

    documents = documents.filter(customer_id=customer_id)
    payments = payments.filter(customer_id=customer_id)
    invoices = invoices.filter(customer_id=customer_id)

    base_opening_balance = (
        Customer.objects.filter(id=customer_id)
        .values_list("opening_balance", flat=True)
        .first()
    )
    opening_balance = Decimal(base_opening_balance or 0)
    rows = []
    period_sales = Decimal("0")
    period_invoice = Decimal("0")
    period_receipt = Decimal("0")

    for document in documents:
        for line in document.lines.all():
            amount = Decimal(line.amount or 0)
            if start_date and document.document_date < start_date:
                if balance_basis == "delivery":
                    opening_balance += amount
                continue
            if not in_range(document.document_date, start_date, end_date):
                continue
            period_sales += amount
            affects_balance = balance_basis == "delivery"
            rows.append(
                {
                    "sort_date": document.document_date,
                    "sort_order": 10,
                    "date": document.document_date.isoformat(),
                    "business_type": "销售",
                    "document_no": document.document_no,
                    "item_name": line.item_name,
                    "spec": line.spec,
                    "unit": line.unit,
                    "debit_quantity": str(line.quantity),
                    "debit_unit_price": money(line.unit_price),
                    "debit_amount": money(amount) if affects_balance else "",
                    "invoice_amount": "",
                    "credit_amount": "",
                    "direction": "借" if affects_balance else "平",
                    "balance": "",
                    "remark": line.remark or document.remark,
                }
            )

    for payment in payments:
        amount = Decimal(payment.amount or 0)
        if start_date and payment.payment_date < start_date:
            opening_balance -= amount
            continue
        if not in_range(payment.payment_date, start_date, end_date):
            continue
        period_receipt += amount
        rows.append(
            {
                "sort_date": payment.payment_date,
                "sort_order": 30,
                "date": payment.payment_date.isoformat(),
                "business_type": "收款",
                "document_no": payment.payment_no,
                "item_name": "",
                "spec": "",
                "unit": "",
                "debit_quantity": "",
                "debit_unit_price": "",
                "debit_amount": "",
                "invoice_amount": "",
                "credit_amount": money(amount),
                "direction": "贷",
                "balance": "",
                "remark": " ".join(
                    part
                    for part in [
                        payment.account,
                        payment.payment_method,
                        payment.remark,
                    ]
                    if part
                ),
            }
        )

    for invoice in invoices:
        amount = Decimal(invoice.amount or 0)
        if start_date and invoice.invoice_date < start_date:
            if balance_basis == "invoice":
                opening_balance += amount
            continue
        if not in_range(invoice.invoice_date, start_date, end_date):
            continue
        period_invoice += amount
        affects_balance = balance_basis == "invoice"
        rows.append(
            {
                "sort_date": invoice.invoice_date,
                "sort_order": 20,
                "date": invoice.invoice_date.isoformat(),
                "business_type": "开票",
                "document_no": invoice.record_no,
                "item_name": invoice.business_document.document_no
                if invoice.business_document
                else "",
                "spec": "",
                "unit": "",
                "debit_quantity": "",
                "debit_unit_price": "",
                "debit_amount": money(amount) if affects_balance else "",
                "invoice_amount": money(amount),
                "credit_amount": "",
                "direction": "借" if affects_balance else "平",
                "balance": "",
                "remark": " ".join(
                    part
                    for part in [
                        invoice.get_invoice_type_display(),
                        invoice.invoice_no,
                        invoice.remark,
                    ]
                    if part
                ),
            }
        )

    output_rows, balance = finalize_reconciliation_rows(rows, opening_balance, start_date)

    return Response(
        {
            "summary": {
                "opening_balance": money(opening_balance),
                "period_sales": money(period_sales),
                "period_invoice": money(period_invoice),
                "period_receipt": money(period_receipt),
                "ending_balance": money(balance),
            },
            "rows": output_rows,
        }
    )


@api_view(["GET"])
@permission_classes([AllowAny])
def supplier_reconciliation(request):
    supplier_id = request.query_params.get("supplier_id")
    start_date = parse_optional_date(request.query_params.get("start_date"))
    end_date = parse_optional_date(request.query_params.get("end_date"))

    if not supplier_id:
        return Response({"summary": empty_reconciliation_summary(), "rows": []})

    documents = BusinessDocument.objects.filter(
        document_type__in=[
            BusinessDocument.DocumentType.RAW_PURCHASE_IN,
            BusinessDocument.DocumentType.FINISHED_PRODUCTION_IN,
        ],
        supplier_id=supplier_id,
    ).prefetch_related("lines")
    payments = PaymentRecord.objects.filter(
        payment_type=PaymentRecord.PaymentType.PAY,
        supplier_id=supplier_id,
    )

    base_opening_balance = (
        Supplier.objects.filter(id=supplier_id)
        .values_list("opening_balance", flat=True)
        .first()
    )
    opening_balance = Decimal(base_opening_balance or 0)
    rows = []
    period_purchase = Decimal("0")
    period_payment = Decimal("0")

    for document in documents:
        for line in document.lines.all():
            amount = Decimal(line.amount or 0)
            if start_date and document.document_date < start_date:
                opening_balance += amount
                continue
            if not in_range(document.document_date, start_date, end_date):
                continue
            period_purchase += amount
            rows.append(
                {
                    "sort_date": document.document_date,
                    "sort_order": 10,
                    "date": document.document_date.isoformat(),
                    "business_type": "采购",
                    "document_no": document.document_no,
                    "item_name": line.item_name,
                    "spec": line.spec,
                    "unit": line.unit,
                    "debit_quantity": str(line.quantity),
                    "debit_unit_price": money(line.unit_price),
                    "debit_amount": money(amount),
                    "invoice_amount": "",
                    "credit_amount": "",
                    "direction": "借",
                    "balance": "",
                    "remark": line.remark or document.remark,
                }
            )

    for payment in payments:
        amount = Decimal(payment.amount or 0)
        if start_date and payment.payment_date < start_date:
            opening_balance -= amount
            continue
        if not in_range(payment.payment_date, start_date, end_date):
            continue
        period_payment += amount
        rows.append(
            {
                "sort_date": payment.payment_date,
                "sort_order": 30,
                "date": payment.payment_date.isoformat(),
                "business_type": "付款",
                "document_no": payment.payment_no,
                "item_name": "",
                "spec": "",
                "unit": "",
                "debit_quantity": "",
                "debit_unit_price": "",
                "debit_amount": "",
                "invoice_amount": "",
                "credit_amount": money(amount),
                "direction": "贷",
                "balance": "",
                "remark": " ".join(
                    part
                    for part in [
                        payment.account,
                        payment.payment_method,
                        payment.remark,
                    ]
                    if part
                ),
            }
        )

    output_rows, balance = finalize_reconciliation_rows(rows, opening_balance, start_date)

    return Response(
        {
            "summary": {
                "opening_balance": money(opening_balance),
                "period_sales": money(period_purchase),
                "period_invoice": money(0),
                "period_receipt": money(period_payment),
                "ending_balance": money(balance),
            },
            "rows": output_rows,
        }
    )
