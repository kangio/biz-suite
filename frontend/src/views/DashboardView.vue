<template>
  <section class="page-header">
    <div>
      <h1>经营工作台</h1>
      <p>汇总当前数据库中的客户、单据、收款和应收情况。</p>
    </div>
    <el-button @click="loadDashboard">
      <el-icon><Refresh /></el-icon>
      刷新数据
    </el-button>
  </section>

  <section class="metrics-grid">
    <article
      v-for="metric in metrics"
      :key="metric.label"
      class="metric-card metric-card-rich"
    >
      <span class="metric-icon">
        <el-icon><component :is="metric.icon" /></el-icon>
      </span>
      <div>
        <span>{{ metric.label }}</span>
        <strong>{{ metric.value }}</strong>
        <small>{{ metric.note }}</small>
      </div>
    </article>
  </section>

  <section class="dashboard-grid">
    <article class="work-panel">
      <div class="panel-title">
        <h2>客户销售额占比</h2>
      </div>
      <div class="chart-panel">
        <div class="pie-chart" :style="customerSalesChart.style">
          <span>{{ customerSalesChart.totalLabel }}</span>
        </div>
        <div class="legend-list">
          <div
            v-for="item in customerSalesChart.items"
            :key="item.label"
            class="legend-row"
          >
            <span class="legend-dot" :style="{ background: item.color }" />
            <span>{{ item.label }}</span>
            <strong>{{ money(item.value) }}</strong>
          </div>
        </div>
      </div>
    </article>

    <article class="work-panel">
      <div class="panel-title">
        <h2>新增客户趋势</h2>
      </div>
      <div class="bar-list">
        <div v-for="item in newCustomerBars" :key="item.label" class="bar-row">
          <span>{{ item.label }}</span>
          <div class="bar-track">
            <div class="bar-fill" :style="{ width: item.width }" />
          </div>
          <strong>{{ item.value }}</strong>
        </div>
      </div>
    </article>
  </section>

  <section class="dashboard-grid">
    <article class="work-panel">
      <div class="panel-title">
        <h2>收款覆盖</h2>
      </div>
      <div class="chart-panel">
        <div class="pie-chart" :style="receivableChart.style">
          <span>{{ receivableCoverage }}%</span>
        </div>
        <div class="legend-list">
          <div
            v-for="item in receivableChart.items"
            :key="item.label"
            class="legend-row"
          >
            <span class="legend-dot" :style="{ background: item.color }" />
            <span>{{ item.label }}</span>
            <strong>{{ money(item.value) }}</strong>
          </div>
        </div>
      </div>
    </article>

    <article class="work-panel">
      <div class="panel-title">
        <h2>单据结构</h2>
      </div>
      <div class="legend-list">
        <div
          v-for="item in documentTypeRows"
          :key="item.label"
          class="legend-row"
        >
          <span class="legend-dot" :style="{ background: item.color }" />
          <span>{{ item.label }}</span>
          <strong>{{ item.value }}</strong>
        </div>
      </div>
    </article>
  </section>

  <section class="dashboard-grid">
    <article class="work-panel">
      <div class="panel-title">
        <h2>数据质量提示</h2>
      </div>
      <ul class="signal-list">
        <li v-for="signal in qualitySignals" :key="signal.label">
          <span>{{ signal.label }}</span>
          <strong>{{ signal.value }}</strong>
        </li>
      </ul>
    </article>

    <article class="work-panel">
      <div class="panel-title">
        <h2>最近单据</h2>
      </div>
      <el-table :data="recentDocuments" border empty-text="暂无单据">
        <el-table-column prop="document_date" label="日期" width="112" />
        <el-table-column prop="document_no" label="单号" width="160" />
        <el-table-column prop="partner_name" label="往来单位" min-width="160" />
        <el-table-column prop="document_type_label" label="类型" width="140" />
        <el-table-column prop="total_amount" label="金额" width="120" align="right" />
      </el-table>
    </article>
  </section>
</template>

<script setup lang="ts">
import {
  Coin,
  DataAnalysis,
  OfficeBuilding,
  Refresh,
  Tickets
} from "@element-plus/icons-vue";
import { ElMessage } from "element-plus";
import { computed, onMounted, ref } from "vue";

import { apiClient } from "../api/client";
import type {
  BusinessDocument,
  ItemOption,
  PartnerOption,
  PaymentRecord
} from "../types";

const chartColors = ["#1f4e79", "#0f766e", "#b45309", "#7c3aed", "#be123c"];

const customers = ref<PartnerOption[]>([]);
const items = ref<ItemOption[]>([]);
const allDocuments = ref<BusinessDocument[]>([]);
const recentDocuments = ref<BusinessDocument[]>([]);
const payments = ref<PaymentRecord[]>([]);

interface PaginatedResponse<T> {
  next: string | null;
  results: T[];
}

interface ChartItem {
  label: string;
  value: number;
  color: string;
}

type ChartRow = [string, number];

async function fetchAll<T>(url: string): Promise<T[]> {
  const response = await apiClient.get<T[] | PaginatedResponse<T>>(url);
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

function amount(value: string | number | null | undefined) {
  const parsed = Number(value ?? 0);
  return Number.isFinite(parsed) ? parsed : 0;
}

function money(value: number) {
  return value.toLocaleString("zh-CN", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2
  });
}

function dateKey(value: string | undefined) {
  return value ? value.slice(0, 7) : "未记录";
}

function makePieChart(items: ChartItem[], totalLabel?: string) {
  const total = items.reduce((sum, item) => sum + item.value, 0);
  let current = 0;
  const stops = items
    .filter((item) => item.value > 0)
    .map((item) => {
      const start = current;
      const end = current + (item.value / total) * 100;
      current = end;
      return `${item.color} ${start}% ${end}%`;
    });

  return {
    items,
    total,
    totalLabel: totalLabel ?? money(total),
    style: {
      background:
        total > 0
          ? `conic-gradient(${stops.join(", ")})`
          : "conic-gradient(#e5ebf1 0% 100%)"
    }
  };
}

const confirmedDocuments = computed(() =>
  allDocuments.value.filter((item) => item.status !== "void")
);

const salesDocuments = computed(() =>
  confirmedDocuments.value.filter((item) => item.document_type === "finished_sale_out")
);

const salesAmount = computed(() =>
  salesDocuments.value.reduce((sum, item) => sum + amount(item.total_amount), 0)
);

const receivedAmount = computed(() =>
  payments.value
    .filter((item) => item.payment_type === "receive")
    .reduce((sum, item) => sum + amount(item.amount), 0)
);

const openingReceivable = computed(() =>
  customers.value.reduce((sum, item) => sum + amount(item.opening_balance), 0)
);

const receivableAmount = computed(
  () => openingReceivable.value + salesAmount.value - receivedAmount.value
);

const receivableCoverage = computed(() => {
  const due = openingReceivable.value + salesAmount.value;
  if (due <= 0) {
    return 0;
  }
  return Math.min(100, Math.round((receivedAmount.value / due) * 100));
});

const metrics = computed(() => [
  {
    label: "客户数量",
    value: customers.value.length.toString(),
    note: "客户基础资料总数",
    icon: OfficeBuilding
  },
  {
    label: "销售额",
    value: money(salesAmount.value),
    note: "已确认成品销售",
    icon: DataAnalysis
  },
  {
    label: "收款额",
    value: money(receivedAmount.value),
    note: "已录入收款记录",
    icon: Coin
  },
  {
    label: "业务单据",
    value: allDocuments.value.length.toString(),
    note: "当前业务单据总数",
    icon: Tickets
  }
]);

const customerSalesChart = computed(() => {
  const salesByCustomer = new Map<string, number>();
  for (const document of salesDocuments.value) {
    const name = document.partner_name || document.partner_code || "未记录客户";
    salesByCustomer.set(
      name,
      (salesByCustomer.get(name) ?? 0) + amount(document.total_amount)
    );
  }

  const sortedRows = [...salesByCustomer.entries()].sort((a, b) => b[1] - a[1]);
  const topRows = sortedRows.slice(0, 4);
  const otherAmount = sortedRows.slice(4).reduce((sum, row) => sum + row[1], 0);
  const chartRows: ChartRow[] =
    otherAmount > 0 ? [...topRows, ["其他客户", otherAmount]] : topRows;

  return makePieChart(
    chartRows.map(([label, value], index) => ({
      label,
      value,
      color: chartColors[index % chartColors.length]
    }))
  );
});

const newCustomerBars = computed(() => {
  const rows = new Map<string, number>();
  for (const customer of customers.value) {
    const key = dateKey(customer.created_at);
    rows.set(key, (rows.get(key) ?? 0) + 1);
  }

  const sortedRows = [...rows.entries()].sort((a, b) => a[0].localeCompare(b[0]));
  const latestRows = sortedRows.slice(-6);
  const maxValue = Math.max(...latestRows.map((row) => row[1]), 0);
  return latestRows.map(([label, value]) => ({
    label,
    value,
    width: maxValue > 0 ? `${Math.max(6, (value / maxValue) * 100)}%` : "0%"
  }));
});

const receivableChart = computed(() =>
  makePieChart(
    [
      { label: "已收款", value: receivedAmount.value, color: "#0f766e" },
      {
        label: "应收余额",
        value: Math.max(receivableAmount.value, 0),
        color: "#b45309"
      }
    ],
    `${receivableCoverage.value}%`
  )
);

const documentTypeRows = computed(() => [
  {
    label: "成品销售出库",
    value: allDocuments.value.filter((item) => item.document_type === "finished_sale_out")
      .length,
    color: "#1f4e79"
  },
  {
    label: "成品入库",
    value: allDocuments.value.filter(
      (item) => item.document_type === "finished_production_in"
    ).length,
    color: "#0f766e"
  },
  {
    label: "原料入库",
    value: allDocuments.value.filter((item) => item.document_type === "raw_purchase_in")
      .length,
    color: "#b45309"
  },
  {
    label: "原料出库",
    value: allDocuments.value.filter((item) => item.document_type === "raw_sale_out")
      .length,
    color: "#7c3aed"
  }
]);

const qualitySignals = computed(() => [
  {
    label: "缺少往来单位的单据",
    value: allDocuments.value.filter((item) => !item.partner_code || !item.partner_name)
      .length
  },
  {
    label: "金额为 0 的单据",
    value: allDocuments.value.filter((item) => amount(item.total_amount) === 0).length
  },
  {
    label: "已作废单据",
    value: allDocuments.value.filter((item) => item.status === "void").length
  },
  {
    label: "缺少单位的货品",
    value: items.value.filter((item) => !item.unit).length
  }
]);

async function loadDashboard() {
  try {
    const [customerRows, itemRows, documentRows, paymentRows] = await Promise.all([
      fetchAll<PartnerOption>("/customers/"),
      fetchAll<ItemOption>("/items/"),
      fetchAll<BusinessDocument>("/business-documents/"),
      fetchAll<PaymentRecord>("/payments/")
    ]);

    customers.value = customerRows;
    items.value = itemRows;
    allDocuments.value = documentRows;
    recentDocuments.value = documentRows.slice(0, 8);
    payments.value = paymentRows;
  } catch {
    ElMessage.error("读取工作台数据失败");
  }
}

onMounted(loadDashboard);
</script>
