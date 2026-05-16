<template>
  <section class="page-header">
    <div>
      <h1>{{ title }}</h1>
    </div>
    <el-button type="primary" @click="saveDocument">保存</el-button>
  </section>

  <section class="work-panel">
    <el-form :model="form" label-width="96px" class="document-form">
      <div class="form-grid">
        <el-form-item label="单号">
          <el-input v-model="form.document_no" />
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
      </div>

      <div class="panel-title">
        <h2>明细行</h2>
        <el-button @click="addLine">新增行</el-button>
      </div>
      <el-table :data="form.lines" border>
        <el-table-column label="仓库" width="160">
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
        <el-table-column label="业务类型" width="130">
          <template #default="{ row }">
            <el-input v-model="row.business_type" />
          </template>
        </el-table-column>
        <el-table-column label="货品" min-width="220">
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
        <el-table-column prop="item_code" label="编码" width="120" />
        <el-table-column prop="item_name" label="名称" min-width="150" />
        <el-table-column prop="spec" label="规格型号" min-width="160" />
        <el-table-column prop="unit" label="单位" width="80" />
        <el-table-column label="单价" width="130">
          <template #default="{ row }">
            <el-input-number v-model="row.unit_price" :precision="2" :min="0" />
          </template>
        </el-table-column>
        <el-table-column label="数量" width="130">
          <template #default="{ row }">
            <el-input-number v-model="row.quantity" :precision="0" :min="0" />
          </template>
        </el-table-column>
        <el-table-column label="折扣" width="110">
          <template #default="{ row }">
            <el-input-number v-model="row.discount_rate" :precision="2" :min="0" />
          </template>
        </el-table-column>
        <el-table-column label="金额" width="130" align="right">
          <template #default="{ row }">
            {{ lineAmount(row).toFixed(2) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="90" fixed="right">
          <template #default="{ $index }">
            <el-button link type="danger" @click="removeLine($index)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="document-total">合计金额：{{ totalAmount.toFixed(2) }}</div>
    </el-form>
  </section>
</template>

<script setup lang="ts">
import { ElMessage } from "element-plus";
import { computed, onMounted, reactive, ref, watch } from "vue";

import { apiClient } from "../api/client";
import type {
  BusinessDocumentLine,
  ItemOption,
  PartnerOption,
  WarehouseOption
} from "../types";

const props = defineProps<{
  title: string;
  documentType: string;
}>();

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
    discount_rate: 1,
    amount: 0,
    remark: ""
  };
}

const form = reactive({
  document_no: `${props.title}-${Date.now()}`,
  document_type: props.documentType,
  document_date: today,
  partner_id: null as number | null,
  partner_code: "",
  partner_name: "",
  contact_name: "",
  phone: "",
  address: "",
  shipping_method: "",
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
  if (props.documentType === "finished_sale_out") {
    const missingWarehouse = form.lines.some((line) => !line.warehouse);
    if (missingWarehouse) {
      ElMessage.error("成品销售明细必须选择仓库");
      return;
    }
  }

  const lines = form.lines.map((line) => ({
    ...line,
    amount: lineAmount(line)
  }));
  await apiClient.post("/business-documents/", {
    document_no: form.document_no,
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
    total_amount: totalAmount.value,
    status: "confirmed",
    remark: form.remark,
    lines
  });
  ElMessage.success("已保存");
}

watch(
  () => props.documentType,
  async () => {
    form.document_type = props.documentType;
    form.document_no = `${props.title}-${Date.now()}`;
    form.partner_id = null;
    form.partner_code = "";
    form.partner_name = "";
    form.contact_name = "";
    form.phone = "";
    form.address = "";
    form.lines = [newLine(1)];
    await loadOptions();
  }
);

onMounted(loadOptions);
</script>
