<template>
  <el-container class="app-shell">
    <el-aside class="sidebar" width="232px">
      <div class="brand">
        <strong>进销存管理</strong>
        <span>销售与应收对账</span>
      </div>
      <el-menu :default-active="activeMenu" router>
        <el-menu-item index="/">工作台</el-menu-item>
        <el-menu-item index="/customers">客户管理</el-menu-item>
        <el-menu-item index="/suppliers">供应商管理</el-menu-item>
        <el-menu-item index="/items">商品/服务</el-menu-item>
        <el-menu-item index="/documents">销售订单</el-menu-item>
        <el-menu-item index="/payments">收付款</el-menu-item>
        <el-menu-item index="/reconciliation">对账单</el-menu-item>
        <el-menu-item index="/imports">导入导出</el-menu-item>
      </el-menu>
    </el-aside>

    <el-container>
      <el-header class="topbar">
        <el-input class="global-search" placeholder="搜索客户、单号、商品编码" />
        <div class="topbar-actions">
          <el-button>导入</el-button>
          <el-button>备份</el-button>
          <el-button type="primary" @click="router.push('/documents/new')">
            新建单据
          </el-button>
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
import { useRoute, useRouter } from "vue-router";

const route = useRoute();
const router = useRouter();

const activeMenu = computed(() => {
  if (route.path.startsWith("/documents")) {
    return "/documents";
  }
  return route.path;
});
</script>
