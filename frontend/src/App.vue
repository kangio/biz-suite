<template>
  <el-container class="app-shell">
    <div
      v-if="isMobile && isSidebarOpen"
      class="sidebar-overlay"
      @click="isSidebarOpen = false"
    />
    <el-aside
      class="sidebar"
      width="232px"
      :class="{ 'sidebar-open': isSidebarOpen && isMobile }"
    >
      <div class="brand">
        <strong>{{ appConfig.app_name }}</strong>
        <span>{{ appConfig.app_title }}</span>
      </div>
      <el-menu
        :default-active="activeMenu"
        :default-openeds="defaultOpeneds"
        router
        @select="closeSidebarOnMobile"
      >
        <el-menu-item index="/">工作台</el-menu-item>

        <el-sub-menu index="/master-data">
          <template #title>基础信息</template>
          <el-menu-item index="/master-data/customers">客户管理</el-menu-item>
          <el-menu-item index="/master-data/suppliers">供应商管理</el-menu-item>
          <el-menu-item index="/master-data/raw-materials">原料管理</el-menu-item>
          <el-menu-item index="/master-data/finished-goods">成品管理</el-menu-item>
          <el-menu-item index="/master-data/warehouses">仓库管理</el-menu-item>
          <el-menu-item index="/master-data/employees">员工管理</el-menu-item>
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
        <div class="mobile-menu-button">
          <el-button circle @click="toggleSidebar">
            <el-icon><Menu /></el-icon>
          </el-button>
        </div>
        <el-input class="global-search" placeholder="搜索客户、单号、商品编码" />
        <div class="topbar-actions">
          <el-button>导入</el-button>
          <el-button>备份</el-button>
        </div>
      </el-header>
      <el-main>
        <router-view />
      </el-main>
      <el-footer class="app-footer" height="40px">
        <span>{{ appConfig.company_name }}</span>
        <span>{{ appConfig.app_name }} v{{ appConfig.version }}</span>
        <span>本机服务 · 127.0.0.1</span>
      </el-footer>
    </el-container>
  </el-container>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, reactive, ref } from "vue";
import { useRoute } from "vue-router";
import { Menu } from "@element-plus/icons-vue";

import { apiClient } from "./api/client";
import type { AppConfig } from "./types";

const isSidebarOpen = ref(false);
const isMobile = ref(false);

function syncViewportState() {
  isMobile.value = window.innerWidth <= 960;
  if (!isMobile.value) {
    isSidebarOpen.value = false;
  }
}

function toggleSidebar() {
  isSidebarOpen.value = !isSidebarOpen.value;
}

function closeSidebarOnMobile() {
  if (window.innerWidth <= 960) {
    isSidebarOpen.value = false;
  }
}

const route = useRoute();
const defaultOpeneds = [
  "/master-data",
  "/purchase",
  "/sales",
  "/payments",
  "/reports"
];

const activeMenu = computed(() => route.path);

const appConfig = reactive<AppConfig>({
  app_name: "BizSuite",
  app_title: "企业经营管理平台",
  company_name: "未配置公司名称",
  version: "0.1.0"
});

onMounted(async () => {
  syncViewportState();
  window.addEventListener("resize", syncViewportState);

  try {
    const response = await apiClient.get<AppConfig>("/system/app-config/");
    Object.assign(appConfig, response.data);
  } catch {
    // Keep local defaults so the shell remains usable if config loading fails.
  }
  document.title = `${appConfig.app_name} - ${appConfig.app_title}`;
});

onBeforeUnmount(() => {
  window.removeEventListener("resize", syncViewportState);
});
</script>
