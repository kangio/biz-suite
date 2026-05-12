<template>
  <section class="page-header">
    <div>
      <h1>{{ title }}</h1>
    </div>
    <el-button type="primary" @click="savePayment">保存</el-button>
  </section>

  <section class="work-panel">
    <el-form :model="form" label-width="96px" class="document-form">
      <div class="form-grid">
        <el-form-item label="单号">
          <el-input v-model="form.payment_no" />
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
          <el-input v-model="form.payment_method" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.remark" />
        </el-form-item>
      </div>
    </el-form>
  </section>
</template>

<script setup lang="ts">
import { ElMessage } from "element-plus";
import { computed, onMounted, reactive, ref, watch } from "vue";

import { apiClient } from "../api/client";
import type { PartnerOption } from "../types";

const props = defineProps<{
  title: string;
  paymentType: string;
}>();

const today = new Date().toISOString().slice(0, 10);
const prefix = props.paymentType === "receive" ? "SK" : "FK";
const partnerLabel = computed(() =>
  props.paymentType === "receive" ? "客户" : "供应商"
);
const partnerEndpoint = computed(() =>
  props.paymentType === "receive" ? "/customers/" : "/suppliers/"
);

const partners = ref<PartnerOption[]>([]);

const form = reactive({
  payment_no: `${prefix}-${Date.now()}`,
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
  await apiClient.post("/payments/", {
    payment_no: form.payment_no,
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
  });
  ElMessage.success("已保存");
}

watch(
  () => props.paymentType,
  async () => {
    form.payment_type = props.paymentType;
    form.payment_no = `${props.paymentType === "receive" ? "SK" : "FK"}-${Date.now()}`;
    form.partner_id = null;
    form.partner_code = "";
    form.partner_name = "";
    await loadPartners();
  }
);

onMounted(loadPartners);
</script>
