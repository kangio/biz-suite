<template>
  <section class="page-header">
    <div>
      <h1>单据工作台</h1>
      <p>聚焦销售订单、收款、开票和应收对账。</p>
    </div>
    <el-button type="primary" @click="router.push('/documents/new')">
      新增销售单
    </el-button>
  </section>

  <section class="metrics-grid">
    <article v-for="metric in metrics" :key="metric.label" class="metric-card">
      <span>{{ metric.label }}</span>
      <strong>{{ metric.value }}</strong>
      <small>{{ metric.note }}</small>
    </article>
  </section>

  <section class="work-panel">
    <div class="panel-title">
      <h2>最近单据</h2>
      <el-button @click="loadDocuments">刷新</el-button>
    </div>
    <el-table :data="documents" border empty-text="暂无单据">
      <el-table-column prop="document_date" label="日期" width="120" />
      <el-table-column prop="document_no" label="单号" width="180" />
      <el-table-column prop="partner_name" label="往来单位" min-width="180" />
      <el-table-column prop="document_type_label" label="类型" width="160" />
      <el-table-column prop="total_amount" label="金额" width="140" align="right" />
      <el-table-column prop="status_label" label="状态" width="120" />
    </el-table>
  </section>
</template>

<script setup lang="ts">
import { onMounted, ref } from "vue";
import { useRouter } from "vue-router";

import { apiClient } from "../api/client";
import type { BusinessDocument } from "../types";

const router = useRouter();
const documents = ref<BusinessDocument[]>([]);

const metrics = [
  { label: "本月销售", value: "0.00", note: "导入后计算" },
  { label: "本月收款", value: "0.00", note: "等待收款记录" },
  { label: "应收余额", value: "0.00", note: "按客户汇总" },
  { label: "待处理单据", value: "0", note: "草稿和导入异常" }
];

async function loadDocuments() {
  const response = await apiClient.get<BusinessDocument[] | { results: BusinessDocument[] }>(
    "/business-documents/"
  );
  documents.value = Array.isArray(response.data) ? response.data : response.data.results;
}

onMounted(loadDocuments);
</script>
