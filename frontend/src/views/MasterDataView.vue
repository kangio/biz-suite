<template>
  <section class="page-header">
    <div>
      <h1>{{ title }}</h1>
    </div>
    <div class="topbar-actions">
      <el-button @click="loadRecords">刷新</el-button>
      <el-button type="primary" @click="openCreateDialog">新增</el-button>
    </div>
  </section>

  <section class="work-panel">
    <el-table
      :data="records"
      border
      empty-text="暂无数据"
      table-layout="auto"
      :fit="false"
      class="master-data-table"
    >
      <el-table-column prop="code" label="编码" min-width="96" />
      <el-table-column prop="name" label="名称" min-width="120" />
      <el-table-column v-if="isPartner" prop="contact_name" label="联系人" min-width="96" />
      <el-table-column v-if="isPartner || isWarehouse || isEmployee" prop="phone" label="电话" min-width="120" />
      <el-table-column v-if="isPartner || isWarehouse" prop="address" label="地址" min-width="160" />
      <el-table-column
        v-if="isPartner"
        prop="opening_balance"
        :label="openingBalanceLabel"
        align="right"
        min-width="112"
      />
      <el-table-column v-if="isEmployee" prop="position" label="岗位" min-width="96" />
      <el-table-column v-if="isEmployee" prop="department" label="部门" min-width="96" />
      <el-table-column v-if="isItem" prop="spec" label="规格型号" min-width="140" />
      <el-table-column v-if="isItem" prop="unit" label="单位" min-width="72" />
      <el-table-column v-if="isItem" :prop="priceField" label="单价" align="right" min-width="96">
        <template #default="{ row }">
          {{ formatMoney(row[priceField]) }}
        </template>
      </el-table-column>
      <el-table-column v-if="isItem" prop="current_qty" label="实时库存" align="right" min-width="112" />
      <el-table-column prop="remark" label="备注" min-width="120" />
      <el-table-column label="操作" width="112" fixed="right">
        <template #default="{ row }">
          <el-button link type="primary" @click="openEditDialog(row)">编辑</el-button>
          <el-button link type="danger" @click="deleteRecord(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
  </section>

  <el-dialog
    v-model="dialogVisible"
    :title="editingId ? `编辑${title}` : `新增${title}`"
    width="760px"
    destroy-on-close
  >
    <el-form :model="form" label-width="96px" class="master-data-dialog-form">
      <el-form-item label="名称">
        <el-input v-model="form.name" />
      </el-form-item>
      <el-form-item v-if="isPartner" label="联系人">
        <el-input v-model="form.contact_name" />
      </el-form-item>
      <el-form-item v-if="isPartner || isWarehouse || isEmployee" label="电话">
        <el-input v-model="form.phone" />
      </el-form-item>
      <el-form-item v-if="isPartner || isWarehouse" label="地址">
        <el-input v-model="form.address" />
      </el-form-item>
      <el-form-item v-if="isPartner" :label="openingBalanceLabel">
        <el-input-number
          v-model="form.opening_balance"
          :precision="2"
          :step="100"
          :controls="false"
        />
      </el-form-item>
      <el-form-item v-if="isPartner" label="备注">
        <el-input v-model="form.remark" type="textarea" :rows="3" />
      </el-form-item>
      <el-form-item v-if="isWarehouse" label="备注">
        <el-input v-model="form.remark" type="textarea" :rows="3" />
      </el-form-item>
      <el-form-item v-if="isEmployee" label="岗位">
        <el-input v-model="form.position" />
      </el-form-item>
      <el-form-item v-if="isEmployee" label="部门">
        <el-input v-model="form.department" />
      </el-form-item>
      <el-form-item v-if="isEmployee" label="备注">
        <el-input v-model="form.remark" type="textarea" :rows="3" />
      </el-form-item>
      <el-form-item v-if="isItem" label="规格型号">
        <el-input v-model="form.spec" />
      </el-form-item>
      <el-form-item v-if="isItem" label="单位">
        <el-input v-model="form.unit" />
      </el-form-item>
      <el-form-item v-if="isItem" label="单价">
        <el-input-number
          v-if="entityType === 'raw_material'"
          v-model="form.purchase_price"
          :precision="2"
          :step="1"
          :min="0"
          :controls="false"
        />
        <el-input-number
          v-else
          v-model="form.sale_price"
          :precision="2"
          :step="1"
          :min="0"
          :controls="false"
        />
      </el-form-item>
      <el-form-item v-if="isItem" label="初始库存">
        <el-input-number
          v-model="form.opening_qty"
          :precision="0"
          :step="1"
          :min="0"
          :controls="false"
        />
      </el-form-item>
      <el-form-item v-if="isItem" label="类别">
        <el-input v-model="form.category" />
      </el-form-item>
      <el-form-item v-if="isItem" label="备注">
        <el-input v-model="form.remark" type="textarea" :rows="3" />
      </el-form-item>
      <el-form-item v-if="!isPartner && !isWarehouse && !isEmployee && !isItem" label="备注">
        <el-input v-model="form.remark" type="textarea" :rows="3" />
      </el-form-item>
    </el-form>

    <template #footer>
      <div class="topbar-actions">
        <el-button @click="closeDialog">取消</el-button>
        <el-button type="primary" @click="saveRecord">
          {{ editingId ? "更新" : "保存" }}
        </el-button>
      </div>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ElMessage, ElMessageBox } from "element-plus";
import { computed, onMounted, reactive, ref, watch } from "vue";

import { apiClient } from "../api/client";

const props = defineProps<{
  title: string;
  entityType: string;
}>();

interface MasterRecord {
  id?: number;
  code: string;
  name: string;
  contact_name: string;
  phone: string;
  address: string;
  spec: string;
  unit: string;
  category: string;
  position: string;
  department: string;
  item_type?: string;
  sale_price?: string | number;
  purchase_price?: string | number;
  current_qty?: number;
  opening_qty?: number;
  opening_balance?: number;
  remark: string;
}

const isPartner = computed(() =>
  ["customer", "supplier"].includes(props.entityType)
);
const isItem = computed(() =>
  ["raw_material", "finished_good"].includes(props.entityType)
);
const isWarehouse = computed(() => props.entityType === "warehouse");
const isEmployee = computed(() => props.entityType === "employee");
const openingBalanceLabel = computed(() =>
  props.entityType === "supplier" ? "期初应付" : "期初应收"
);
const priceField = computed(() =>
  props.entityType === "raw_material" ? "purchase_price" : "sale_price"
);

const endpoint = computed(() => {
  if (props.entityType === "customer") {
    return "/customers/";
  }
  if (props.entityType === "supplier") {
    return "/suppliers/";
  }
  if (props.entityType === "warehouse") {
    return "/warehouses/";
  }
  if (props.entityType === "employee") {
    return "/employees/";
  }
  return "/items/";
});

const form = reactive<MasterRecord>({
  code: "",
  name: "",
  contact_name: "",
  phone: "",
  address: "",
  spec: "",
  unit: "",
  category: "",
  position: "",
  department: "",
  sale_price: 0,
  purchase_price: 0,
  opening_qty: 0,
  opening_balance: 0,
  remark: ""
});

const records = ref<MasterRecord[]>([]);
const editingId = ref<number | null>(null);
const dialogVisible = ref(false);

function resetForm() {
  Object.assign(form, {
    code: "",
    name: "",
    contact_name: "",
    phone: "",
    address: "",
    spec: "",
    unit: "",
    category: "",
    position: "",
    department: "",
    sale_price: 0,
    purchase_price: 0,
    opening_qty: 0,
    opening_balance: 0,
    remark: ""
  });
}

function openCreateDialog() {
  editingId.value = null;
  resetForm();
  dialogVisible.value = true;
}

function openEditDialog(record: MasterRecord) {
  editingId.value = record.id ?? null;
  Object.assign(form, {
    code: record.code ?? "",
    name: record.name ?? "",
    contact_name: record.contact_name ?? "",
    phone: record.phone ?? "",
    address: record.address ?? "",
    spec: record.spec ?? "",
    unit: record.unit ?? "",
    category: record.category ?? "",
    position: record.position ?? "",
    department: record.department ?? "",
    sale_price: Number(record.sale_price ?? 0),
    purchase_price: Number(record.purchase_price ?? 0),
    opening_qty: Number(record.opening_qty ?? 0),
    opening_balance: Number(record.opening_balance ?? 0),
    remark: record.remark ?? ""
  });
  dialogVisible.value = true;
}

function closeDialog() {
  dialogVisible.value = false;
  editingId.value = null;
  resetForm();
}

async function fetchAllRecords(url: string): Promise<MasterRecord[]> {
  const response = await apiClient.get<
    MasterRecord[] | { next: string | null; results: MasterRecord[] }
  >(url);

  if (Array.isArray(response.data)) {
    return response.data;
  }

  const rows = [...response.data.results];
  if (response.data.next) {
    const nextUrl = new URL(response.data.next);
    const nextPath = nextUrl.pathname.replace(/^\/api/, "");
    rows.push(...(await fetchAllRecords(`${nextPath}${nextUrl.search}`)));
  }
  return rows;
}

async function loadRecords() {
  try {
    const rows = await fetchAllRecords(endpoint.value);
    records.value = isItem.value
      ? rows.filter((row) => row.item_type === props.entityType)
      : rows;
  } catch {
    ElMessage.error("读取基础信息失败");
  }
}

function formatMoney(value: string | number | null | undefined) {
  const amount = Number(value ?? 0);
  if (!Number.isFinite(amount)) {
    return "";
  }
  return amount.toFixed(2);
}

async function saveRecord() {
  if (!form.name) {
    ElMessage.error("名称必填，编码由系统自动生成");
    return;
  }

  const { code: _code, ...recordPayload } = form;
  if (!isPartner.value) {
    delete recordPayload.opening_balance;
  }
  const payload = isItem.value
    ? { ...recordPayload, item_type: props.entityType }
    : { ...recordPayload };

  if (editingId.value) {
    await apiClient.patch(`${endpoint.value}${editingId.value}/`, payload);
    ElMessage.success("已更新");
  } else {
    await apiClient.post(endpoint.value, payload);
    ElMessage.success("已保存");
  }
  closeDialog();
  await loadRecords();
}

async function deleteRecord(record: MasterRecord) {
  try {
    await ElMessageBox.confirm(
      "删除后不可恢复；如果存在关联单据、收付款记录或明细，系统会拒绝删除。",
      "确认删除",
      { type: "warning" }
    );
  } catch {
    return;
  }

  try {
    await apiClient.delete(`${endpoint.value}${record.id}/`);
    ElMessage.success("已删除");
    await loadRecords();
  } catch (error: any) {
    const message =
      error?.response?.data?.detail || "删除失败，可能存在关联数据，无法直接删除";
    ElMessage.error(message);
  }
}

watch(
  () => props.entityType,
  async () => {
    closeDialog();
    await loadRecords();
  }
);

onMounted(loadRecords);
</script>

<style scoped>
.master-data-table {
  width: 100%;
}

.master-data-table :deep(.cell) {
  overflow: visible;
  text-overflow: clip;
  white-space: nowrap;
}

.master-data-dialog-form {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px 16px;
}

.master-data-dialog-form :deep(.el-form-item) {
  margin-bottom: 0;
  width: 100%;
}

.master-data-dialog-form :deep(.el-input),
.master-data-dialog-form :deep(.el-select),
.master-data-dialog-form :deep(.el-textarea),
.master-data-dialog-form :deep(.el-input-number) {
  width: 100%;
}

.master-data-dialog-form :deep(.el-form-item__content) {
  width: 100%;
}

.master-data-dialog-form :deep(.el-input-number .el-input__inner) {
  text-align: left;
}

.master-data-dialog-form :deep(.el-textarea__inner) {
  min-height: 88px;
}

@media (max-width: 640px) {
  .master-data-dialog-form {
    grid-template-columns: 1fr;
  }
}
</style>
