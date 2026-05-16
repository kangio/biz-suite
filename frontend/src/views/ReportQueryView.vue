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
      <el-form-item label="时间范围">
        <el-date-picker
          v-model="filters.dateRange"
          type="daterange"
          value-format="YYYY-MM-DD"
          start-placeholder="开始日期"
          end-placeholder="结束日期"
        />
      </el-form-item>
      <el-form-item>
        <el-button type="primary">查询</el-button>
        <el-button @click="resetFilters">重置</el-button>
      </el-form-item>
    </el-form>
  </section>

  <section v-else class="work-panel report-filter-panel no-print">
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
    <div class="report-print-title">
      <div class="report-print-title-main">{{ reportTitleName }}</div>
      <div v-if="reportTitleRange" class="report-print-title-range">{{ reportTitleRange }}</div>
    </div>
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
import { ElMessage } from "element-plus";
import { computed, onBeforeUnmount, onMounted, reactive, ref, watch } from "vue";

import { apiClient } from "../api/client";

type PartnerType = "customer" | "supplier";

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

const filters = reactive({
  dateRange: [] as string[],
  code: "",
  name: "",
  partnerId: ""
});

const partnerOptions = ref<PartnerOption[]>([]);
const rows = [
  {
    date: "2026-05-13",
    document_no: "YB-001",
    summary: "期初余额",
    debit: "0.00",
    credit: "0.00",
    balance: "0.00"
  }
];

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

  const [startDate, endDate] = filters.dateRange;
  if (!startDate || !endDate) {
    return "";
  }

  return `(${formatDate(startDate)}-${formatDate(endDate)})`;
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

function resetFilters() {
  filters.dateRange = [];
  filters.code = "";
  filters.name = "";
  filters.partnerId = "";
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
