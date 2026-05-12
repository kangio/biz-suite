<template>
  <section class="page-header">
    <div>
      <h1>{{ title }}</h1>
    </div>
    <el-button type="primary" @click="saveDocument">保存</el-button>
  </section>

  <section class="work-panel">
    <el-form :model="form" label-width="96px" class="document-form">
      <div class="form-grid">
        <el-form-item label="单号">
          <el-input v-model="form.document_no" />
        </el-form-item>
        <el-form-item label="日期">
          <el-date-picker
            v-model="form.document_date"
            type="date"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>
        <el-form-item label="单位编号">
          <el-input v-model="form.partner_code" />
        </el-form-item>
        <el-form-item label="单位名称">
          <el-input v-model="form.partner_name" />
        </el-form-item>
        <el-form-item label="联系人">
          <el-input v-model="form.contact_name" />
        </el-form-item>
        <el-form-item label="联系电话">
          <el-input v-model="form.phone" />
        </el-form-item>
        <el-form-item label="地址">
          <el-input v-model="form.address" />
        </el-form-item>
        <el-form-item label="运输方式">
          <el-input v-model="form.shipping_method" />
        </el-form-item>
      </div>

      <div class="panel-title">
        <h2>明细</h2>
        <el-button @click="addLine">新增行</el-button>
      </div>
      <el-table :data="form.lines" border>
        <el-table-column label="仓库" width="130">
          <template #default="{ row }">
            <el-input v-model="row.warehouse" />
          </template>
        </el-table-column>
        <el-table-column label="类型" width="130">
          <template #default="{ row }">
            <el-input v-model="row.business_type" />
          </template>
        </el-table-column>
        <el-table-column label="编码" width="120">
          <template #default="{ row }">
            <el-input v-model="row.item_code" />
          </template>
        </el-table-column>
        <el-table-column label="名称" min-width="160">
          <template #default="{ row }">
            <el-input v-model="row.item_name" />
          </template>
        </el-table-column>
        <el-table-column label="规格型号" min-width="160">
          <template #default="{ row }">
            <el-input v-model="row.spec" />
          </template>
        </el-table-column>
        <el-table-column label="单位" width="90">
          <template #default="{ row }">
            <el-input v-model="row.unit" />
          </template>
        </el-table-column>
        <el-table-column label="单价" width="130">
          <template #default="{ row }">
            <el-input-number v-model="row.unit_price" :precision="2" :min="0" />
          </template>
        </el-table-column>
        <el-table-column label="数量" width="130">
          <template #default="{ row }">
            <el-input-number v-model="row.quantity" :precision="2" :min="0" />
          </template>
        </el-table-column>
        <el-table-column label="折扣" width="110">
          <template #default="{ row }">
            <el-input-number v-model="row.discount_rate" :precision="2" :min="0" />
          </template>
        </el-table-column>
        <el-table-column label="金额" width="130" align="right">
          <template #default="{ row }">
            {{ lineAmount(row).toFixed(2) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="90" fixed="right">
          <template #default="{ $index }">
            <el-button link type="danger" @click="removeLine($index)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="document-total">合计：{{ totalAmount.toFixed(2) }}</div>
    </el-form>
  </section>
</template>

<script setup lang="ts">
import { ElMessage } from "element-plus";
import { computed, reactive } from "vue";

import { apiClient } from "../api/client";
import type { BusinessDocumentLine } from "../types";

const props = defineProps<{
  title: string;
  documentType: string;
}>();

const today = new Date().toISOString().slice(0, 10);

function newLine(lineNo: number): BusinessDocumentLine {
  return {
    line_no: lineNo,
    warehouse: "",
    business_type: props.title,
    item_code: "",
    item_name: "",
    spec: "",
    unit: "",
    unit_price: 0,
    quantity: 0,
    discount_rate: 1,
    amount: 0,
    remark: ""
  };
}

const form = reactive({
  document_no: `${props.title}-${Date.now()}`,
  document_type: props.documentType,
  document_date: today,
  partner_code: "",
  partner_name: "",
  contact_name: "",
  phone: "",
  address: "",
  shipping_method: "",
  status: "confirmed",
  remark: "",
  lines: [newLine(1)]
});

function lineAmount(row: BusinessDocumentLine) {
  return Number(row.unit_price || 0) * Number(row.quantity || 0) * Number(row.discount_rate || 1);
}

const totalAmount = computed(() => form.lines.reduce((sum, row) => sum + lineAmount(row), 0));

function addLine() {
  form.lines.push(newLine(form.lines.length + 1));
}

function removeLine(index: number) {
  if (form.lines.length === 1) {
    return;
  }
  form.lines.splice(index, 1);
  form.lines.forEach((line, lineIndex) => {
    line.line_no = lineIndex + 1;
  });
}

async function saveDocument() {
  const lines = form.lines.map((line) => ({
    ...line,
    amount: lineAmount(line)
  }));
  await apiClient.post("/business-documents/", {
    document_no: form.document_no,
    document_type: form.document_type,
    document_date: form.document_date,
    partner_name: form.partner_name,
    total_amount: totalAmount.value,
    status: "confirmed",
    remark: form.remark,
    lines
  });
  ElMessage.success("已保存");
}
</script>
