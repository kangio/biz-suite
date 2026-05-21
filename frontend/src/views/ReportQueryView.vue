<template>
  <section class="page-header no-print">
    <div>
      <h1>{{ baseTitle }}</h1>
    </div>
    <div class="topbar-actions no-print">
      <el-button @click="printPage">打印</el-button>
      <el-button @click="exportExcel">导出</el-button>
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

function exportExcel() {
  if (!isReconciliation.value) {
    ElMessage.warning("当前页面暂无可导出的对账数据");
    return;
  }
  if (!rows.value.length) {
    ElMessage.warning("请先查询对账数据");
    return;
  }

  const filename = `${safeFilename(reportTitleName.value)}${reportTitleRange.value}.xlsx`;
  const workbook = buildXlsxWorkbook();
  const blob = new Blob([workbook], {
    type: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
  });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
}

function buildXlsxWorkbook() {
  const sheetRows: Array<Array<string>> = [
    [reportTitleName.value],
    [reportTitleRange.value || ""],
    summaryCells(),
    [
      "日期",
      "业务类型",
      "单号",
      "品名",
      "规格",
      "单位",
      "借方",
      "",
      "",
      "开票金额",
      "贷方",
      "方向",
      "余额",
      "备注"
    ],
    ["", "", "", "", "", "", "数量", "单价", "金额", "", "", "", "", ""],
    ...rows.value.map((row) => [
      row.date,
      row.business_type,
      row.document_no,
      row.item_name,
      row.spec,
      row.unit,
      row.debit_quantity,
      row.debit_unit_price,
      row.debit_amount,
      row.invoice_amount,
      row.credit_amount,
      row.direction,
      row.balance,
      row.remark
    ])
  ];

  const worksheet = buildWorksheetXml(sheetRows);
  return createZip({
    "[Content_Types].xml": contentTypesXml,
    "_rels/.rels": rootRelsXml,
    "xl/workbook.xml": workbookXml,
    "xl/_rels/workbook.xml.rels": workbookRelsXml,
    "xl/styles.xml": stylesXml,
    "xl/worksheets/sheet1.xml": worksheet
  });
}

function summaryCells() {
  const summaryItems = [
    ["期初结余", summary.opening_balance],
    [periodSalesLabel.value, summary.period_sales],
    ...(props.partnerType === "customer"
      ? ([["本期开票", summary.period_invoice]] as [string, string][])
      : []),
    [periodReceiptLabel.value, summary.period_receipt],
    ["期末结余", summary.ending_balance]
  ];

  return [summaryItems.map(([label, value]) => `${label}：${value}`).join("　")];
}

const XLSX_COLUMN_COUNT = 14;

function buildWorksheetXml(sheetRows: Array<Array<string>>) {
  const normalizedRows = sheetRows.map((row) =>
    Array.from({ length: XLSX_COLUMN_COUNT }, (_, index) => row[index] ?? "")
  );
  const lastRowNumber = normalizedRows.length;
  const rowXml = normalizedRows
    .map((row, rowIndex) => {
      const rowNumber = rowIndex + 1;
      const cells = row
        .map((value, columnIndex) => {
          const cellRef = `${columnName(columnIndex + 1)}${rowNumber}`;
          const style = xlsxCellStyle(rowNumber);
          return `<c r="${cellRef}" t="inlineStr" s="${style}"><is><t>${escapeXml(value)}</t></is></c>`;
        })
        .join("");
      return `<row r="${rowNumber}" spans="1:${XLSX_COLUMN_COUNT}">${cells}</row>`;
    })
    .join("");

  return `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <sheetPr><pageSetUpPr fitToPage="1"/></sheetPr>
  <dimension ref="A1:N${lastRowNumber}"/>
  <cols>
    <col min="1" max="1" width="10" customWidth="1"/>
    <col min="2" max="2" width="7" customWidth="1"/>
    <col min="3" max="3" width="13" customWidth="1"/>
    <col min="4" max="4" width="15" customWidth="1"/>
    <col min="5" max="5" width="10" customWidth="1"/>
    <col min="6" max="6" width="5" customWidth="1"/>
    <col min="7" max="7" width="7" customWidth="1"/>
    <col min="8" max="8" width="8" customWidth="1"/>
    <col min="9" max="11" width="9" customWidth="1"/>
    <col min="12" max="12" width="5" customWidth="1"/>
    <col min="13" max="13" width="9" customWidth="1"/>
    <col min="14" max="14" width="13" customWidth="1"/>
  </cols>
  <sheetData>${rowXml}</sheetData>
  <mergeCells count="15">
    <mergeCell ref="A1:N1"/>
    <mergeCell ref="A2:N2"/>
    <mergeCell ref="A3:N3"/>
    <mergeCell ref="A4:A5"/>
    <mergeCell ref="B4:B5"/>
    <mergeCell ref="C4:C5"/>
    <mergeCell ref="D4:D5"/>
    <mergeCell ref="E4:E5"/>
    <mergeCell ref="F4:F5"/>
    <mergeCell ref="G4:I4"/>
    <mergeCell ref="J4:J5"/>
    <mergeCell ref="K4:K5"/>
    <mergeCell ref="L4:L5"/>
    <mergeCell ref="M4:M5"/>
    <mergeCell ref="N4:N5"/>
  </mergeCells>
  <printOptions horizontalCentered="1"/>
  <pageMargins left="0.24" right="0.24" top="0.24" bottom="0.24" header="0.12" footer="0.12"/>
  <pageSetup paperSize="9" orientation="landscape" fitToWidth="1" fitToHeight="0"/>
</worksheet>`;
}

function xlsxCellStyle(rowNumber: number) {
  if (rowNumber === 1) {
    return 3;
  }
  if (rowNumber === 2) {
    return 4;
  }
  if (rowNumber === 3) {
    return 5;
  }
  if (rowNumber <= 5) {
    return 1;
  }
  return 2;
}

function columnName(index: number) {
  let name = "";
  while (index > 0) {
    const remainder = (index - 1) % 26;
    name = String.fromCharCode(65 + remainder) + name;
    index = Math.floor((index - 1) / 26);
  }
  return name;
}

function escapeXml(value: string) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function safeFilename(value: string) {
  return value.replace(/[\\/:*?"<>|]/g, "_").trim() || "对账单";
}

function createZip(files: Record<string, string>) {
  const encoder = new TextEncoder();
  const localParts: Uint8Array[] = [];
  const centralParts: Uint8Array[] = [];
  let offset = 0;

  Object.entries(files).forEach(([name, content]) => {
    const nameBytes = encoder.encode(name);
    const contentBytes = encoder.encode(content);
    const crc = crc32(contentBytes);
    const localHeader = zipLocalHeader(nameBytes, contentBytes.length, crc);
    localParts.push(localHeader, nameBytes, contentBytes);

    const centralHeader = zipCentralHeader(
      nameBytes,
      contentBytes.length,
      crc,
      offset
    );
    centralParts.push(centralHeader, nameBytes);
    offset += localHeader.length + nameBytes.length + contentBytes.length;
  });

  const centralSize = centralParts.reduce((sum, part) => sum + part.length, 0);
  const end = zipEndRecord(Object.keys(files).length, centralSize, offset);
  return concatUint8Arrays([...localParts, ...centralParts, end]);
}

function zipLocalHeader(nameBytes: Uint8Array, size: number, crc: number) {
  const header = new Uint8Array(30);
  const view = new DataView(header.buffer);
  view.setUint32(0, 0x04034b50, true);
  view.setUint16(4, 20, true);
  view.setUint16(8, 0, true);
  view.setUint32(14, crc, true);
  view.setUint32(18, size, true);
  view.setUint32(22, size, true);
  view.setUint16(26, nameBytes.length, true);
  return header;
}

function zipCentralHeader(
  nameBytes: Uint8Array,
  size: number,
  crc: number,
  offset: number
) {
  const header = new Uint8Array(46);
  const view = new DataView(header.buffer);
  view.setUint32(0, 0x02014b50, true);
  view.setUint16(4, 20, true);
  view.setUint16(6, 20, true);
  view.setUint16(10, 0, true);
  view.setUint32(16, crc, true);
  view.setUint32(20, size, true);
  view.setUint32(24, size, true);
  view.setUint16(28, nameBytes.length, true);
  view.setUint32(42, offset, true);
  return header;
}

function zipEndRecord(fileCount: number, centralSize: number, centralOffset: number) {
  const end = new Uint8Array(22);
  const view = new DataView(end.buffer);
  view.setUint32(0, 0x06054b50, true);
  view.setUint16(8, fileCount, true);
  view.setUint16(10, fileCount, true);
  view.setUint32(12, centralSize, true);
  view.setUint32(16, centralOffset, true);
  return end;
}

function concatUint8Arrays(parts: Uint8Array[]) {
  const totalLength = parts.reduce((sum, part) => sum + part.length, 0);
  const output = new Uint8Array(totalLength);
  let offset = 0;
  parts.forEach((part) => {
    output.set(part, offset);
    offset += part.length;
  });
  return output;
}

function crc32(bytes: Uint8Array) {
  let crc = 0xffffffff;
  bytes.forEach((byte) => {
    crc ^= byte;
    for (let index = 0; index < 8; index += 1) {
      crc = (crc >>> 1) ^ (0xedb88320 & -(crc & 1));
    }
  });
  return (crc ^ 0xffffffff) >>> 0;
}

const contentTypesXml = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
  <Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
  <Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>
</Types>`;

const rootRelsXml = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>`;

const workbookXml = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <sheets>
    <sheet name="对账单" sheetId="1" r:id="rId1"/>
  </sheets>
</workbook>`;

const workbookRelsXml = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>`;

const stylesXml = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <fonts count="4">
    <font/>
    <font><b/></font>
    <font><sz val="16"/><b/></font>
    <font><sz val="9"/></font>
  </fonts>
  <fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FFF8D0FD"/><bgColor indexed="64"/></patternFill></fill></fills>
  <borders count="2">
    <border/>
    <border>
      <left style="thin"><color rgb="FF000000"/></left>
      <right style="thin"><color rgb="FF000000"/></right>
      <top style="thin"><color rgb="FF000000"/></top>
      <bottom style="thin"><color rgb="FF000000"/></bottom>
    </border>
  </borders>
  <cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
  <cellXfs count="6">
    <xf numFmtId="49" fontId="0" fillId="0" borderId="0" xfId="0"/>
    <xf numFmtId="49" fontId="1" fillId="1" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
    <xf numFmtId="49" fontId="3" fillId="0" borderId="1" xfId="0" applyFont="1" applyBorder="1" applyAlignment="1"><alignment vertical="center" wrapText="1"/></xf>
    <xf numFmtId="49" fontId="2" fillId="0" borderId="0" xfId="0" applyFont="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
    <xf numFmtId="49" fontId="0" fillId="0" borderId="0" xfId="0" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
    <xf numFmtId="49" fontId="0" fillId="0" borderId="0" xfId="0" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
  </cellXfs>
</styleSheet>`;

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
