import { createRouter, createWebHistory } from "vue-router";

import DashboardView from "./views/DashboardView.vue";
import DocumentEntryView from "./views/DocumentEntryView.vue";
import DocumentFormView from "./views/DocumentFormView.vue";
import DocumentPrintView from "./views/DocumentPrintView.vue";
import MasterDataView from "./views/MasterDataView.vue";
import PaymentEntryView from "./views/PaymentEntryView.vue";
import ReportQueryView from "./views/ReportQueryView.vue";

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: "/",
      name: "dashboard",
      component: DashboardView
    },
    {
      path: "/documents/new",
      name: "document-new",
      component: DocumentFormView
    },
    {
      path: "/documents/:id/print",
      name: "document-print",
      component: DocumentPrintView
    },
    {
      path: "/master-data/customers",
      name: "master-data-customers",
      component: MasterDataView,
      props: { title: "客户管理", entityType: "customer" }
    },
    {
      path: "/master-data/suppliers",
      name: "master-data-suppliers",
      component: MasterDataView,
      props: { title: "供应商管理", entityType: "supplier" }
    },
    {
      path: "/master-data/raw-materials",
      name: "master-data-raw-materials",
      component: MasterDataView,
      props: { title: "原料管理", entityType: "raw_material" }
    },
    {
      path: "/master-data/finished-goods",
      name: "master-data-finished-goods",
      component: MasterDataView,
      props: { title: "成品管理", entityType: "finished_good" }
    },
    {
      path: "/master-data/warehouses",
      name: "master-data-warehouses",
      component: MasterDataView,
      props: { title: "仓库管理", entityType: "warehouse" }
    },
    {
      path: "/master-data/employees",
      name: "master-data-employees",
      component: MasterDataView,
      props: { title: "员工管理", entityType: "employee" }
    },
    {
      path: "/purchase/raw-in",
      name: "purchase-raw-in",
      component: DocumentEntryView,
      props: { title: "原料进货", documentType: "raw_purchase_in" }
    },
    {
      path: "/purchase/finished-in",
      name: "purchase-finished-in",
      component: DocumentEntryView,
      props: { title: "成品入库", documentType: "finished_production_in" }
    },
    {
      path: "/sales/raw-consumption",
      name: "sales-raw-consumption",
      component: DocumentEntryView,
      props: { title: "原料消耗", documentType: "raw_sale_out" }
    },
    {
      path: "/sales/finished-sale",
      name: "sales-finished-sale",
      component: DocumentEntryView,
      props: { title: "成品销售", documentType: "finished_sale_out" }
    },
    {
      path: "/payments/receipts",
      name: "payments-receipts",
      component: PaymentEntryView,
      props: { title: "收款录入", paymentType: "receive" }
    },
    {
      path: "/payments/payables",
      name: "payments-payables",
      component: PaymentEntryView,
      props: { title: "付款录入", paymentType: "pay" }
    },
    {
      path: "/reports/raw-materials",
      name: "reports-raw-materials",
      component: ReportQueryView,
      props: { title: "原料报表" }
    },
    {
      path: "/reports/finished-goods",
      name: "reports-finished-goods",
      component: ReportQueryView,
      props: { title: "成品报表" }
    },
    {
      path: "/reports/item-ledger",
      name: "reports-item-ledger",
      component: ReportQueryView,
      props: { title: "单品台账" }
    },
    {
      path: "/reports/supplier-reconciliation",
      name: "reports-supplier-reconciliation",
      component: ReportQueryView,
      props: { title: "供应商对账", partnerType: "supplier" }
    },
    {
      path: "/reports/customer-reconciliation",
      name: "reports-customer-reconciliation",
      component: ReportQueryView,
      props: { title: "客户对账", partnerType: "customer" }
    }
  ]
});
