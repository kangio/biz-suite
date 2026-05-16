<template>
  <section class="page-header dashboard-header">
    <div class="header-copy">
      <h1>经营工作台</h1>
      <p>
        聚合客户、员工、单据和回款数据，先看总览，再看按月趋势，最后回到最近单据。
      </p>
    </div>
    <div class="header-actions">
      <el-tag type="info" effect="plain">最近刷新：{{ lastUpdatedLabel }}</el-tag>
      <el-button @click="loadDashboard">
        <el-icon><Refresh /></el-icon>
        刷新数据
      </el-button>
    </div>
  </section>

  <section class="dashboard-section">
    <div class="section-head">
      <div>
        <h2>数据看板</h2>
        <p>核心经营指标和新增员工数据，先看当前盘面。</p>
      </div>
    </div>

    <div class="metric-grid">
      <article
        v-for="metric in dashboardMetrics"
        :key="metric.label"
        class="work-panel metric-card"
      >
        <span class="metric-icon" :style="{ background: metric.color }">
          <el-icon><component :is="metric.icon" /></el-icon>
        </span>
        <div class="metric-copy">
          <span class="metric-label">{{ metric.label }}</span>
          <strong class="metric-value">{{ metric.value }}</strong>
          <small class="metric-note">{{ metric.note }}</small>
        </div>
      </article>
    </div>
  </section>

  <section class="dashboard-section">
    <div class="section-head">
      <div>
        <h2>趋势分析</h2>
        <p>按月查看占比、覆盖、客户趋势和员工趋势。</p>
      </div>
    </div>

    <div class="analytics-grid">
      <article class="work-panel analytics-card">
        <div class="panel-title">
          <div>
            <h3>占比分析</h3>
            <p>按客户统计销售额占比，查看贡献结构。</p>
          </div>
        </div>
        <div class="pie-layout">
          <div class="pie-chart" :style="customerShareChart.style">
            <span>{{ customerShareChart.totalLabel }}</span>
          </div>
          <div class="legend-list">
            <div
              v-for="item in customerShareChart.items"
              :key="item.label"
              class="legend-row"
            >
              <span class="legend-dot" :style="{ background: item.color }" />
              <span class="legend-name">{{ item.label }}</span>
              <strong>{{ money(item.value) }}</strong>
            </div>
          </div>
        </div>
      </article>

      <article class="work-panel analytics-card">
        <div class="panel-title">
          <div>
            <h3>覆盖分析</h3>
            <p>以月销售额与月回款额对比，观察收款覆盖。</p>
          </div>
          <el-tag type="success" effect="plain">覆盖率 {{ coverageRate }}%</el-tag>
        </div>

        <div class="coverage-layout">
          <div class="coverage-ring" :style="coverageRingStyle">
            <div class="coverage-ring-inner">
              <strong>{{ coverageRate }}%</strong>
              <span>当前覆盖</span>
            </div>
          </div>

          <div class="coverage-summary">
            <div>
              <span>当月销售</span>
              <strong>{{ money(currentMonthSalesAmount) }}</strong>
            </div>
            <div>
              <span>当月回款</span>
              <strong>{{ money(currentMonthReceivedAmount) }}</strong>
            </div>
            <div>
              <span>本月应收</span>
              <strong>
                {{ money(Math.max(currentMonthSalesAmount - currentMonthReceivedAmount, 0)) }}
              </strong>
            </div>
          </div>
        </div>

        <div class="sparkline-card">
          <div class="sparkline-head">
            <span>月度覆盖率</span>
            <small>按当月回款 / 当月销售额计算</small>
          </div>
          <svg
            class="sparkline"
            viewBox="0 0 100 36"
            preserveAspectRatio="xMidYMid meet"
            aria-hidden="true"
          >
            <path d="M 0 34 L 100 34" class="sparkline-axis" />
            <path :d="coverageSparkline.path" class="sparkline-line" />
            <circle
              v-for="dot in coverageSparkline.dots"
              :key="dot.label"
              :cx="dot.cx"
              :cy="dot.cy"
              r="1.5"
              class="sparkline-dot"
            />
          </svg>
          <div class="sparkline-labels">
            <span v-for="label in coverageSparkline.labels" :key="label.key">
              {{ label.label }}
            </span>
          </div>
        </div>
      </article>

      <article class="work-panel analytics-card">
        <div class="panel-title">
          <div>
            <h3>客户趋势</h3>
            <p>纵向柱状图展示月新增客户，曲线展示累计客户。</p>
          </div>
        </div>
        <div class="trend-legend">
          <span>
            <i :style="{ background: customerTrendChart.barColor }" />
            月新增客户
          </span>
          <span>
            <i :style="{ background: customerTrendChart.lineColor }" />
            累计客户
          </span>
        </div>
        <svg
          class="combo-chart"
          viewBox="0 0 240 100"
          preserveAspectRatio="xMidYMid meet"
          aria-hidden="true"
        >
          <g v-for="gridLine in chartGridLines" :key="gridLine" class="chart-grid">
            <line x1="12" :y1="gridLine" x2="232" :y2="gridLine" />
          </g>
          <rect
            v-for="bar in customerTrendChart.barRects"
            :key="`${bar.series}-${bar.label}`"
            :x="bar.x"
            :y="bar.y"
            :width="bar.width"
            :height="bar.height"
            :fill="bar.color"
            rx="1.2"
            ry="1.2"
          />
          <path :d="customerTrendChart.linePath" :stroke="customerTrendChart.lineColor" class="chart-line" />
          <circle
            v-for="dot in customerTrendChart.lineDots"
            :key="dot.label"
            :cx="dot.cx"
            :cy="dot.cy"
            r="1.6"
            :fill="customerTrendChart.lineColor"
          />
          <g v-for="label in customerTrendChart.axisLabels" :key="label.key">
            <text :x="label.x" y="96" class="chart-axis-label">{{ label.label }}</text>
          </g>
        </svg>
      </article>

      <article class="work-panel analytics-card">
        <div class="panel-title">
          <div>
            <h3>员工趋势</h3>
            <p>纵向柱状图展示月新增员工，曲线展示累计员工。</p>
          </div>
        </div>
        <div class="trend-legend">
          <span>
            <i :style="{ background: employeeTrendChart.barColor }" />
            月新增员工
          </span>
          <span>
            <i :style="{ background: employeeTrendChart.lineColor }" />
            累计员工
          </span>
        </div>
        <svg
          class="combo-chart"
          viewBox="0 0 240 100"
          preserveAspectRatio="xMidYMid meet"
          aria-hidden="true"
        >
          <g v-for="gridLine in chartGridLines" :key="`employee-${gridLine}`" class="chart-grid">
            <line x1="12" :y1="gridLine" x2="232" :y2="gridLine" />
          </g>
          <rect
            v-for="bar in employeeTrendChart.barRects"
            :key="`${bar.series}-${bar.label}`"
            :x="bar.x"
            :y="bar.y"
            :width="bar.width"
            :height="bar.height"
            :fill="bar.color"
            rx="1.2"
            ry="1.2"
          />
          <path :d="employeeTrendChart.linePath" :stroke="employeeTrendChart.lineColor" class="chart-line" />
          <circle
            v-for="dot in employeeTrendChart.lineDots"
            :key="dot.label"
            :cx="dot.cx"
            :cy="dot.cy"
            r="1.6"
            :fill="employeeTrendChart.lineColor"
          />
          <g v-for="label in employeeTrendChart.axisLabels" :key="label.key">
            <text :x="label.x" y="96" class="chart-axis-label">{{ label.label }}</text>
          </g>
        </svg>
      </article>
    </div>
  </section>

  <section class="dashboard-section">
    <div class="section-head">
      <div>
        <h2>最近单据</h2>
        <p>保留最近录入和最近发生的业务单据，方便直接回看。</p>
      </div>
    </div>

    <article class="work-panel">
      <el-table
        :data="recentDocuments"
        border
        empty-text="暂无单据"
        class="compact-table"
      >
        <el-table-column prop="document_date" label="日期" width="110" />
        <el-table-column prop="document_no" label="单号" width="150" />
        <el-table-column prop="partner_name" label="往来单位" min-width="160" />
        <el-table-column prop="document_type_label" label="类型" width="130" />
        <el-table-column prop="status_label" label="状态" width="110" />
        <el-table-column prop="total_amount" label="金额" width="130" align="right" />
      </el-table>
    </article>
  </section>
</template>

<script setup lang="ts">
import {
  Coin,
  PieChart,
  Refresh,
  Tickets,
  TrendCharts,
  UserFilled
} from "@element-plus/icons-vue";
import { ElMessage } from "element-plus";
import { computed, onMounted, ref } from "vue";

import { apiClient } from "../api/client";
import type { BusinessDocument, EmployeeOption, PartnerOption, PaymentRecord } from "../types";

interface PaginatedResponse<T> {
  next: string | null;
  results: T[];
}

interface ChartItem {
  label: string;
  value: number;
  color: string;
}

interface MonthlyLabel {
  key: string;
  label: string;
}

interface Series {
  name: string;
  color: string;
  values: number[];
}

interface ChartRect {
  x: number;
  y: number;
  width: number;
  height: number;
  color: string;
  label: string;
  series: string;
}

interface ChartDot {
  cx: number;
  cy: number;
  label: string;
}

interface LineChart {
  labels: MonthlyLabel[];
  path: string;
  dots: ChartDot[];
}

interface ComboChart {
  axisLabels: Array<{ key: string; x: number; label: string }>;
  barColor: string;
  barRects: ChartRect[];
  lineColor: string;
  lineDots: ChartDot[];
  linePath: string;
}

const chartColors = ["#2457d6", "#0f766e", "#b45309", "#7c3aed", "#be123c"];
const coverageColors = ["#0f766e", "#d9e2ec"];
const rollingMonths = buildRollingMonths(6);

const customers = ref<PartnerOption[]>([]);
const employees = ref<EmployeeOption[]>([]);
const allDocuments = ref<BusinessDocument[]>([]);
const recentDocuments = ref<BusinessDocument[]>([]);
const payments = ref<PaymentRecord[]>([]);
const loadedAt = ref<Date | null>(null);

function fetchAll<T>(url: string): Promise<T[]> {
  return apiClient.get<T[] | PaginatedResponse<T>>(url).then(async (response) => {
    if (Array.isArray(response.data)) {
      return response.data;
    }

    const rows = [...response.data.results];
    if (!response.data.next) {
      return rows;
    }

    const nextUrl = new URL(response.data.next);
    const nextPath = nextUrl.pathname.replace(/^\/api/, "");
    rows.push(...(await fetchAll<T>(`${nextPath}${nextUrl.search}`)));
    return rows;
  });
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

function integer(value: number) {
  return Math.round(value).toLocaleString("zh-CN");
}

function buildRollingMonths(count: number): MonthlyLabel[] {
  const labels: MonthlyLabel[] = [];
  const current = new Date();

  for (let offset = count - 1; offset >= 0; offset -= 1) {
    const date = new Date(current.getFullYear(), current.getMonth() - offset, 1);
    const month = String(date.getMonth() + 1).padStart(2, "0");
    labels.push({
      key: `${date.getFullYear()}-${month}`,
      label: `${month}月`
    });
  }

  return labels;
}

function monthKey(value?: string | null) {
  return value ? value.slice(0, 7) : "";
}

function countByMonth<T>(
  rows: T[],
  getDate: (row: T) => string | null | undefined
): Map<string, number> {
  const result = new Map<string, number>();
  for (const row of rows) {
    const key = monthKey(getDate(row));
    if (!key) {
      continue;
    }
    result.set(key, (result.get(key) ?? 0) + 1);
  }
  return result;
}

function sumByMonth<T>(
  rows: T[],
  getDate: (row: T) => string | null | undefined,
  getValue: (row: T) => number
): Map<string, number> {
  const result = new Map<string, number>();
  for (const row of rows) {
    const key = monthKey(getDate(row));
    if (!key) {
      continue;
    }
    result.set(key, (result.get(key) ?? 0) + getValue(row));
  }
  return result;
}

function cumulative(values: number[]) {
  let total = 0;
  return values.map((value) => {
    total += value;
    return total;
  });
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
    totalLabel: totalLabel ?? money(total),
    style: {
      background:
        total > 0
          ? `conic-gradient(${stops.join(", ")})`
          : "conic-gradient(#e5ebf1 0% 100%)"
    }
  };
}

function makeLineChart(labels: MonthlyLabel[], values: number[], maxValue?: number): LineChart {
  const chartMax = maxValue ?? Math.max(...values, 1);
  const left = 8;
  const right = 4;
  const top = 8;
  const height = 78;
  const width = 100 - left - right;
  const band = labels.length > 0 ? width / labels.length : width;

  const dots = labels.map((label, index) => {
    const cx = left + band * index + band / 2;
    const ratio = chartMax > 0 ? values[index] / chartMax : 0;
    const cy = top + height - ratio * height;
    return { cx, cy, label: label.key };
  });

  const path = dots
    .map((point, index) => `${index === 0 ? "M" : "L"} ${point.cx} ${point.cy}`)
    .join(" ");

  return { labels, path, dots };
}

function makeComboChart(
  labels: MonthlyLabel[],
  bars: Series[],
  lines: Series[]
): ComboChart {
  const numericValues = [
    ...bars.flatMap((series) => series.values),
    ...lines.flatMap((series) => series.values)
  ];
  const maxValue = Math.max(...numericValues, 1);
  const left = 12;
  const right = 8;
  const top = 8;
  const height = 74;
  const width = 240 - left - right;
  const band = labels.length > 1 ? width / (labels.length - 1) : width;
  const barWidth = bars.length > 0 ? Math.max(8, band * 0.44) : 0;

  const barRects: ChartRect[] = [];
  bars.forEach((series, seriesIndex) => {
    series.values.forEach((value, index) => {
      const ratio = value / maxValue;
      const barHeight = ratio * height;
      const centerX = left + index * band;
      const x = centerX - barWidth / 2 + seriesIndex * 0;
      const y = top + height - barHeight;
      barRects.push({
        x,
        y,
        width: barWidth,
        height: barHeight,
        color: series.color,
        label: labels[index]?.key ?? String(index),
        series: series.name
      });
    });
  });

  const lineSeries = lines[0];
  const lineDots: ChartDot[] = lineSeries
    ? lineSeries.values.map((value, index) => {
        const ratio = value / maxValue;
        const cx = left + index * band;
        const cy = top + height - ratio * height;
        return { cx, cy, label: labels[index]?.key ?? String(index) };
      })
    : [];

  const linePath = lineDots
    .map((point, index) => `${index === 0 ? "M" : "L"} ${point.cx} ${point.cy}`)
    .join(" ");

  return {
    axisLabels: labels.map((label, index) => ({
      key: label.key,
      x: left + index * band,
      label: label.label
    })),
    barColor: bars[0]?.color ?? "#2457d6",
    barRects,
    lineColor: lineSeries?.color ?? "#2457d6",
    lineDots,
    linePath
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

const currentMonthKey = rollingMonths[rollingMonths.length - 1]?.key ?? "";

const customerMonthlyCounts = computed(() => {
  const rows = countByMonth(customers.value, (row) => row.created_at);
  return rollingMonths.map((month) => rows.get(month.key) ?? 0);
});

const employeeMonthlyCounts = computed(() => {
  const rows = countByMonth(employees.value, (row) => row.created_at);
  return rollingMonths.map((month) => rows.get(month.key) ?? 0);
});

const monthlySalesAmount = computed(() => {
  const rows = sumByMonth(
    salesDocuments.value,
    (row) => row.document_date,
    (row) => amount(row.total_amount)
  );
  return rollingMonths.map((month) => rows.get(month.key) ?? 0);
});

const monthlyReceivedAmount = computed(() => {
  const rows = sumByMonth(
    payments.value.filter((item) => item.payment_type === "receive"),
    (row) => row.payment_date,
    (row) => amount(row.amount)
  );
  return rollingMonths.map((month) => rows.get(month.key) ?? 0);
});

const currentMonthSalesAmount = computed(() => {
  const index = rollingMonths.findIndex((month) => month.key === currentMonthKey);
  return monthlySalesAmount.value[index] ?? 0;
});

const currentMonthReceivedAmount = computed(() => {
  const index = rollingMonths.findIndex((month) => month.key === currentMonthKey);
  return monthlyReceivedAmount.value[index] ?? 0;
});

const monthlyCoverageRates = computed(() =>
  rollingMonths.map((_, index) => {
    const sales = monthlySalesAmount.value[index] ?? 0;
    const received = monthlyReceivedAmount.value[index] ?? 0;
    if (sales <= 0) {
      return 0;
    }
    return Math.min(100, Math.round((received / sales) * 100));
  })
);

const coverageRate = computed(() => {
  if (currentMonthSalesAmount.value <= 0) {
    return 0;
  }
  return Math.min(
    100,
    Math.round((currentMonthReceivedAmount.value / currentMonthSalesAmount.value) * 100)
  );
});

const customerShareChart = computed(() => {
  const salesByCustomer = new Map<string, number>();
  for (const document of salesDocuments.value) {
    const name = document.partner_name || document.partner_code || "未识别客户";
    salesByCustomer.set(
      name,
      (salesByCustomer.get(name) ?? 0) + amount(document.total_amount)
    );
  }

  const sortedRows = [...salesByCustomer.entries()].sort((a, b) => b[1] - a[1]);
  const topRows = sortedRows.slice(0, 4);
  const otherAmount = sortedRows.slice(4).reduce((sum, row) => sum + row[1], 0);
  const chartRows = otherAmount > 0 ? [...topRows, ["其他客户", otherAmount]] : topRows;

  return makePieChart(
    chartRows.map(([label, value], index) => ({
      label: String(label),
      value: Number(value),
      color: chartColors[index % chartColors.length]
    })),
    money(salesAmount.value)
  );
});

const coverageRingStyle = computed(() => ({
  background: `conic-gradient(${coverageColors[0]} 0% ${coverageRate.value}%, ${coverageColors[1]} ${coverageRate.value}% 100%)`
}));

const coverageSparkline = computed(() => {
  const chart = makeLineChart(rollingMonths, monthlyCoverageRates.value, 100);
  return {
    labels: chart.labels,
    path: chart.path,
    dots: chart.dots
  };
});

const customerTrendChart = computed(() =>
  makeComboChart(
    rollingMonths,
    [
      {
        name: "月新增客户",
        color: "#2457d6",
        values: customerMonthlyCounts.value
      }
    ],
    [
      {
        name: "累计客户",
        color: "#0f766e",
        values: cumulative(customerMonthlyCounts.value)
      }
    ]
  )
);

const employeeTrendChart = computed(() =>
  makeComboChart(
    rollingMonths,
    [
      {
        name: "月新增员工",
        color: "#7c3aed",
        values: employeeMonthlyCounts.value
      }
    ],
    [
      {
        name: "累计员工",
        color: "#b45309",
        values: cumulative(employeeMonthlyCounts.value)
      }
    ]
  )
);

const dashboardMetrics = computed(() => [
  {
    label: "客户总数",
    value: integer(customers.value.length),
    note: `本月新增 ${integer(customerMonthlyCounts.value.at(-1) ?? 0)} 个`,
    icon: PieChart,
    color: "#2457d6"
  },
  {
    label: "员工总数",
    value: integer(employees.value.length),
    note: `本月新增 ${integer(employeeMonthlyCounts.value.at(-1) ?? 0)} 人`,
    icon: UserFilled,
    color: "#7c3aed"
  },
  {
    label: "销售金额",
    value: money(salesAmount.value),
    note: `最近 ${rollingMonths.length} 个月销售汇总`,
    icon: TrendCharts,
    color: "#0f766e"
  },
  {
    label: "收款金额",
    value: money(receivedAmount.value),
    note: `覆盖率 ${coverageRate.value}%`,
    icon: Coin,
    color: "#10b981"
  },
  {
    label: "应收余额",
    value: money(Math.max(receivableAmount.value, 0)),
    note: "按现有开单、收款和期初应收计算",
    icon: Tickets,
    color: "#b45309"
  },
  {
    label: "业务单据",
    value: integer(allDocuments.value.length),
    note: "当前数据库中的单据总量",
    icon: Refresh,
    color: "#475467"
  }
]);

const chartGridLines = [20, 40, 60, 80];

const lastUpdatedLabel = computed(() => {
  if (!loadedAt.value) {
    return "未刷新";
  }
  return loadedAt.value.toLocaleString("zh-CN", {
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit"
  });
});

async function loadDashboard() {
  try {
    const [customerRows, employeeRows, documentRows, paymentRows] = await Promise.all([
      fetchAll<PartnerOption>("/customers/"),
      fetchAll<EmployeeOption>("/employees/"),
      fetchAll<BusinessDocument>("/business-documents/"),
      fetchAll<PaymentRecord>("/payments/")
    ]);

    customers.value = customerRows;
    employees.value = employeeRows;
    allDocuments.value = [...documentRows].sort((a, b) =>
      b.document_date.localeCompare(a.document_date) || b.id - a.id
    );
    recentDocuments.value = allDocuments.value.slice(0, 8);
    payments.value = paymentRows;
    loadedAt.value = new Date();
  } catch {
    ElMessage.error("读取工作台数据失败");
  }
}

onMounted(loadDashboard);
</script>

<style scoped>
.dashboard-header {
  align-items: flex-start;
}

.header-copy {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.eyebrow {
  margin: 0;
  color: #2457d6;
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}

.dashboard-header h1 {
  margin: 0;
  font-size: 28px;
}

.dashboard-header p {
  margin: 0;
  color: #667085;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.dashboard-section {
  margin-bottom: 20px;
}

.section-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  margin-bottom: 12px;
}

.section-head h2,
.panel-title h3 {
  margin: 0;
}

.section-head p,
.panel-title p {
  margin: 6px 0 0;
  color: #667085;
}

.metric-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 12px;
}

.metric-card {
  display: flex;
  align-items: flex-start;
  gap: 14px;
  min-height: 118px;
}

.metric-icon {
  display: grid;
  place-items: center;
  width: 42px;
  height: 42px;
  color: #ffffff;
  border-radius: 10px;
  font-size: 20px;
  flex: 0 0 auto;
}

.metric-copy {
  display: flex;
  flex-direction: column;
  gap: 6px;
  min-width: 0;
}

.metric-label {
  color: #667085;
  font-size: 13px;
}

.metric-value {
  font-size: 24px;
  line-height: 1.1;
}

.metric-note {
  color: #94a3b8;
}

.analytics-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}

.analytics-card {
  min-width: 0;
}

.panel-title {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 14px;
}

.pie-layout {
  display: grid;
  grid-template-columns: 140px minmax(0, 1fr);
  gap: 16px;
  align-items: center;
}

.pie-chart {
  position: relative;
  display: grid;
  place-items: center;
  width: 140px;
  height: 140px;
  border-radius: 50%;
}

.pie-chart::after {
  position: absolute;
  width: 84px;
  height: 84px;
  background: #ffffff;
  border-radius: 50%;
  content: "";
}

.pie-chart span {
  position: relative;
  z-index: 1;
  max-width: 90px;
  color: #1f2937;
  font-size: 18px;
  font-weight: 700;
  text-align: center;
  word-break: break-all;
}

.legend-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding: 0;
}

.legend-row {
  display: grid;
  grid-template-columns: auto minmax(0, 1fr) auto;
  align-items: center;
  gap: 10px;
  color: #475467;
}

.legend-name {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.legend-dot {
  width: 10px;
  height: 10px;
  border-radius: 999px;
}

.coverage-layout {
  display: grid;
  grid-template-columns: 140px minmax(0, 1fr);
  gap: 16px;
  align-items: center;
  margin-bottom: 16px;
}

.coverage-ring {
  display: grid;
  place-items: center;
  width: 140px;
  height: 140px;
  border-radius: 50%;
}

.coverage-ring-inner {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  width: 86px;
  height: 86px;
  background: #ffffff;
  border-radius: 50%;
  text-align: center;
}

.coverage-ring-inner strong {
  font-size: 22px;
  line-height: 1.1;
}

.coverage-ring-inner span {
  color: #667085;
  font-size: 12px;
}

.coverage-summary {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 10px;
}

.coverage-summary div {
  display: flex;
  flex-direction: column;
  gap: 4px;
  padding: 12px;
  background: #f8fafc;
  border-radius: 12px;
}

.coverage-summary span,
.coverage-summary strong {
  line-height: 1.2;
}

.coverage-summary span {
  color: #667085;
  font-size: 12px;
}

.coverage-summary strong {
  font-size: 18px;
}

.sparkline-card {
  padding: 12px;
  background: #f8fafc;
  border-radius: 12px;
}

.sparkline-head {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 8px;
}

.sparkline-head span {
  font-weight: 600;
}

.sparkline-head small {
  color: #667085;
}

.sparkline {
  display: block;
  width: 100%;
  height: 72px;
}

.sparkline-axis {
  stroke: #d9e2ec;
  stroke-width: 0.6;
}

.sparkline-line {
  fill: none;
  stroke: #2457d6;
  stroke-width: 1.8;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.sparkline-dot {
  fill: #2457d6;
}

.sparkline-labels {
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  gap: 8px;
  margin-top: 6px;
  color: #94a3b8;
  font-size: 11px;
  text-align: center;
}

.trend-legend {
  display: flex;
  gap: 14px;
  margin-bottom: 10px;
  color: #475467;
  font-size: 13px;
}

.trend-legend span {
  display: inline-flex;
  align-items: center;
  gap: 8px;
}

.trend-legend i {
  display: inline-block;
  width: 10px;
  height: 10px;
  border-radius: 999px;
}

.combo-chart {
  display: block;
  width: 100%;
  height: 300px;
}

.chart-grid line {
  stroke: #e5ebf1;
  stroke-dasharray: 1.5 2;
  stroke-width: 0.8;
}

.chart-line {
  fill: none;
  stroke-width: 1.8;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.chart-axis-label {
  fill: #667085;
  font-size: 5px;
  text-anchor: middle;
}

.compact-table :deep(.el-table__row) {
  height: 40px;
}

.compact-table :deep(.el-table__cell) {
  padding: 8px;
}

@media (max-width: 960px) {
  .analytics-grid {
    grid-template-columns: 1fr;
  }

  .coverage-layout,
  .pie-layout {
    grid-template-columns: 1fr;
  }

  .combo-chart {
    height: 260px;
  }
}

@media (max-width: 640px) {
  .header-actions {
    width: 100%;
  }

  .header-actions :deep(.el-tag),
  .header-actions :deep(.el-button) {
    flex: 1 1 auto;
  }

  .coverage-summary {
    grid-template-columns: 1fr;
  }

  .section-head,
  .panel-title {
    flex-direction: column;
    align-items: flex-start;
  }

  .sparkline-labels {
    gap: 4px;
    font-size: 10px;
  }

  .combo-chart {
    height: 240px;
  }
}
</style>
