<template>
  <section class="page-header">
    <div>
      <h1>销售订单</h1>
      <p>当前先使用统一业务单据模型，数据直接写入 SQLite。</p>
    </div>
    <el-button type="primary" @click="router.push('/documents/new')">
      新建单据
    </el-button>
  </section>

  <section class="work-panel">
    <div class="panel-title">
      <h2>单据列表</h2>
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
import { ElMessage } from "element-plus";
import { onMounted, ref } from "vue";
import { useRouter } from "vue-router";

import { apiClient } from "../api/client";
import type { BusinessDocument } from "../types";

const router = useRouter();
const documents = ref<BusinessDocument[]>([]);

async function loadDocuments() {
  try {
    const response = await apiClient.get<BusinessDocument[] | { results: BusinessDocument[] }>(
      "/business-documents/"
    );
    documents.value = Array.isArray(response.data) ? response.data : response.data.results;
  } catch {
    ElMessage.error("读取单据失败");
  }
}

onMounted(loadDocuments);
</script>
