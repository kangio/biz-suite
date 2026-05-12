<template>
  <section class="page-header">
    <div>
      <h1>{{ title }}</h1>
    </div>
    <div class="topbar-actions no-print">
      <el-button @click="printPage">打印</el-button>
      <el-button>导出</el-button>
    </div>
  </section>

  <section class="work-panel report-filter-panel no-print">
    <el-form :model="filters" label-width="96px" class="report-filter">
      <el-form-item label="日期范围">
        <el-date-picker
          v-model="filters.dateRange"
          type="daterange"
          value-format="YYYY-MM-DD"
          start-placeholder="开始日期"
          end-placeholder="结束日期"
        />
      </el-form-item>
      <el-form-item label="编号">
        <el-input v-model="filters.code" placeholder="客户/供应商/货品编号" />
      </el-form-item>
      <el-form-item label="名称">
        <el-input v-model="filters.name" placeholder="客户/供应商/货品名称" />
      </el-form-item>
      <el-form-item>
        <el-button type="primary">查询</el-button>
        <el-button @click="resetFilters">重置</el-button>
      </el-form-item>
    </el-form>
  </section>

  <section class="work-panel print-area">
    <el-table :data="rows" border empty-text="暂无数据">
      <el-table-column prop="date" label="日期" width="120" />
      <el-table-column prop="document_no" label="单号" width="180" />
      <el-table-column prop="summary" label="摘要" min-width="200" />
      <el-table-column prop="debit" label="借方" width="120" align="right" />
      <el-table-column prop="credit" label="贷方" width="120" align="right" />
      <el-table-column prop="balance" label="余额" width="120" align="right" />
    </el-table>
  </section>
</template>

<script setup lang="ts">
import { reactive } from "vue";

defineProps<{
  title: string;
}>();

const filters = reactive({
  dateRange: [],
  code: "",
  name: ""
});

const rows = [
  {
    date: "2026-05-13",
    document_no: "YB-001",
    summary: "开发阶段查询示例",
    debit: "0.00",
    credit: "0.00",
    balance: "0.00"
  }
];

function resetFilters() {
  filters.dateRange = [];
  filters.code = "";
  filters.name = "";
}

function printPage() {
  window.print();
}
</script>
