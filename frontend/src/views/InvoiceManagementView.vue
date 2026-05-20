<template>
  <section class="page-header">
    <div>
      <h1>开票管理</h1>
      <p>记录销售单据对应的发票开具情况。</p>
    </div>
    <div class="topbar-actions">
      <el-button v-if="editingInvoiceId" @click="resetForm">取消编辑</el-button>
      <el-button type="primary" @click="saveInvoice">
        {{ editingInvoiceId ? "保存修改" : "保存开票记录" }}
      </el-button>
    </div>
  </section>

  <section class="work-panel">
    <el-form :model="form" label-width="96px" class="document-form">
      <div class="form-grid">
        <el-form-item label="编号">
          <el-input v-model="form.record_no" disabled placeholder="保存后自动生成" />
        </el-form-item>
        <el-form-item label="发票号码">
          <el-input v-model="form.invoice_no" placeholder="可选，按实际发票填写" />
        </el-form-item>
        <el-form-item label="开票日期">
          <el-date-picker
            v-model="form.invoice_date"
            type="date"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>
        <el-form-item label="客户">
          <el-select
            v-model="form.customer"
            filterable
            placeholder="请选择"
            @change="onCustomerChange"
          >
            <el-option
              v-for="customer in customers"
              :key="customer.id"
              :label="`${customer.code} ${customer.name}`"
              :value="customer.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="销售单据">
          <el-select
            v-model="form.business_document"
            clearable
            filterable
            placeholder="可选"
            @change="onDocumentChange"
          >
            <el-option
              v-for="document in saleDocuments"
              :key="document.id"
              :label="`${document.document_no} ${document.partner_name} ${document.total_amount}`"
              :value="document.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="客户编码">
          <el-input v-model="form.partner_code" disabled />
        </el-form-item>
        <el-form-item label="客户名称">
          <el-input v-model="form.partner_name" disabled />
        </el-form-item>
        <el-form-item label="发票类型">
          <el-select v-model="form.invoice_type" placeholder="请选择">
            <el-option label="普票" value="normal" />
            <el-option label="专票" value="special" />
          </el-select>
        </el-form-item>
        <el-form-item label="开票金额">
          <el-input-number v-model="form.amount" :precision="2" :min="0" />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="form.status">
            <el-option label="待开票" value="pending" />
            <el-option label="已开票" value="issued" />
            <el-option label="已作废" value="void" />
          </el-select>
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.remark" />
        </el-form-item>
      </div>
    </el-form>
  </section>

  <section class="work-panel document-history-panel">
    <div class="panel-title">
      <h2>历史开票记录</h2>
      <span class="document-query-count">
        {{ hasActiveFilters ? "筛选结果" : "最近 5 条" }} · 共 {{ visibleInvoices.length }} 条
      </span>
    </div>

    <el-form :model="historyFilters" label-width="88px" class="report-filter">
      <el-form-item label="单号">
        <el-input v-model="historyFilters.keyword" clearable placeholder="编号、发票号码、客户名" />
      </el-form-item>
      <el-form-item label="客户">
        <el-select
          v-model="historyFilters.customerId"
          clearable
          filterable
          placeholder="请选择客户"
        >
          <el-option
            v-for="customer in customers"
            :key="customer.id"
            :label="`${customer.code} ${customer.name}`"
            :value="customer.id"
          />
        </el-select>
      </el-form-item>
      <el-form-item label="日期范围" class="date-filter-item">
        <div class="date-filter-pair">
          <el-date-picker
            v-model="historyFilters.startDate"
            type="date"
            value-format="YYYY-MM-DD"
            clearable
            placeholder="开始日期"
          />
          <el-date-picker
            v-model="historyFilters.endDate"
            type="date"
            value-format="YYYY-MM-DD"
            clearable
            placeholder="结束日期"
          />
        </div>
      </el-form-item>
      <el-form-item>
        <el-button @click="resetHistoryFilters">重置</el-button>
        <el-button type="primary" @click="loadInvoices">刷新</el-button>
      </el-form-item>
    </el-form>
    <el-table :data="visibleInvoices" border empty-text="暂无开票记录">
      <el-table-column prop="invoice_date" label="日期" width="120" />
      <el-table-column prop="record_no" label="编号" width="160" />
      <el-table-column prop="invoice_no" label="发票号码" width="160" />
      <el-table-column prop="partner_name" label="客户" min-width="180" />
      <el-table-column prop="business_document_no" label="销售单据" width="180" />
      <el-table-column prop="invoice_type_label" label="类型" width="110" />
      <el-table-column prop="status_label" label="状态" width="100" />
      <el-table-column prop="amount" label="金额" width="130" align="right" />
      <el-table-column label="操作" width="120" fixed="right">
        <template #default="{ row }">
          <el-button link type="primary" @click="editInvoice(row)">编辑</el-button>
          <el-button link type="danger" @click="deleteInvoice(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
  </section>
</template>

<script setup lang="ts">
import { ElMessage, ElMessageBox } from "element-plus";
import { computed, onMounted, reactive, ref } from "vue";

import { apiClient } from "../api/client";
import type { BusinessDocument, InvoiceRecord, PartnerOption } from "../types";

const today = new Date().toISOString().slice(0, 10);

const customers = ref<PartnerOption[]>([]);
const saleDocuments = ref<BusinessDocument[]>([]);
const invoices = ref<InvoiceRecord[]>([]);
const editingInvoiceId = ref<number | null>(null);

const historyFilters = reactive({
  keyword: "",
  customerId: null as number | null,
  startDate: "",
  endDate: ""
});

const hasActiveFilters = computed(() =>
  Boolean(
    historyFilters.keyword.trim() ||
      historyFilters.customerId !== null ||
      historyFilters.startDate ||
      historyFilters.endDate
  )
);

const visibleInvoices = computed(() => {
  const sorted = [...invoices.value].sort((left, right) => {
    if (left.invoice_date !== right.invoice_date) {
      return right.invoice_date.localeCompare(left.invoice_date);
    }
    return right.id - left.id;
  });

  const filtered = sorted.filter((row) => {
    const keyword = historyFilters.keyword.trim().toLowerCase();

    if (keyword) {
      const matched = [
        row.record_no,
        row.invoice_no,
        row.partner_name,
        row.partner_code
      ]
        .filter(Boolean)
        .some((value) => value.toLowerCase().includes(keyword));
      if (!matched) {
        return false;
      }
    }

    if (historyFilters.customerId !== null && row.customer !== historyFilters.customerId) {
      return false;
    }

    if (historyFilters.startDate && row.invoice_date < historyFilters.startDate) {
      return false;
    }
    if (historyFilters.endDate && row.invoice_date > historyFilters.endDate) {
      return false;
    }

    return true;
  });

  return hasActiveFilters.value ? filtered : sorted.slice(0, 5);
});

const form = reactive({
  record_no: "",
  invoice_no: "",
  invoice_date: today,
  customer: null as number | null,
  business_document: null as number | null,
  partner_code: "",
  partner_name: "",
  invoice_type: "normal",
  amount: 0,
  status: "issued",
  remark: ""
});

async function fetchAll<T>(url: string): Promise<T[]> {
  const response = await apiClient.get<T[] | { next: string | null; results: T[] }>(url);
  if (Array.isArray(response.data)) {
    return response.data;
  }
  const rows = [...response.data.results];
  if (response.data.next) {
    const nextUrl = new URL(response.data.next);
    const nextPath = nextUrl.pathname.replace(/^\/api/, "");
    rows.push(...(await fetchAll<T>(`${nextPath}${nextUrl.search}`)));
  }
  return rows;
}

async function loadOptions() {
  customers.value = await fetchAll<PartnerOption>("/customers/");
  const documents = await fetchAll<BusinessDocument>("/business-documents/");
  saleDocuments.value = documents.filter(
    (document) => document.document_type === "finished_sale_out"
  );
}

async function loadInvoices() {
  invoices.value = await fetchAll<InvoiceRecord>("/invoices/");
}

function onCustomerChange(value: number) {
  const customer = customers.value.find((row) => row.id === value);
  if (!customer) {
    return;
  }
  form.partner_code = customer.code;
  form.partner_name = customer.name;
}

function onDocumentChange(value?: number) {
  const document = saleDocuments.value.find((row) => row.id === value);
  if (!document) {
    return;
  }
  form.customer = document.customer ?? null;
  form.partner_code = document.partner_code;
  form.partner_name = document.partner_name;
  form.amount = Number(document.total_amount || 0);
}

function resetForm() {
  editingInvoiceId.value = null;
  form.record_no = "";
  form.invoice_no = "";
  form.invoice_date = today;
  form.customer = null;
  form.business_document = null;
  form.partner_code = "";
  form.partner_name = "";
  form.invoice_type = "normal";
  form.amount = 0;
  form.status = "issued";
  form.remark = "";
}

function resetHistoryFilters() {
  historyFilters.keyword = "";
  historyFilters.customerId = null;
  historyFilters.startDate = "";
  historyFilters.endDate = "";
}

function invoicePayload() {
  return {
    invoice_no: form.invoice_no || undefined,
    invoice_date: form.invoice_date,
    customer: form.customer,
    business_document: form.business_document,
    partner_code: form.partner_code,
    partner_name: form.partner_name,
    invoice_type: form.invoice_type,
    amount: form.amount,
    status: form.status,
    remark: form.remark
  };
}

async function saveInvoice() {
  if (!form.customer) {
    ElMessage.error("请选择客户");
    return;
  }
  if (!form.invoice_date) {
    ElMessage.error("请选择开票日期");
    return;
  }

  if (editingInvoiceId.value) {
    await apiClient.put(`/invoices/${editingInvoiceId.value}/`, invoicePayload());
    ElMessage.success("开票记录已更新");
    resetForm();
  } else {
    await apiClient.post("/invoices/", invoicePayload());
    ElMessage.success("开票记录已保存");
  }
  await loadInvoices();
}

function editInvoice(row: InvoiceRecord) {
  editingInvoiceId.value = row.id;
  form.record_no = row.record_no;
  form.invoice_no = row.invoice_no;
  form.invoice_date = row.invoice_date;
  form.customer = row.customer ?? null;
  form.business_document = row.business_document ?? null;
  form.partner_code = row.partner_code;
  form.partner_name = row.partner_name;
  form.invoice_type = row.invoice_type;
  form.amount = Number(row.amount || 0);
  form.status = row.status;
  form.remark = row.remark;
}

async function deleteInvoice(row: InvoiceRecord) {
  try {
    await ElMessageBox.confirm(`确认删除开票记录 ${row.record_no}？`, "删除确认", {
      confirmButtonText: "删除",
      cancelButtonText: "取消",
      type: "warning"
    });
  } catch {
    return;
  }
  await apiClient.delete(`/invoices/${row.id}/`);
  if (editingInvoiceId.value === row.id) {
    resetForm();
  }
  ElMessage.success("已删除");
  await loadInvoices();
}

onMounted(async () => {
  await loadOptions();
  await loadInvoices();
});
</script>
