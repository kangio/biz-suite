<template>
  <section class="page-header document-print-toolbar no-print">
    <div>
      <h1>成品出库单打印</h1>
    </div>
    <div class="topbar-actions">
      <el-button @click="router.push('/sales/finished-sale')">返回成品销售</el-button>
      <el-button type="primary" @click="printPage">打印</el-button>
    </div>
  </section>

  <section class="work-panel document-print-workspace">
    <div v-if="loading" class="document-print-state">正在加载单据...</div>
    <div v-else-if="error" class="document-print-state document-print-state-error">
      {{ error }}
    </div>

    <article v-else-if="businessDocument" class="document-print-page">
      <header class="document-print-header">
        <h2>成品出库单</h2>
        <div class="document-print-no">
          <span>单号№:</span>
          <strong>{{ businessDocument.document_no }}</strong>
        </div>
      </header>

      <section class="document-print-meta">
        <div class="meta-row">
          <div class="meta-item">
            <span class="meta-label">出库日期：</span>
            <span class="meta-value">{{ businessDocument.document_date }}</span>
          </div>
          <div class="meta-item">
            <span class="meta-label">发货仓库：</span>
            <span class="meta-value">{{ firstWarehouse }}</span>
          </div>
          <div class="meta-item">
            <span class="meta-label">类型：</span>
            <span class="meta-value">销售出库</span>
          </div>
          <div class="meta-item">
            <span class="meta-label">送货：</span>
            <span class="meta-value">{{ businessDocument.shipping_method || " " }}</span>
          </div>
        </div>
        <div class="meta-row">
          <div class="meta-item">
            <span class="meta-label">客户名称：</span>
            <span class="meta-value">{{ businessDocument.partner_name }}</span>
          </div>
          <div class="meta-item">
            <span class="meta-label">联系人：</span>
            <span class="meta-value">{{ businessDocument.contact_name || " " }}</span>
          </div>
          <div class="meta-item">
            <span class="meta-label">联系电话：</span>
            <span class="meta-value">{{ businessDocument.phone || " " }}</span>
          </div>
          <div class="meta-item">
            <span class="meta-label"> </span>
            <span class="meta-value"> </span>
          </div>
        </div>
        <div class="meta-row meta-row-address">
          <div class="meta-item meta-item-wide">
            <span class="meta-label">送货地址：</span>
            <span class="meta-value">{{ businessDocument.address || " " }}</span>
          </div>
        </div>
      </section>

      <table class="document-print-table">
        <colgroup>
          <col class="col-no" />
          <col class="col-code" />
          <col class="col-name" />
          <col class="col-spec" />
          <col class="col-unit" />
          <col class="col-price" />
          <col class="col-qty" />
          <col class="col-discount" />
          <col class="col-amount" />
          <col class="col-remark" />
        </colgroup>
        <thead>
          <tr>
            <th>序号</th>
            <th>货品编码</th>
            <th>货品名称</th>
            <th>规格/型号</th>
            <th>计量单位</th>
            <th>销售单价</th>
            <th>发货数量</th>
            <th>折扣</th>
            <th>金额</th>
            <th>备注</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(line, index) in printableLines" :key="index">
            <td class="text-center">{{ index + 1 }}</td>
            <td>{{ line?.item_code || "" }}</td>
            <td>{{ line?.item_name || "" }}</td>
            <td>{{ line?.spec || "" }}</td>
            <td class="text-center">{{ line?.unit || "" }}</td>
            <td class="text-right">{{ formatMoney(line?.unit_price) }}</td>
            <td class="text-right">{{ formatNumber(line?.quantity) }}</td>
            <td class="text-center">{{ formatDiscount(line?.discount_rate) }}</td>
            <td class="text-right">{{ formatMoney(lineAmount(line)) }}</td>
            <td>{{ line?.remark || "" }}</td>
          </tr>
        </tbody>
      </table>

      <section class="document-print-summary">
        <div class="summary-left">合计</div>
        <div class="summary-middle">人民币(大写) {{ amountUppercase(totalAmount) }}</div>
        <div class="summary-right">{{ formatMoney(totalAmount) }}</div>
      </section>

      <section class="document-print-footer">
        <div class="footer-row">
          <div class="footer-cell footer-cell-title">销售单位</div>
          <div class="footer-cell footer-cell-fill"></div>
        </div>
        <div class="footer-row">
          <div class="footer-cell footer-cell-note">
            感谢惠顾！请自签收之日起 _____ 天内结算。
          </div>
          <div class="footer-cell footer-cell-empty"></div>
        </div>
        <div class="footer-row footer-row-sign">
          <div class="footer-cell footer-cell-sign">收货人：</div>
          <div class="footer-cell footer-cell-sign">制单人：</div>
          <div class="footer-cell footer-cell-sign">审核：</div>
          <div class="footer-cell footer-cell-sign">发货人：</div>
        </div>
      </section>
    </article>
  </section>
</template>

<script setup lang="ts">
import { ElMessage } from "element-plus";
import { computed, onBeforeUnmount, onMounted, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";

import { apiClient } from "../api/client";
import type { BusinessDocument, BusinessDocumentLine } from "../types";

const route = useRoute();
const router = useRouter();

const loading = ref(true);
const error = ref("");
const businessDocument = ref<BusinessDocument | null>(null);
const previousTitle = document.title;

const printableLines = computed(() => {
  const lines = businessDocument.value?.lines ?? [];
  return Array.from({ length: 7 }, (_, index) => lines[index] ?? null);
});

const totalAmount = computed(() => {
  const lines = businessDocument.value?.lines ?? [];
  return lines.reduce((sum, line) => sum + lineAmount(line), 0);
});

const firstWarehouse = computed(() => {
  const lines = businessDocument.value?.lines ?? [];
  return lines.find((line) => line.warehouse)?.warehouse || " ";
});

async function loadDocument() {
  loading.value = true;
  error.value = "";
  try {
    const response = await apiClient.get<BusinessDocument>(
      `/business-documents/${route.params.id}/`
    );
    businessDocument.value = response.data;
  } catch {
    businessDocument.value = null;
    error.value = "未能读取成品出库单数据";
    ElMessage.error(error.value);
  } finally {
    loading.value = false;
  }
}

function lineAmount(line?: BusinessDocumentLine | null) {
  if (!line) {
    return 0;
  }
  return (
    Number(line.unit_price || 0) *
    Number(line.quantity || 0) *
    Number(line.discount_rate || 1)
  );
}

function formatNumber(value?: number | string | null) {
  if (value === null || value === undefined || value === "") {
    return "";
  }
  const numeric = Number(value);
  return Number.isFinite(numeric) ? `${numeric}` : "";
}

function formatMoney(value?: number | string | null) {
  if (value === null || value === undefined || value === "") {
    return "";
  }
  const numeric = Number(value);
  return Number.isFinite(numeric) ? numeric.toFixed(2) : "";
}

function formatDiscount(value?: number | string | null) {
  if (value === null || value === undefined || value === "") {
    return "";
  }
  const numeric = Number(value);
  return Number.isFinite(numeric) ? numeric.toFixed(2) : "";
}

function amountUppercase(value: number) {
  const amount = Math.max(0, Math.round(Number(value || 0) * 100));
  if (amount === 0) {
    return "零元整";
  }

  const digit = ["零", "壹", "贰", "叁", "肆", "伍", "陆", "柒", "捌", "玖"];
  const unit = ["", "拾", "佰", "仟"];
  const sectionUnit = ["", "万", "亿", "兆"];

  const sectionToText = (section: number) => {
    let result = "";
    let unitIndex = 0;
    let zeroPending = false;
    while (section > 0) {
      const current = section % 10;
      if (current === 0) {
        if (result) {
          zeroPending = true;
        }
      } else {
        const prefix = zeroPending ? "零" : "";
        result = `${prefix}${digit[current]}${unit[unitIndex]}${result}`;
        zeroPending = false;
      }
      unitIndex += 1;
      section = Math.floor(section / 10);
    }
    return result;
  };

  let integer = Math.floor(amount / 100);
  const jiao = Math.floor((amount % 100) / 10);
  const fen = amount % 10;
  let result = "";
  let sectionIndex = 0;
  let zeroBridge = false;

  while (integer > 0) {
    const section = integer % 10000;
    if (section === 0) {
      zeroBridge = result.length > 0;
    } else {
      const sectionText = sectionToText(section);
      result = `${sectionText}${sectionUnit[sectionIndex]}${result}`;
      if (zeroBridge) {
        result = `零${result}`;
        zeroBridge = false;
      }
    }
    sectionIndex += 1;
    integer = Math.floor(integer / 10000);
  }

  result = result.replace(/零+/g, "零").replace(/零$/, "");
  result += "元";

  if (jiao === 0 && fen === 0) {
    return `${result}整`;
  }

  if (jiao > 0) {
    result += `${digit[jiao]}角`;
  } else if (fen > 0) {
    result += "零";
  }

  if (fen > 0) {
    result += `${digit[fen]}分`;
  }

  return result;
}

function printPage() {
  globalThis.print();
}

watch(
  () => route.params.id,
  async () => {
    await loadDocument();
  },
  { immediate: true }
);

onMounted(() => {
  document.title = "成品出库单打印";
});

onBeforeUnmount(() => {
  document.title = previousTitle;
});
</script>
