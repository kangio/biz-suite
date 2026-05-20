<template>
  <section class="page-header">
    <div>
      <h1>{{ title }}</h1>
    </div>
    <div class="topbar-actions">
      <el-button v-if="editingPaymentId" @click="resetForm">取消编辑</el-button>
      <el-button @click="loadPayments">刷新历史</el-button>
      <el-button type="primary" @click="savePayment">
        {{ editingPaymentId ? "保存修改" : "保存" }}
      </el-button>
    </div>
  </section>

  <section class="work-panel">
    <el-form :model="form" label-width="96px" class="document-form">
      <div class="form-grid">
        <el-form-item label="单号">
          <el-input model-value="保存时自动生成" disabled />
        </el-form-item>
        <el-form-item label="日期">
          <el-date-picker
            v-model="form.payment_date"
            type="date"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>
        <el-form-item :label="partnerLabel">
          <el-select
            v-model="form.partner_id"
            filterable
            placeholder="请选择"
            @change="onPartnerChange"
          >
            <el-option
              v-for="partner in partners"
              :key="partner.id"
              :label="`${partner.code} ${partner.name}`"
              :value="partner.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="编号">
          <el-input v-model="form.partner_code" disabled />
        </el-form-item>
        <el-form-item label="往来单位">
          <el-input v-model="form.partner_name" disabled />
        </el-form-item>
        <el-form-item label="金额">
          <el-input-number v-model="form.amount" :precision="2" :min="0" />
        </el-form-item>
        <el-form-item label="账户">
          <el-input v-model="form.account" />
        </el-form-item>
        <el-form-item label="方式">
          <el-select v-model="form.payment_method" clearable placeholder="请选择">
            <el-option label="现金" value="现金" />
            <el-option label="承兑" value="承兑" />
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
      <h2>{{ historyTitle }}</h2>
      <span class="document-query-count">
        {{ hasActiveFilters ? "筛选结果" : "最近 5 条" }} · 共 {{ visiblePayments.length }} 条
      </span>
    </div>

    <el-form :model="historyFilters" label-width="88px" class="report-filter">
      <el-form-item label="单号">
        <el-input v-model="historyFilters.keyword" clearable :placeholder="keywordPlaceholder" />
      </el-form-item>
      <el-form-item :label="partnerLabel">
        <el-select
          v-model="historyFilters.partnerId"
          clearable
          filterable
          :placeholder="`请选择${partnerLabel}`"
        >
          <el-option
            v-for="partner in partners"
            :key="partner.id"
            :label="`${partner.code} ${partner.name}`"
            :value="partner.id"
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
        <el-button type="primary" @click="loadPayments">刷新</el-button>
      </el-form-item>
    </el-form>
    <el-table :data="visiblePayments" border :empty-text="emptyText">
      <el-table-column prop="payment_date" label="日期" width="120" />
      <el-table-column prop="payment_no" label="单号" width="160" />
      <el-table-column prop="partner_name" :label="partnerLabel" min-width="180" />
      <el-table-column prop="amount" label="金额" width="130" align="right" />
      <el-table-column prop="account" label="账户" width="140" />
      <el-table-column prop="payment_method" label="方式" width="130" />
      <el-table-column prop="remark" label="备注" min-width="180" />
      <el-table-column label="操作" width="120" fixed="right">
        <template #default="{ row }">
          <el-button link type="primary" @click="editPayment(row)">编辑</el-button>
          <el-button link type="danger" @click="deletePayment(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
  </section>
</template>

<script setup lang="ts">
import { ElMessage, ElMessageBox } from "element-plus";
import { computed, onMounted, reactive, ref, watch } from "vue";

import { apiClient } from "../api/client";
import type { PartnerOption, PaymentRecord } from "../types";

const props = defineProps<{
  title: string;
  paymentType: string;
}>();

const today = new Date().toISOString().slice(0, 10);
const partnerLabel = computed(() =>
  props.paymentType === "receive" ? "客户" : "供应商"
);
const partnerEndpoint = computed(() =>
  props.paymentType === "receive" ? "/customers/" : "/suppliers/"
);
const historyTitle = computed(() =>
  props.paymentType === "receive" ? "历史收款" : "历史付款"
);
const emptyText = computed(() =>
  props.paymentType === "receive" ? "暂无收款记录" : "暂无付款记录"
);
const keywordPlaceholder = computed(() =>
  props.paymentType === "receive" ? "单号、客户名" : "单号、供应商名"
);

const partners = ref<PartnerOption[]>([]);
const payments = ref<PaymentRecord[]>([]);
const editingPaymentId = ref<number | null>(null);

const historyFilters = reactive({
  keyword: "",
  partnerId: null as number | null,
  startDate: "",
  endDate: ""
});

const hasActiveFilters = computed(() =>
  Boolean(
    historyFilters.keyword.trim() ||
      historyFilters.partnerId !== null ||
      historyFilters.startDate ||
      historyFilters.endDate
  )
);

const visiblePayments = computed(() => {
  const sorted = [...payments.value].sort((left, right) => {
    if (left.payment_date !== right.payment_date) {
      return right.payment_date.localeCompare(left.payment_date);
    }
    return right.id - left.id;
  });

  const filtered = sorted.filter((row) => {
    const keyword = historyFilters.keyword.trim().toLowerCase();

    if (keyword) {
      const matched = [row.payment_no, row.partner_name, row.partner_code]
        .filter(Boolean)
        .some((value) => value.toLowerCase().includes(keyword));
      if (!matched) {
        return false;
      }
    }

    const rowPartnerId =
      props.paymentType === "receive" ? row.customer ?? null : row.supplier ?? null;
    if (historyFilters.partnerId !== null && rowPartnerId !== historyFilters.partnerId) {
      return false;
    }

    if (historyFilters.startDate && row.payment_date < historyFilters.startDate) {
      return false;
    }
    if (historyFilters.endDate && row.payment_date > historyFilters.endDate) {
      return false;
    }

    return true;
  });

  return hasActiveFilters.value ? filtered : sorted.slice(0, 5);
});

const form = reactive({
  payment_type: props.paymentType,
  payment_date: today,
  partner_id: null as number | null,
  partner_code: "",
  partner_name: "",
  amount: 0,
  account: "",
  payment_method: "",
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
    rows.push(...await fetchAll<T>(`${nextPath}${nextUrl.search}`));
  }
  return rows;
}

async function loadPartners() {
  partners.value = await fetchAll<PartnerOption>(partnerEndpoint.value);
}

async function loadPayments() {
  const rows = await fetchAll<PaymentRecord>("/payments/");
  payments.value = rows.filter((row) => row.payment_type === props.paymentType);
}

function onPartnerChange(value: number) {
  const partner = partners.value.find((row) => row.id === value);
  if (!partner) {
    return;
  }
  form.partner_code = partner.code;
  form.partner_name = partner.name;
}

async function savePayment() {
  if (!form.partner_id) {
    ElMessage.error(`请选择${partnerLabel.value}`);
    return;
  }
  const payload = {
    payment_type: form.payment_type,
    payment_date: form.payment_date,
    customer: props.paymentType === "receive" ? form.partner_id : null,
    supplier: props.paymentType === "pay" ? form.partner_id : null,
    partner_code: form.partner_code,
    partner_name: form.partner_name,
    amount: form.amount,
    account: form.account,
    payment_method: form.payment_method,
    remark: form.remark
  };

  if (editingPaymentId.value) {
    await apiClient.put(`/payments/${editingPaymentId.value}/`, payload);
    ElMessage.success("已保存修改");
  } else {
    await apiClient.post("/payments/", payload);
    ElMessage.success("已保存");
  }

  resetForm();
  await loadPayments();
}

function resetForm() {
  editingPaymentId.value = null;
  form.payment_date = today;
  form.partner_id = null;
  form.partner_code = "";
  form.partner_name = "";
  form.amount = 0;
  form.account = "";
  form.payment_method = "";
  form.remark = "";
}

function editPayment(row: PaymentRecord) {
  editingPaymentId.value = row.id;
  form.payment_type = row.payment_type;
  form.payment_date = row.payment_date;
  form.partner_id = props.paymentType === "receive" ? row.customer ?? null : row.supplier ?? null;
  form.partner_code = row.partner_code;
  form.partner_name = row.partner_name;
  form.amount = Number(row.amount || 0);
  form.account = row.account;
  form.payment_method = row.payment_method;
  form.remark = row.remark;
}

async function deletePayment(row: PaymentRecord) {
  try {
    await ElMessageBox.confirm(`确认删除收付记录 ${row.payment_no}？`, "删除确认", {
      confirmButtonText: "删除",
      cancelButtonText: "取消",
      type: "warning"
    });
  } catch {
    return;
  }

  await apiClient.delete(`/payments/${row.id}/`);
  if (editingPaymentId.value === row.id) {
    resetForm();
  }
  ElMessage.success("已删除");
  await loadPayments();
}

function resetHistoryFilters() {
  historyFilters.keyword = "";
  historyFilters.partnerId = null;
  historyFilters.startDate = "";
  historyFilters.endDate = "";
}

watch(
  () => props.paymentType,
  async () => {
    form.payment_type = props.paymentType;
    resetForm();
    resetHistoryFilters();
    await loadPartners();
    await loadPayments();
  }
);

onMounted(async () => {
  await loadPartners();
  await loadPayments();
});
</script>
