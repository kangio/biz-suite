<template>
  <router-view v-if="isPublicRoute" />

  <el-container v-else class="app-shell">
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
        <el-menu-item index="/">
          <span class="primary-menu-title">工作台</span>
        </el-menu-item>

        <el-sub-menu index="/master-data">
          <template #title>
            <span class="primary-menu-title">基础信息</span>
          </template>
          <el-menu-item index="/master-data/customers">客户管理</el-menu-item>
          <el-menu-item index="/master-data/suppliers">供应商管理</el-menu-item>
          <el-menu-item index="/master-data/raw-materials">原料管理</el-menu-item>
          <el-menu-item index="/master-data/finished-goods">成品管理</el-menu-item>
          <el-menu-item index="/master-data/warehouses">仓库管理</el-menu-item>
          <el-menu-item index="/master-data/employees">员工管理</el-menu-item>
          <el-menu-item index="/master-data/users">用户管理</el-menu-item>
        </el-sub-menu>

        <el-sub-menu index="/purchase">
          <template #title>
            <span class="primary-menu-title">采购管理</span>
          </template>
          <el-menu-item index="/purchase/raw-in">原料进货</el-menu-item>
          <el-menu-item index="/purchase/payables">付款录入</el-menu-item>
        </el-sub-menu>

        <el-sub-menu index="/sales">
          <template #title>
            <span class="primary-menu-title">销售管理</span>
          </template>
          <el-menu-item index="/sales/raw-consumption">原料消耗</el-menu-item>
          <el-menu-item index="/sales/finished-sale">成品销售</el-menu-item>
          <el-menu-item index="/sales/invoices">开票管理</el-menu-item>
          <el-menu-item index="/sales/receipts">收款录入</el-menu-item>
        </el-sub-menu>

        <el-sub-menu index="/production">
          <template #title>
            <span class="primary-menu-title">生产管理</span>
          </template>
          <el-menu-item index="/production/piecework">计件工资</el-menu-item>
          <el-menu-item index="/production/finished-in">成品入库</el-menu-item>
        </el-sub-menu>

        <el-sub-menu index="/reports">
          <template #title>
            <span class="primary-menu-title">报表管理</span>
          </template>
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
        <div class="topbar-context">
          <strong>{{ appConfig.company_name }}</strong>
          <span>{{ currentSection }}</span>
          <span>{{ currentDateLabel }}</span>
          <span class="status-pill">本地数据库</span>
          <span class="status-pill">本机服务</span>
          <span class="status-pill" :class="backupStatusClass">{{ backupStatusLabel }}</span>
        </div>
        <div class="topbar-actions">
          <el-button :loading="importLoading" @click="openImportDialog">导入</el-button>
          <el-button :loading="backupLoading" @click="createBackup">备份</el-button>
          <el-dropdown trigger="click" @command="handleUserCommand">
            <button class="user-menu-button" type="button">
              <span class="user-avatar">{{ userInitial }}</span>
              <span class="user-name">{{ currentUser.username || "用户" }}</span>
              <el-icon><ArrowDown /></el-icon>
            </button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="settings">
                  <el-icon><Setting /></el-icon>
                  设置
                </el-dropdown-item>
                <el-dropdown-item command="logout" divided>
                  <el-icon><SwitchButton /></el-icon>
                  退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>
      <el-main ref="mainContentRef">
        <router-view />
      </el-main>
      <el-footer class="app-footer" height="40px">
        <span>{{ appConfig.company_name }}</span>
        <span>{{ appConfig.app_name }} v{{ appConfig.version }}</span>
        <span>本机服务 · 127.0.0.1</span>
      </el-footer>
    </el-container>
  </el-container>

  <el-dialog v-model="importDialogVisible" title="导入备份数据" width="520px">
    <el-alert
      class="import-alert"
      type="warning"
      :closable="false"
      show-icon
      title="导入前会自动生成当前数据库快照；已有数据按业务编号更新，不会覆盖自增 ID。"
    />
    <el-upload
      v-model:file-list="importFiles"
      drag
      :auto-upload="false"
      :limit="1"
      accept=".sqlite3,.db"
      :before-upload="beforeBackupImportUpload"
    >
      <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
      <div class="el-upload__text">
        将备份 SQLite 文件拖到这里，或 <em>点击选择</em>
      </div>
      <template #tip>
        <div class="el-upload__tip">支持 data/backups 中的 app_*.sqlite3 备份文件。</div>
      </template>
    </el-upload>
    <template #footer>
      <el-button :disabled="importLoading" @click="importDialogVisible = false">
        取消
      </el-button>
      <el-button type="primary" :loading="importLoading" @click="submitBackupImport">
        开始导入
      </el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import {
  ArrowDown,
  Menu,
  Setting,
  SwitchButton,
  UploadFilled
} from "@element-plus/icons-vue";
import axios from "axios";
import { ElMessage } from "element-plus";
import type { UploadUserFile } from "element-plus";
import { computed, onBeforeUnmount, onMounted, reactive, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";

import { apiClient } from "./api/client";
import type { AppConfig, CurrentUser, ImportBatch, SystemStatus } from "./types";

const isSidebarOpen = ref(false);
const isMobile = ref(false);
const logoutLoading = ref(false);
const backupLoading = ref(false);
const importLoading = ref(false);
const importDialogVisible = ref(false);
const importFiles = ref<UploadUserFile[]>([]);
const now = ref(new Date());
let clockTimer: number | undefined;
const route = useRoute();
const router = useRouter();
const mainContentRef = ref<HTMLElement | { $el?: HTMLElement } | null>(null);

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

function scrollPageToTop() {
  window.scrollTo({ top: 0, left: 0 });
  const mainContent = mainContentRef.value;
  const element =
    mainContent instanceof HTMLElement ? mainContent : mainContent?.$el ?? null;
  element?.scrollTo({ top: 0, left: 0 });
}

const isPublicRoute = computed(() => route.path === "/login" || route.path === "/setup");
const defaultOpeneds = ["/master-data", "/purchase", "/sales", "/production", "/reports"];
const activeMenu = computed(() => route.path);
const userInitial = computed(() => currentUser.username.slice(0, 1).toUpperCase() || "U");
const routeSections: Record<string, string> = {
  "/": "工作台",
  "/settings": "系统设置",
  "/documents/new": "业务单据",
  "/master-data/customers": "基础信息",
  "/master-data/suppliers": "基础信息",
  "/master-data/raw-materials": "基础信息",
  "/master-data/finished-goods": "基础信息",
  "/master-data/warehouses": "基础信息",
  "/master-data/employees": "基础信息",
  "/master-data/users": "基础信息",
  "/purchase/raw-in": "采购管理",
  "/purchase/payables": "采购管理",
  "/sales/raw-consumption": "销售管理",
  "/sales/finished-sale": "销售管理",
  "/sales/invoices": "销售管理",
  "/sales/receipts": "销售管理",
  "/production/piecework": "生产管理",
  "/production/finished-in": "生产管理",
  "/reports/raw-materials": "报表管理",
  "/reports/finished-goods": "报表管理",
  "/reports/item-ledger": "报表管理",
  "/reports/supplier-reconciliation": "报表管理",
  "/reports/customer-reconciliation": "报表管理"
};
const currentSection = computed(() => {
  if (route.path.startsWith("/documents/") && route.path.endsWith("/print")) {
    return "业务单据";
  }
  return routeSections[route.path] || "业务处理";
});
const currentDateLabel = computed(() =>
  new Intl.DateTimeFormat("zh-CN", {
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    weekday: "short",
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit"
  }).format(now.value)
);
const backupStatusLabel = computed(() => {
  const latestBackup = systemStatus.latest_backup;
  const latestSuccessBackup = systemStatus.latest_success_backup;

  if (!latestBackup) {
    return "最近备份：暂无";
  }
  if (latestBackup.status === "failed") {
    return "备份异常";
  }
  if (!latestSuccessBackup) {
    return "最近备份：暂无";
  }

  return `最近备份：${formatBackupTime(latestSuccessBackup.created_at)}`;
});
const backupStatusClass = computed(() => ({
  "status-pill-warning": systemStatus.latest_backup?.status === "failed"
}));

const currentUser = reactive<CurrentUser>({
  id: 0,
  username: "",
  is_staff: false
});

const appConfig = reactive<AppConfig>({
  app_name: "BizSuite",
  app_title: "企业经营管理平台",
  company_name: "未配置公司名称",
  version: "0.1.0"
});

const systemStatus = reactive<SystemStatus>({
  database: "sqlite",
  service: "local",
  latest_backup: null,
  latest_success_backup: null
});

function formatBackupTime(value: string) {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) {
    return "未知";
  }
  return new Intl.DateTimeFormat("zh-CN", {
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit"
  }).format(date);
}

async function loadCurrentUser() {
  if (isPublicRoute.value) {
    return;
  }
  try {
    const response = await apiClient.get<CurrentUser>("/auth/me/");
    Object.assign(currentUser, response.data);
  } catch {
    Object.assign(currentUser, { id: 0, username: "", is_staff: false });
  }
}

async function loadSystemStatus() {
  try {
    const response = await apiClient.get<SystemStatus>("/system/status/");
    Object.assign(systemStatus, response.data);
  } catch {
    Object.assign(systemStatus, {
      database: "sqlite",
      service: "local",
      latest_backup: null,
      latest_success_backup: null
    });
  }
}

async function createBackup() {
  if (backupLoading.value) {
    return;
  }
  backupLoading.value = true;
  try {
    await apiClient.post("/system/backups/");
    ElMessage.success("备份已完成");
    await loadSystemStatus();
  } catch (error) {
    await loadSystemStatus();
    const detail =
      axios.isAxiosError<{ detail?: string }>(error) && error.response?.data.detail
        ? error.response.data.detail
        : "备份失败，请查看系统状态或后台日志";
    ElMessage.error(detail);
  } finally {
    backupLoading.value = false;
  }
}

function openImportDialog() {
  importFiles.value = [];
  importDialogVisible.value = true;
}

function beforeBackupImportUpload(file: File) {
  const fileName = file.name.toLowerCase();
  if (!fileName.endsWith(".sqlite3") && !fileName.endsWith(".db")) {
    ElMessage.error("请选择 .sqlite3 或 .db 备份文件");
    return false;
  }
  return true;
}

async function submitBackupImport() {
  const file = importFiles.value[0]?.raw;
  if (!file) {
    ElMessage.warning("请先选择要导入的备份文件");
    return;
  }

  importLoading.value = true;
  try {
    const formData = new FormData();
    formData.append("backup_file", file);
    const response = await apiClient.post<{ batch: ImportBatch }>(
      "/imports/backup/",
      formData
    );
    const batch = response.data.batch;
    ElMessage.success(
      `导入完成：新增 ${batch.created_rows}，更新 ${batch.updated_rows}，跳过 ${batch.skipped_rows}`
    );
    importDialogVisible.value = false;
    importFiles.value = [];
    await loadSystemStatus();
  } catch (error) {
    const detail =
      axios.isAxiosError<{ detail?: string }>(error) && error.response?.data.detail
        ? error.response.data.detail
        : "导入失败，请确认备份文件来源和结构是否匹配";
    ElMessage.error(detail);
  } finally {
    importLoading.value = false;
  }
}

async function logout() {
  if (logoutLoading.value) {
    return;
  }

  logoutLoading.value = true;
  Object.assign(currentUser, { id: 0, username: "", is_staff: false });

  try {
    await apiClient.post("/auth/logout/");
  } catch {
    // Even if the server session is already invalid, the user intent is to leave the app shell.
  } finally {
    ElMessage.success("已退出登录");
    await router.replace("/login");
    logoutLoading.value = false;

    if (window.location.pathname !== "/login") {
      window.location.href = "/login";
    }
  }
}

async function handleUserCommand(command: string) {
  if (command === "settings") {
    await router.push("/settings");
    return;
  }
  if (command === "logout") {
    await logout();
  }
}

watch(() => route.path, loadCurrentUser);
watch(
  () => route.fullPath,
  () => {
    requestAnimationFrame(scrollPageToTop);
  }
);

onMounted(async () => {
  syncViewportState();
  window.addEventListener("resize", syncViewportState);
  clockTimer = window.setInterval(() => {
    now.value = new Date();
  }, 1000);

  try {
    const response = await apiClient.get<AppConfig>("/system/app-config/");
    Object.assign(appConfig, response.data);
  } catch {
    // Keep local defaults so the shell remains usable if config loading fails.
  }
  document.title = `${appConfig.app_name} - ${appConfig.app_title}`;
  await loadSystemStatus();
  await loadCurrentUser();
});

onBeforeUnmount(() => {
  window.removeEventListener("resize", syncViewportState);
  if (clockTimer) {
    window.clearInterval(clockTimer);
  }
});
</script>
