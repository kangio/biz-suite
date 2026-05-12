<template>
  <section class="page-header">
    <div>
      <h1>新建单据</h1>
      <p>保存后会写入 SQLite，目前先创建草稿单据。</p>
    </div>
    <el-button @click="router.push('/documents')">返回</el-button>
  </section>

  <section class="work-panel">
    <el-form label-width="120px" :model="form">
      <el-form-item label="单号">
        <el-input v-model="form.document_no" />
      </el-form-item>
      <el-form-item label="单据类型">
        <el-select v-model="form.document_type">
          <el-option label="成品销售出库" value="finished_sale_out" />
          <el-option label="成品入库" value="finished_production_in" />
          <el-option label="原料入库" value="raw_purchase_in" />
          <el-option label="原料出库" value="raw_sale_out" />
        </el-select>
      </el-form-item>
      <el-form-item label="单据日期">
        <el-date-picker
          v-model="form.document_date"
          type="date"
          value-format="YYYY-MM-DD"
        />
      </el-form-item>
      <el-form-item label="往来单位">
        <el-input v-model="form.partner_name" />
      </el-form-item>
      <el-form-item label="合计金额">
        <el-input-number v-model="form.total_amount" :precision="2" :min="0" />
      </el-form-item>
      <el-form-item label="备注">
        <el-input v-model="form.remark" type="textarea" />
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="saveDocument">保存草稿</el-button>
        <el-button @click="router.push('/documents')">取消</el-button>
      </el-form-item>
    </el-form>
  </section>
</template>

<script setup lang="ts">
import { ElMessage } from "element-plus";
import { reactive } from "vue";
import { useRouter } from "vue-router";

import { apiClient } from "../api/client";

const router = useRouter();

const today = new Date().toISOString().slice(0, 10);

const form = reactive({
  document_no: `DJ-${Date.now()}`,
  document_type: "finished_sale_out",
  document_date: today,
  partner_name: "",
  total_amount: 0,
  status: "draft",
  remark: ""
});

async function saveDocument() {
  if (!form.document_no || !form.document_date) {
    ElMessage.error("单号和单据日期必填");
    return;
  }

  await apiClient.post("/business-documents/", form);
  ElMessage.success("单据已保存");
  router.push("/documents");
}
</script>
