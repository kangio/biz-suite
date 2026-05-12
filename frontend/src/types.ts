export interface BusinessDocument {
  id: number;
  document_no: string;
  document_type: string;
  document_type_label: string;
  document_date: string;
  partner_name: string;
  total_amount: string;
  status: string;
  status_label: string;
  remark: string;
  lines?: BusinessDocumentLine[];
}

export interface BusinessDocumentLine {
  id?: number;
  line_no: number;
  warehouse: string;
  business_type: string;
  item_code: string;
  item_name: string;
  spec: string;
  unit: string;
  unit_price: number;
  quantity: number;
  discount_rate: number;
  amount: number;
  remark: string;
}

export interface PaymentRecord {
  id: number;
  payment_no: string;
  payment_type: string;
  payment_type_label: string;
  payment_date: string;
  partner_code: string;
  partner_name: string;
  amount: string;
  account: string;
  payment_method: string;
  remark: string;
}
