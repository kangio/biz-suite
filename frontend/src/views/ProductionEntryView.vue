<template>
  <section class="page-header">
    <div>
      <h1>{{ title }}</h1>
      <p>保存后自动生成单号，记录员工计件工资。</p>
    </div>
    <el-button type="primary" @click="saveRecord">保存</el-button>
  </section>

  <section class="work-panel">
    <el-form :model="form" label-width="96px" class="document-form">
      <div class="form-grid">
        <el-form-item label="单号">
          <el-input model-value="保存后自动生成" disabled />
        </el-form-item>
        <el-form-item label="日期">
          <el-date-picker
            v-model="form.work_date"
            type="date"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>
        <el-form-item label="员工">
          <el-select
            v-model="form.employee_id"
            filterable
            placeholder="请选择员工"
            @change="onEmployeeChange"
          >
            <el-option
              v-for="employee in employees"
              :key="employee.id"
              :label="`${employee.code} ${employee.name}`"
              :value="employee.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="工序/内容">
          <el-input v-model="form.work_content" placeholder="例如：组装、包装、下料" />
        </el-form-item>
        <el-form-item label="件数">
          <el-input-number v-model="form.piece_count" :precision="0" :min="0" />
        </el-form-item>
        <el-form-item label="单价">
          <el-input-number v-model="form.unit_wage" :precision="2" :min="0" />
        </el-form-item>
        <el-form-item label="金额">
          <el-input :model-value="computedAmount.toFixed(2)" disabled />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.remark" type="textarea" :rows="3" />
        </el-form-item>
      </div>
    </el-form>
  </section>

  <section class="work-panel">
    <div class="panel-title">
      <h2>最近录入</h2>
      <el-button @click="loadRecords">刷新</el-button>
    </div>

    <el-table :data="records" border empty-text="暂无记录">
      <el-table-column prop="work_date" label="日期" width="120" />
      <el-table-column prop="record_no" label="单号" width="180" />
      <el-table-column prop="employee_name" label="员工" min-width="140" />
      <el-table-column prop="work_content" label="工序/内容" min-width="160" />
      <el-table-column prop="piece_count" label="件数" width="100" align="right" />
      <el-table-column prop="unit_wage" label="单价" width="120" align="right" />
      <el-table-column prop="amount" label="金额" width="120" align="right" />
      <el-table-column prop="remark" label="备注" min-width="160" />
    </el-table>
  </section>
</template>

<script setup lang="ts">
import { ElMessage } from "element-plus";
import { computed, onMounted, reactive, ref } from "vue";

import { apiClient } from "../api/client";
import type { EmployeeOption, ProductionWageRecord } from "../types";

const props = defineProps<{
  title: string;
}>();

const today = new Date().toISOString().slice(0, 10);

const employees = ref<EmployeeOption[]>([]);
const records = ref<ProductionWageRecord[]>([]);

const form = reactive({
  work_date: today,
  employee_id: null as number | null,
  employee_code: "",
  employee_name: "",
  work_content: "",
  piece_count: 0,
  unit_wage: 0,
  remark: ""
});

const computedAmount = computed(
  () => Number(form.piece_count || 0) * Number(form.unit_wage || 0)
);

async function fetchAll<T>(url: string): Promise<T[]> {
  const response = await apiClient.get<T[] | { next: string | null; results: T[] }>(url);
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

async function loadEmployees() {
  employees.value = await fetchAll<EmployeeOption>("/employees/");
}

async function loadRecords() {
  records.value = await fetchAll<ProductionWageRecord>("/production-wage-records/");
}

function onEmployeeChange(value: number) {
  const employee = employees.value.find((row) => row.id === value);
  if (!employee) {
    return;
  }
  form.employee_code = employee.code;
  form.employee_name = employee.name;
}

function resetForm() {
  form.work_date = today;
  form.employee_id = null;
  form.employee_code = "";
  form.employee_name = "";
  form.work_content = "";
  form.piece_count = 0;
  form.unit_wage = 0;
  form.remark = "";
}

async function saveRecord() {
  if (!form.employee_id) {
    ElMessage.error("请选择员工");
    return;
  }
  if (form.piece_count <= 0) {
    ElMessage.error("件数必须大于 0");
    return;
  }

  await apiClient.post("/production-wage-records/", {
    work_date: form.work_date,
    employee: form.employee_id,
    work_content: form.work_content,
    piece_count: form.piece_count,
    unit_wage: form.unit_wage,
    remark: form.remark
  });
  ElMessage.success("已保存");
  resetForm();
  await loadRecords();
}

onMounted(async () => {
  await loadEmployees();
  await loadRecords();
});
</script>
