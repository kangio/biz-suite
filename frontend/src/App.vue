<template>
  <el-container class="app-shell">
    <el-aside class="sidebar" width="232px">
      <div class="brand">
        <strong>进销存管理</strong>
        <span>销售与应收对账</span>
      </div>
      <el-menu
        :default-active="activeMenu"
        :default-openeds="defaultOpeneds"
        router
      >
        <el-menu-item index="/">工作台</el-menu-item>

        <el-sub-menu index="/master-data">
          <template #title>基础信息</template>
          <el-menu-item index="/master-data/customers">客户管理</el-menu-item>
          <el-menu-item index="/master-data/suppliers">供应商管理</el-menu-item>
          <el-menu-item index="/master-data/raw-materials">原料管理</el-menu-item>
          <el-menu-item index="/master-data/finished-goods">成品管理</el-menu-item>
        </el-sub-menu>

        <el-sub-menu index="/purchase">
          <template #title>采购管理</template>
          <el-menu-item index="/purchase/raw-in">原料进货</el-menu-item>
          <el-menu-item index="/purchase/finished-in">成品入库</el-menu-item>
        </el-sub-menu>

        <el-sub-menu index="/sales">
          <template #title>销售管理</template>
          <el-menu-item index="/sales/raw-consumption">原料消耗</el-menu-item>
          <el-menu-item index="/sales/finished-sale">成品销售</el-menu-item>
        </el-sub-menu>

        <el-sub-menu index="/payments">
          <template #title>收付管理</template>
          <el-menu-item index="/payments/receipts">收款录入</el-menu-item>
          <el-menu-item index="/payments/payables">付款录入</el-menu-item>
        </el-sub-menu>

        <el-sub-menu index="/reports">
          <template #title>报表管理</template>
          <el-menu-item index="/reports/raw-materials">原料报表</el-menu-item>
          <el-menu-item index="/reports/finished-goods">成品报表</el-menu-item>
          <el-menu-item index="/reports/item-ledger">单品台账</el-menu-item>
          <el-menu-item index="/reports/supplier-reconciliation">供应商对账</el-menu-item>
          <el-menu-item index="/reports/customer-reconciliation">客户对账</el-menu-item>
        </el-sub-menu>
      </el-menu>
    </el-aside>

    <el-container>
      <el-header class="topbar">
        <el-input class="global-search" placeholder="搜索客户、单号、商品编码" />
        <div class="topbar-actions">
          <el-button>导入</el-button>
          <el-button>备份</el-button>
        </div>
      </el-header>
      <el-main>
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup lang="ts">
import { computed } from "vue";
import { useRoute } from "vue-router";

const route = useRoute();
const defaultOpeneds = [
  "/master-data",
  "/purchase",
  "/sales",
  "/payments",
  "/reports"
];

const activeMenu = computed(() => {
  if (route.path.startsWith("/documents")) {
    return "/documents";
  }
  return route.path;
});
</script>
