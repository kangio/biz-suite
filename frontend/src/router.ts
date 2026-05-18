import { createRouter, createWebHistory } from "vue-router";

import DashboardView from "./views/DashboardView.vue";
import DocumentEntryView from "./views/DocumentEntryView.vue";
import DocumentFormView from "./views/DocumentFormView.vue";
import DocumentPrintView from "./views/DocumentPrintView.vue";
import InvoiceManagementView from "./views/InvoiceManagementView.vue";
import LoginView from "./views/LoginView.vue";
import MasterDataView from "./views/MasterDataView.vue";
import PaymentEntryView from "./views/PaymentEntryView.vue";
import ProductionEntryView from "./views/ProductionEntryView.vue";
import ReportQueryView from "./views/ReportQueryView.vue";
import SettingsView from "./views/SettingsView.vue";
import SetupView from "./views/SetupView.vue";
import UserManagementView from "./views/UserManagementView.vue";

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: "/login",
      name: "login",
      component: LoginView
    },
    {
      path: "/setup",
      name: "setup",
      component: SetupView
    },
    {
      path: "/",
      name: "dashboard",
      component: DashboardView
    },
    {
      path: "/settings",
      name: "settings",
      component: SettingsView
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
      path: "/master-data/users",
      name: "master-data-users",
      component: UserManagementView
    },
    {
      path: "/purchase/raw-in",
      name: "purchase-raw-in",
      component: DocumentEntryView,
      props: { title: "原料进货", documentType: "raw_purchase_in" }
    },
    {
      path: "/purchase/payables",
      name: "purchase-payables",
      component: PaymentEntryView,
      props: { title: "付款录入", paymentType: "pay" }
    },
    {
      path: "/production/finished-in",
      name: "production-finished-in",
      component: DocumentEntryView,
      props: { title: "成品入库", documentType: "finished_production_in" }
    },
    {
      path: "/purchase/finished-in",
      redirect: "/production/finished-in"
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
      path: "/sales/receipts",
      name: "sales-receipts",
      component: PaymentEntryView,
      props: { title: "收款录入", paymentType: "receive" }
    },
    {
      path: "/sales/invoices",
      name: "sales-invoices",
      component: InvoiceManagementView
    },
    {
      path: "/payments/receipts",
      redirect: "/sales/receipts"
    },
    {
      path: "/payments/payables",
      redirect: "/purchase/payables"
    },
    {
      path: "/sales/payables",
      redirect: "/purchase/payables"
    },
    {
      path: "/production/piecework",
      name: "production-piecework",
      component: ProductionEntryView,
      props: { title: "生产录入" }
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

router.beforeEach(async (to) => {
  const setupResponse = await fetch("/api/system/setup-status/", {
    credentials: "include"
  });
  const setupStatus = setupResponse.ok
    ? await setupResponse.json()
    : { initialized: true };

  if (!setupStatus.initialized) {
    if (to.path === "/setup") {
      return true;
    }
    return {
      path: "/setup"
    };
  }

  if (to.path === "/setup") {
    return {
      path: "/login"
    };
  }

  if (to.path === "/login") {
    return true;
  }

  const response = await fetch("/api/auth/me/", {
    credentials: "include"
  });
  if (response.ok) {
    return true;
  }

  return {
    path: "/login",
    query: { redirect: to.fullPath }
  };
});
