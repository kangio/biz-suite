<template>
  <section class="page-header">
    <div>
      <h1>{{ title }}</h1>
      <p v-if="editingDocumentId">正在编辑：{{ form.document_no }}</p>
    </div>
    <div class="topbar-actions">
      <el-button v-if="editingDocumentId" @click="resetForm">取消编辑</el-button>
      <el-button type="primary" @click="saveDocument">
        {{ editingDocumentId ? "保存修改" : "保存" }}
      </el-button>
    </div>
  </section>

  <section class="work-panel">
    <div class="panel-title">
      <h2>{{ editingDocumentId ? "编辑单据" : "新建单据" }}</h2>
    </div>
    <el-form :model="form" label-width="96px" class="document-form">
      <div class="form-grid">
        <el-form-item label="单号">
          <el-input v-model="form.document_no" disabled placeholder="保存后自动生成" />
        </el-form-item>
        <el-form-item label="日期">
          <el-date-picker
            v-model="form.document_date"
            type="date"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>
        <el-form-item :label="partnerLabel">
          <el-select
            v-model="form.partner_id"
            filterable
            placeholder="请选择"
            @change="onPartnerChange"
          >
            <el-option
              v-for="partner in partners"
              :key="partner.id"
              :label="`${partner.code} ${partner.name}`"
              :value="partner.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="往来编码">
          <el-input v-model="form.partner_code" disabled />
        </el-form-item>
        <el-form-item label="联系人">
          <el-input v-model="form.contact_name" disabled />
        </el-form-item>
        <el-form-item label="联系电话">
          <el-input v-model="form.phone" disabled />
        </el-form-item>
        <el-form-item label="地址">
          <el-input v-model="form.address" disabled />
        </el-form-item>
        <el-form-item label="运输方式">
          <el-input v-model="form.shipping_method" />
        </el-form-item>
        <el-form-item v-if="props.documentType === 'finished_sale_out'" label="送货人">
          <el-select v-model="form.delivery_person" clearable filterable placeholder="请选择员工">
            <el-option
              v-for="employee in employees"
              :key="employee.id"
              :label="employee.name"
              :value="employee.name"
            />
          </el-select>
        </el-form-item>
        <el-form-item v-if="props.documentType === 'finished_sale_out'" label="经手人">
          <el-select v-model="form.handler" clearable filterable placeholder="请选择员工">
            <el-option
              v-for="employee in employees"
              :key="employee.id"
              :label="employee.name"
              :value="employee.name"
            />
          </el-select>
        </el-form-item>
      </div>

      <div class="panel-title">
        <h2>明细行</h2>
        <el-button @click="addLine">新增行</el-button>
      </div>
      <el-table :data="form.lines" border class="document-lines-table">
        <el-table-column label="仓库" width="160" align="center" header-align="center">
          <template #default="{ row }">
            <el-select v-model="row.warehouse" filterable placeholder="请选择">
              <el-option
                v-for="warehouse in warehouses"
                :key="warehouse.id"
                :label="`${warehouse.code} ${warehouse.name}`"
                :value="warehouse.code"
              />
            </el-select>
          </template>
        </el-table-column>
        <el-table-column label="业务类型" width="130" align="center" header-align="center">
          <template #default="{ row }">
            <el-input v-model="row.business_type" />
          </template>
        </el-table-column>
        <el-table-column label="货品" min-width="220" align="center" header-align="center">
          <template #default="{ row }">
            <el-select
              v-model="row.item"
              filterable
              placeholder="请选择"
              @change="(value: number) => onItemChange(row, value)"
            >
              <el-option
                v-for="item in items"
                :key="item.id"
                :label="`${item.code} ${item.name} ${item.spec}`"
                :value="item.id"
              />
            </el-select>
          </template>
        </el-table-column>
        <el-table-column prop="unit" label="单位" width="80" align="center" header-align="center" />
        <el-table-column label="单价" width="96" align="center" header-align="center">
          <template #default="{ row }">
            <span class="readonly-number">{{ formatMoney(row.unit_price) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="数量" width="112" align="center" header-align="center">
          <template #default="{ row }">
            <el-input
              :model-value="quantityInputValue(row.quantity)"
              inputmode="decimal"
              placeholder="数量"
              @input="(value: string) => updateQuantity(row, value)"
              @focus="selectInputText"
            />
          </template>
        </el-table-column>
        <el-table-column label="折扣" width="104" align="center" header-align="center">
          <template #default="{ row }">
            <el-input
              :model-value="discountInputValue(row.discount_rate)"
              inputmode="decimal"
              placeholder="折扣"
              @input="(value: string) => updateDiscount(row, value)"
              @focus="selectInputText"
            />
          </template>
        </el-table-column>
        <el-table-column label="金额" width="112" align="center" header-align="center">
          <template #default="{ row }">
            {{ lineAmount(row).toFixed(2) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="90" fixed="right" align="center" header-align="center">
          <template #default="{ $index }">
            <el-button link type="danger" @click="removeLine($index)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="document-total">合计金额：{{ totalAmount.toFixed(2) }}</div>
    </el-form>
  </section>

  <section v-if="props.documentType === 'finished_sale_out'" class="work-panel document-history-panel">
    <div class="panel-title">
      <h2>历史单据管理</h2>
      <span class="document-query-count">
        {{ hasActiveFilters ? "筛选结果" : "最近 5 条" }} · 共 {{ visibleDocuments.length }} 条
      </span>
    </div>

    <el-form :model="historyFilters" label-width="88px" class="report-filter">
      <el-form-item label="单号">
        <el-input v-model="historyFilters.keyword" clearable placeholder="单号、客户名" />
      </el-form-item>
      <el-form-item label="客户">
        <el-select
          v-model="historyFilters.partnerId"
          clearable
          filterable
          placeholder="请选择客户"
        >
          <el-option
            v-for="partner in partners"
            :key="partner.id"
            :label="`${partner.code} ${partner.name}`"
            :value="partner.id"
          />
        </el-select>
      </el-form-item>
      <el-form-item label="日期范围" class="date-filter-item">
        <div class="date-filter-pair">
          <el-date-picker
            v-model="historyFilters.startDate"
            type="date"
            value-format="YYYY-MM-DD"
            clearable
            placeholder="开始日期"
          />
          <el-date-picker
            v-model="historyFilters.endDate"
            type="date"
            value-format="YYYY-MM-DD"
            clearable
            placeholder="结束日期"
          />
        </div>
      </el-form-item>
      <el-form-item>
        <el-button @click="resetHistoryFilters">重置</el-button>
        <el-button type="primary" @click="loadDocuments">刷新</el-button>
      </el-form-item>
    </el-form>

    <el-table :data="visibleDocuments" border empty-text="暂无记录">
      <el-table-column prop="document_date" label="日期" width="120" />
      <el-table-column prop="document_no" label="单号" width="180" />
      <el-table-column prop="partner_name" label="客户" min-width="180" />
      <el-table-column prop="total_amount" label="金额" width="140" align="right" />
      <el-table-column label="操作" width="180" fixed="right">
        <template #default="{ row }">
          <el-button link type="primary" @click="editDocument(row)">编辑</el-button>
          <el-button link type="primary" @click="printDocument(row.id)">打印</el-button>
          <el-button link type="danger" @click="deleteDocument(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
  </section>
</template>

<script setup lang="ts">
import { ElMessage, ElMessageBox } from "element-plus";
import { computed, onMounted, reactive, ref, watch } from "vue";
import { useRouter } from "vue-router";

import { apiClient } from "../api/client";
import type {
  BusinessDocument,
  BusinessDocumentLine,
  EmployeeOption,
  ItemOption,
  PartnerOption,
  WarehouseOption
} from "../types";

const props = defineProps<{
  title: string;
  documentType: string;
}>();

const router = useRouter();
const today = new Date().toISOString().slice(0, 10);
const supplierDocumentTypes = ["raw_purchase_in", "finished_production_in"];
const rawItemDocumentTypes = ["raw_purchase_in", "raw_sale_out"];

const partnerKind = computed(() =>
  supplierDocumentTypes.includes(props.documentType) ? "supplier" : "customer"
);
const partnerLabel = computed(() =>
  partnerKind.value === "supplier" ? "供应商" : "客户"
);
const itemType = computed(() =>
  rawItemDocumentTypes.includes(props.documentType) ? "raw_material" : "finished_good"
);

const partners = ref<PartnerOption[]>([]);
const items = ref<ItemOption[]>([]);
const warehouses = ref<WarehouseOption[]>([]);
const employees = ref<EmployeeOption[]>([]);
const documents = ref<BusinessDocument[]>([]);
const editingDocumentId = ref<number | null>(null);

const historyFilters = reactive({
  keyword: "",
  partnerId: null as number | null,
  startDate: "",
  endDate: ""
});

const hasActiveFilters = computed(() =>
  Boolean(
    historyFilters.keyword.trim() ||
      historyFilters.partnerId !== null ||
      historyFilters.startDate ||
      historyFilters.endDate
  )
);

const visibleDocuments = computed(() => {
  const sorted = [...documents.value].sort((left, right) => {
    if (left.document_date !== right.document_date) {
      return right.document_date.localeCompare(left.document_date);
    }
    return right.id - left.id;
  });

  const filtered = sorted.filter((row) => {
    const keyword = historyFilters.keyword.trim().toLowerCase();

    if (keyword) {
      const matched = [row.document_no, row.partner_name, row.partner_code]
        .filter(Boolean)
        .some((value) => value.toLowerCase().includes(keyword));
      if (!matched) {
        return false;
      }
    }

    if (historyFilters.partnerId !== null && row.customer !== historyFilters.partnerId) {
      return false;
    }

    if (historyFilters.startDate && row.document_date < historyFilters.startDate) {
      return false;
    }
    if (historyFilters.endDate && row.document_date > historyFilters.endDate) {
      return false;
    }

    return true;
  });

  return hasActiveFilters.value ? filtered : sorted.slice(0, 5);
});

function newLine(lineNo: number): BusinessDocumentLine {
  return {
    line_no: lineNo,
    warehouse: "",
    business_type: props.title,
    item: null,
    item_code: "",
    item_name: "",
    spec: "",
    unit: "",
    unit_price: 0,
    quantity: 0,
    discount_rate: 1.0,
    amount: 0,
    remark: ""
  };
}

const form = reactive({
  document_no: "",
  document_type: props.documentType,
  document_date: today,
  partner_id: null as number | null,
  partner_code: "",
  partner_name: "",
  contact_name: "",
  phone: "",
  address: "",
  shipping_method: "",
  delivery_person: "",
  handler: "",
  status: "confirmed",
  remark: "",
  lines: [newLine(1)]
});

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

async function loadOptions() {
  partners.value = await fetchAll<PartnerOption>(
    partnerKind.value === "supplier" ? "/suppliers/" : "/customers/"
  );
  const allItems = await fetchAll<ItemOption>("/items/");
  items.value = allItems.filter((item) => item.item_type === itemType.value);
  warehouses.value = await fetchAll<WarehouseOption>("/warehouses/");
  employees.value = await fetchAll<EmployeeOption>("/employees/");
}

async function loadDocuments() {
  if (props.documentType !== "finished_sale_out") {
    return;
  }
  const rows = await fetchAll<BusinessDocument>("/business-documents/");
  documents.value = rows.filter((row) => row.document_type === "finished_sale_out");
}

function onPartnerChange(value: number) {
  const partner = partners.value.find((row) => row.id === value);
  if (!partner) {
    return;
  }
  form.partner_code = partner.code;
  form.partner_name = partner.name;
  form.contact_name = partner.contact_name;
  form.phone = partner.phone;
  form.address = partner.address;
}

function onItemChange(row: BusinessDocumentLine, value: number) {
  const item = items.value.find((current) => current.id === value);
  if (!item) {
    return;
  }
  row.item = item.id;
  row.item_code = item.code;
  row.item_name = item.name;
  row.spec = item.spec;
  row.unit = item.unit;
  row.unit_price = isPurchaseDocument.value
    ? Number(item.purchase_price || item.sale_price || 0)
    : Number(item.sale_price || item.purchase_price || 0);
}

const isPurchaseDocument = computed(() =>
  ["raw_purchase_in", "finished_production_in"].includes(props.documentType)
);

function lineAmount(row: BusinessDocumentLine) {
  return Number(row.unit_price || 0) * Number(row.quantity || 0) * Number(row.discount_rate || 1);
}

const totalAmount = computed(() => form.lines.reduce((sum, row) => sum + lineAmount(row), 0));

function formatMoney(value: string | number | null | undefined) {
  const amount = Number(value ?? 0);
  if (!Number.isFinite(amount)) {
    return "";
  }
  return amount.toFixed(2);
}

function quantityInputValue(value: string | number | null | undefined) {
  const quantity = Number(value ?? 0);
  if (!Number.isFinite(quantity) || quantity <= 0) {
    return "";
  }
  return `${quantity}`;
}

function updateQuantity(row: BusinessDocumentLine, value: string) {
  const normalized = value.replace(/[^\d.]/g, "").replace(/(\..*)\./g, "$1");
  row.quantity = normalized ? Number(normalized) : 0;
}

function discountInputValue(value: string | number | null | undefined) {
  const discount = Number(value ?? 1);
  if (!Number.isFinite(discount)) {
    return "1.0";
  }
  return discount === 1 ? "1.0" : `${discount}`;
}

function updateDiscount(row: BusinessDocumentLine, value: string) {
  const normalized = value.replace(/[^\d.]/g, "").replace(/(\..*)\./g, "$1");
  row.discount_rate = normalized ? Number(normalized) : 0;
}

function selectInputText(event: FocusEvent) {
  const input = event.target;
  if (input instanceof HTMLInputElement) {
    input.select();
  }
}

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

function resetHistoryFilters() {
  historyFilters.keyword = "";
  historyFilters.partnerId = null;
  historyFilters.startDate = "";
  historyFilters.endDate = "";
}

function resetForm() {
  editingDocumentId.value = null;
  form.document_no = "";
  form.document_type = props.documentType;
  form.document_date = today;
  form.partner_id = null;
  form.partner_code = "";
  form.partner_name = "";
  form.contact_name = "";
  form.phone = "";
  form.address = "";
  form.shipping_method = "";
  form.delivery_person = "";
  form.handler = "";
  form.status = "confirmed";
  form.remark = "";
  form.lines = [newLine(1)];
}

function editDocument(row: BusinessDocument) {
  editingDocumentId.value = row.id;
  form.document_no = row.document_no;
  form.document_type = row.document_type;
  form.document_date = row.document_date;
  form.partner_id = partnerKind.value === "customer" ? row.customer ?? null : row.supplier ?? null;
  form.partner_code = row.partner_code;
  form.partner_name = row.partner_name;
  form.contact_name = row.contact_name;
  form.phone = row.phone;
  form.address = row.address;
  form.shipping_method = row.shipping_method;
  form.delivery_person = row.delivery_person;
  form.handler = row.handler;
  form.status = row.status;
  form.remark = row.remark;
  form.lines = (row.lines && row.lines.length > 0 ? row.lines : [newLine(1)]).map(
    (line, index) => ({
      line_no: index + 1,
      warehouse: line.warehouse,
      business_type: line.business_type,
      item: line.item ?? null,
      item_code: line.item_code,
      item_name: line.item_name,
      spec: line.spec,
      unit: line.unit,
      unit_price: Number(line.unit_price || 0),
      quantity: Number(line.quantity || 0),
      discount_rate: Number(line.discount_rate || 1),
      amount: Number(line.amount || 0),
      remark: line.remark
    })
  );
}

function printDocument(id: number) {
  router.push(`/documents/${id}/print`);
}

function documentPayload() {
  const lines = form.lines.map((line) => ({
    line_no: line.line_no,
    warehouse: line.warehouse,
    business_type: line.business_type,
    item: line.item,
    item_code: line.item_code,
    item_name: line.item_name,
    spec: line.spec,
    unit: line.unit,
    unit_price: line.unit_price,
    quantity: line.quantity,
    discount_rate: line.discount_rate,
    amount: lineAmount(line),
    remark: line.remark
  }));

  return {
    document_type: form.document_type,
    document_date: form.document_date,
    customer: partnerKind.value === "customer" ? form.partner_id : null,
    supplier: partnerKind.value === "supplier" ? form.partner_id : null,
    partner_code: form.partner_code,
    partner_name: form.partner_name,
    contact_name: form.contact_name,
    phone: form.phone,
    address: form.address,
    shipping_method: form.shipping_method,
    delivery_person: form.delivery_person,
    handler: form.handler,
    total_amount: totalAmount.value,
    status: "confirmed",
    remark: form.remark,
    lines
  };
}

async function saveDocument() {
  if (!form.partner_id) {
    ElMessage.error(`请选择${partnerLabel.value}`);
    return;
  }
  const invalidLine = form.lines.some((line) => !line.item);
  if (invalidLine) {
    ElMessage.error("明细行必须选择货品");
    return;
  }
  const invalidNumberLine = form.lines.find(
    (line) =>
      Number(line.unit_price || 0) <= 0 ||
      Number(line.quantity || 0) <= 0 ||
      Number(line.discount_rate || 0) <= 0 ||
      Number(line.discount_rate || 0) > 1
  );
  if (invalidNumberLine) {
    ElMessage.error(`第 ${invalidNumberLine.line_no} 行单价、数量必须大于 0，折扣必须大于 0 且不超过 1`);
    return;
  }
  if (props.documentType === "finished_sale_out") {
    const missingWarehouse = form.lines.some((line) => !line.warehouse);
    if (missingWarehouse) {
      ElMessage.error("成品销售明细必须选择仓库");
      return;
    }
  }

  if (editingDocumentId.value) {
    try {
      await apiClient.put(`/business-documents/${editingDocumentId.value}/`, documentPayload());
      ElMessage.success("已保存修改");
      resetForm();
    } catch (error: any) {
      ElMessage.error(error.response?.data?.detail || "保存修改失败");
      return;
    }
  } else {
    try {
      await apiClient.post("/business-documents/", documentPayload());
      ElMessage.success("已保存");
    } catch (error: any) {
      ElMessage.error(error.response?.data?.detail || "保存失败");
      return;
    }
  }
  await loadDocuments();
}

async function deleteDocument(row: BusinessDocument) {
  try {
    await ElMessageBox.confirm(
      `确认删除单据 ${row.document_no}？删除后该单据明细也会一起删除。`,
      "删除确认",
      {
        confirmButtonText: "删除",
        cancelButtonText: "取消",
        type: "warning"
      }
    );
  } catch {
    return;
  }
  await apiClient.delete(`/business-documents/${row.id}/`);
  if (editingDocumentId.value === row.id) {
    resetForm();
  }
  ElMessage.success("已删除");
  await loadDocuments();
}

watch(
  () => props.documentType,
  async () => {
    resetForm();
    resetHistoryFilters();
    await loadOptions();
    await loadDocuments();
  }
);

onMounted(async () => {
  await loadOptions();
  await loadDocuments();
});
</script>

<style scoped>
.readonly-number {
  display: block;
  min-height: 32px;
  line-height: 32px;
  text-align: center;
}

.document-lines-table :deep(.cell) {
  text-align: center;
}

.document-lines-table :deep(.el-input__inner) {
  text-align: center;
}
</style>
