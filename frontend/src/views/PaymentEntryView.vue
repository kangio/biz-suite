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
        <el-form-item label="编号">
          <el-input v-model="form.partner_code" />
        </el-form-item>
        <el-form-item label="往来单位">
          <el-input v-model="form.partner_name" />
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
import { reactive } from "vue";

import { apiClient } from "../api/client";

const props = defineProps<{
  title: string;
  paymentType: string;
}>();

const today = new Date().toISOString().slice(0, 10);
const prefix = props.paymentType === "receive" ? "SK" : "FK";

const form = reactive({
  payment_no: `${prefix}-${Date.now()}`,
  payment_type: props.paymentType,
  payment_date: today,
  partner_code: "",
  partner_name: "",
  amount: 0,
  account: "",
  payment_method: "",
  remark: ""
});

async function savePayment() {
  await apiClient.post("/payments/", form);
  ElMessage.success("已保存");
}
</script>
