<template>
  <section class="page-header no-print">
    <div>
      <h1>{{ baseTitle }}</h1>
    </div>
    <div class="topbar-actions no-print">
      <el-button @click="printPage">打印</el-button>
      <el-button>导出</el-button>
    </div>
  </section>

  <section v-if="isReconciliation" class="work-panel report-filter-panel no-print">
    <el-form :model="filters" label-width="96px" class="report-filter">
      <el-form-item :label="partnerLabel">
        <el-select
          v-model="filters.partnerId"
          filterable
          clearable
          placeholder="请选择"
        >
          <el-option
            v-for="option in partnerOptions"
            :key="option.id"
            :label="option.name"
            :value="option.id"
          />
        </el-select>
      </el-form-item>
      <el-form-item label="时间范围" class="date-filter-item">
        <div class="date-filter-pair">
          <el-date-picker
            v-model="filters.startDate"
            type="date"
            value-format="YYYY-MM-DD"
            clearable
            placeholder="开始日期"
          />
          <el-date-picker
            v-model="filters.endDate"
            type="date"
            value-format="YYYY-MM-DD"
            clearable
            placeholder="结束日期"
          />
        </div>
      </el-form-item>
      <el-form-item v-if="props.partnerType === 'customer'" label="余额依据">
        <el-radio-group v-model="filters.balanceBasis">
          <el-radio-button label="delivery">销售发货</el-radio-button>
          <el-radio-button label="invoice">开票记录</el-radio-button>
        </el-radio-group>
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="loadReconciliation">查询</el-button>
        <el-button @click="resetFilters">重置</el-button>
      </el-form-item>
    </el-form>
  </section>

  <section v-else class="work-panel report-filter-panel no-print">
    <el-form :model="filters" label-width="96px" class="report-filter">
      <el-form-item label="日期范围" class="date-filter-item">
        <div class="date-filter-pair">
          <el-date-picker
            v-model="filters.startDate"
            type="date"
            value-format="YYYY-MM-DD"
            clearable
            placeholder="开始日期"
          />
          <el-date-picker
            v-model="filters.endDate"
            type="date"
            value-format="YYYY-MM-DD"
            clearable
            placeholder="结束日期"
          />
        </div>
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

  <section class="work-panel print-area report-print-area">
    <div class="report-print-title">
      <div class="report-print-title-main">{{ reportTitleName }}</div>
      <div v-if="reportTitleRange" class="report-print-title-range">{{ reportTitleRange }}</div>
    </div>
    <div v-if="isReconciliation" class="reconciliation-summary no-print">
      <div>
        <span>期初结余</span>
        <strong>{{ summary.opening_balance }}</strong>
      </div>
      <div>
        <span>{{ periodSalesLabel }}</span>
        <strong>{{ summary.period_sales }}</strong>
      </div>
      <div v-if="props.partnerType === 'customer'">
        <span>本期开票</span>
        <strong>{{ summary.period_invoice }}</strong>
      </div>
      <div>
        <span>{{ periodReceiptLabel }}</span>
        <strong>{{ summary.period_receipt }}</strong>
      </div>
      <div>
        <span>期末结余</span>
        <strong>{{ summary.ending_balance }}</strong>
      </div>
    </div>
    <el-table
      class="reconciliation-print-table"
      :data="rows"
      border
      empty-text="暂无数据"
      :header-cell-style="centerHeader"
    >
      <el-table-column prop="date" label="日期" width="120" header-align="center" />
      <el-table-column prop="business_type" label="业务类型" width="100" header-align="center" />
      <el-table-column prop="document_no" label="单号" width="170" header-align="center" />
      <el-table-column prop="item_name" label="品名" min-width="160" header-align="center" />
      <el-table-column prop="spec" label="规格" min-width="130" header-align="center" />
      <el-table-column prop="unit" label="单位" width="80" header-align="center" />
      <el-table-column label="借方" align="center" header-align="center">
        <el-table-column prop="debit_quantity" label="数量" width="100" align="right" header-align="center" />
        <el-table-column prop="debit_unit_price" label="单价" width="110" align="right" header-align="center" />
        <el-table-column prop="debit_amount" label="金额" width="120" align="right" header-align="center" />
      </el-table-column>
      <el-table-column prop="invoice_amount" label="开票金额" width="120" align="right" header-align="center" />
      <el-table-column prop="credit_amount" label="贷方" width="120" align="right" header-align="center" />
      <el-table-column prop="direction" label="方向" width="80" header-align="center" />
      <el-table-column prop="balance" label="余额" width="120" align="right" header-align="center" />
      <el-table-column prop="remark" label="备注" min-width="160" header-align="center" />
    </el-table>

    <table v-if="isReconciliation" class="reconciliation-print-native">
      <colgroup>
        <col class="rp-date" />
        <col class="rp-type" />
        <col class="rp-no" />
        <col class="rp-item" />
        <col class="rp-spec" />
        <col class="rp-unit" />
        <col class="rp-qty" />
        <col class="rp-price" />
        <col class="rp-money" />
        <col class="rp-money" />
        <col class="rp-money" />
        <col class="rp-dir" />
        <col class="rp-money" />
        <col class="rp-remark" />
      </colgroup>
      <thead>
        <tr>
          <th rowspan="2">日期</th>
          <th rowspan="2">业务类型</th>
          <th rowspan="2">单号</th>
          <th rowspan="2">品名</th>
          <th rowspan="2">规格</th>
          <th rowspan="2">单位</th>
          <th colspan="3">借方</th>
          <th rowspan="2">开票金额</th>
          <th rowspan="2">贷方</th>
          <th rowspan="2">方向</th>
          <th rowspan="2">余额</th>
          <th rowspan="2">备注</th>
        </tr>
        <tr>
          <th>数量</th>
          <th>单价</th>
          <th>金额</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="(row, index) in rows" :key="index">
          <td>{{ row.date }}</td>
          <td>{{ row.business_type }}</td>
          <td>{{ row.document_no }}</td>
          <td>{{ row.item_name }}</td>
          <td>{{ row.spec }}</td>
          <td>{{ row.unit }}</td>
          <td class="text-right">{{ row.debit_quantity }}</td>
          <td class="text-right">{{ row.debit_unit_price }}</td>
          <td class="text-right">{{ row.debit_amount }}</td>
          <td class="text-right">{{ row.invoice_amount }}</td>
          <td class="text-right">{{ row.credit_amount }}</td>
          <td>{{ row.direction }}</td>
          <td class="text-right">{{ row.balance }}</td>
          <td>{{ row.remark }}</td>
        </tr>
      </tbody>
    </table>
  </section>
</template>

<script setup lang="ts">
import { ElMessage } from "element-plus";
import { computed, onBeforeUnmount, onMounted, reactive, ref, watch } from "vue";

import { apiClient } from "../api/client";

type PartnerType = "customer" | "supplier";
type BalanceBasis = "delivery" | "invoice";

interface PartnerOption {
  id: number;
  name: string;
}

const props = defineProps<{
  title: string;
  partnerType?: PartnerType;
}>();

const baseTitle = computed(() => props.title);
const isReconciliation = computed(() => Boolean(props.partnerType));
const partnerLabel = computed(() =>
  props.partnerType === "supplier" ? "供应商名称" : "客户名称"
);
const periodSalesLabel = computed(() =>
  props.partnerType === "supplier" ? "本期采购" : "本期销售"
);
const periodReceiptLabel = computed(() =>
  props.partnerType === "supplier" ? "本期付款" : "本期收款"
);

const filters = reactive({
  startDate: "",
  endDate: "",
  balanceBasis: "delivery" as BalanceBasis,
  code: "",
  name: "",
  partnerId: ""
});

const partnerOptions = ref<PartnerOption[]>([]);
const rows = ref<ReconciliationRow[]>([]);

const centerHeader = {
  textAlign: "center"
};

const summary = reactive({
  opening_balance: "0.00",
  period_sales: "0.00",
  period_invoice: "0.00",
  period_receipt: "0.00",
  ending_balance: "0.00"
});

interface ReconciliationRow {
  date: string;
  business_type: string;
  document_no: string;
  item_name: string;
  spec: string;
  unit: string;
  debit_quantity: string;
  debit_unit_price: string;
  debit_amount: string;
  invoice_amount: string;
  credit_amount: string;
  direction: string;
  balance: string;
  remark: string;
}

interface ReconciliationResponse {
  summary: typeof summary;
  rows: ReconciliationRow[];
}

const previousTitle = document.title;

const selectedPartnerName = computed(() => {
  const selected = partnerOptions.value.find(
    (option) => String(option.id) === String(filters.partnerId)
  );
  return selected?.name || "";
});

const reportTitleName = computed(() => {
  if (!isReconciliation.value) {
    return props.title;
  }

  return selectedPartnerName.value
    ? `${selectedPartnerName.value}对账单`
    : `${props.title}单`;
});

const reportTitleRange = computed(() => {
  if (!isReconciliation.value) {
    return "";
  }

  if (!filters.startDate && !filters.endDate) {
    return "";
  }

  const startText = filters.startDate ? formatDate(filters.startDate) : "不限";
  const endText = filters.endDate ? formatDate(filters.endDate) : "不限";
  return `(${startText}-${endText})`;
});

async function fetchAllRecords<T>(url: string): Promise<T[]> {
  const response = await apiClient.get<T[] | { next: string | null; results: T[] }>(url);
  if (Array.isArray(response.data)) {
    return response.data;
  }

  const records = [...response.data.results];
  if (response.data.next) {
    const nextUrl = new URL(response.data.next);
    const nextPath = nextUrl.pathname.replace(/^\/api/, "");
    records.push(...(await fetchAllRecords<T>(`${nextPath}${nextUrl.search}`)));
  }
  return records;
}

async function loadPartners() {
  if (!props.partnerType) {
    return;
  }

  const endpoint = props.partnerType === "supplier" ? "/suppliers/" : "/customers/";
  try {
    const records = await fetchAllRecords<PartnerOption>(endpoint);
    partnerOptions.value = records;
  } catch {
    ElMessage.error("读取对账对象失败");
  }
}

async function loadReconciliation() {
  if (!filters.partnerId) {
    resetReportData();
    return;
  }

  const params = new URLSearchParams();
  const partnerParam =
    props.partnerType === "supplier" ? "supplier_id" : "customer_id";
  params.set(partnerParam, String(filters.partnerId));
  if (filters.startDate) {
    params.set("start_date", filters.startDate);
  }
  if (filters.endDate) {
    params.set("end_date", filters.endDate);
  }
  if (props.partnerType === "customer") {
    params.set("basis", filters.balanceBasis);
  }
  const endpoint =
    props.partnerType === "supplier"
      ? "/reports/supplier-reconciliation/"
      : "/reports/customer-reconciliation/";

  try {
    const response = await apiClient.get<ReconciliationResponse>(
      `${endpoint}?${params.toString()}`
    );
    Object.assign(summary, response.data.summary);
    rows.value = response.data.rows;
  } catch {
    ElMessage.error("读取对账数据失败");
  }
}

function resetFilters() {
  filters.startDate = "";
  filters.endDate = "";
  filters.balanceBasis = "delivery";
  filters.code = "";
  filters.name = "";
  filters.partnerId = "";
  resetReportData();
}

function resetReportData() {
  rows.value = [];
  Object.assign(summary, {
    opening_balance: "0.00",
    period_sales: "0.00",
    period_invoice: "0.00",
    period_receipt: "0.00",
    ending_balance: "0.00"
  });
}

function printPage() {
  window.print();
}

watch(
  [reportTitleName, reportTitleRange],
  ([name, range]) => {
    document.title = range ? `${name}${range}` : name;
  },
  { immediate: true }
);

watch(
  () => props.partnerType,
  async () => {
    partnerOptions.value = [];
    resetFilters();
    await loadPartners();
  }
);

onMounted(() => {
  void loadPartners();
});

onBeforeUnmount(() => {
  document.title = previousTitle;
});

function formatDate(value: string) {
  return value.replace(/-/g, "/");
}
</script>
