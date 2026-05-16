<template>
  <section class="page-header">
    <div>
      <h1>用户管理</h1>
      <p>管理系统登录账号、启用状态和管理员权限。</p>
    </div>
    <div class="topbar-actions">
      <el-button @click="loadUsers">刷新</el-button>
      <el-button type="primary" @click="openCreateDialog">新增用户</el-button>
    </div>
  </section>

  <section class="work-panel">
    <el-table :data="users" border empty-text="暂无用户">
      <el-table-column prop="username" label="用户名" min-width="180" />
      <el-table-column label="管理员" width="120">
        <template #default="{ row }">
          <el-tag :type="row.is_staff ? 'success' : 'info'" effect="plain">
            {{ row.is_staff ? "是" : "否" }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="状态" width="120">
        <template #default="{ row }">
          <el-tag :type="row.is_active ? 'success' : 'danger'" effect="plain">
            {{ row.is_active ? "启用" : "停用" }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="last_login" label="最近登录" min-width="180" />
      <el-table-column label="操作" width="190" fixed="right">
        <template #default="{ row }">
          <el-button link type="primary" @click="openEditDialog(row)">编辑</el-button>
          <el-button
            link
            :type="row.is_active ? 'warning' : 'success'"
            @click="toggleActive(row)"
          >
            {{ row.is_active ? "停用" : "启用" }}
          </el-button>
        </template>
      </el-table-column>
    </el-table>
  </section>

  <el-dialog
    v-model="dialogVisible"
    :title="editingId ? '编辑用户' : '新增用户'"
    width="520px"
    destroy-on-close
  >
    <el-form :model="form" label-width="96px">
      <el-form-item label="用户名">
        <el-input v-model="form.username" />
      </el-form-item>
      <el-form-item label="密码">
        <el-input
          v-model="form.password"
          type="password"
          show-password
          :placeholder="editingId ? '不填写则不修改' : '请输入密码'"
        />
      </el-form-item>
      <el-form-item label="管理员">
        <el-switch v-model="form.is_staff" />
      </el-form-item>
      <el-form-item label="启用">
        <el-switch v-model="form.is_active" />
      </el-form-item>
    </el-form>

    <template #footer>
      <div class="topbar-actions">
        <el-button @click="closeDialog">取消</el-button>
        <el-button type="primary" @click="saveUser">
          {{ editingId ? "更新" : "保存" }}
        </el-button>
      </div>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ElMessage } from "element-plus";
import { onMounted, reactive, ref } from "vue";

import { apiClient } from "../api/client";
import type { UserAccount } from "../types";

const users = ref<UserAccount[]>([]);
const dialogVisible = ref(false);
const editingId = ref<number | null>(null);

const form = reactive({
  username: "",
  password: "",
  is_staff: false,
  is_active: true
});

function resetForm() {
  form.username = "";
  form.password = "";
  form.is_staff = false;
  form.is_active = true;
}

function openCreateDialog() {
  editingId.value = null;
  resetForm();
  dialogVisible.value = true;
}

function openEditDialog(user: UserAccount) {
  editingId.value = user.id;
  form.username = user.username;
  form.password = "";
  form.is_staff = user.is_staff;
  form.is_active = user.is_active;
  dialogVisible.value = true;
}

function closeDialog() {
  dialogVisible.value = false;
  editingId.value = null;
  resetForm();
}

async function loadUsers() {
  const response = await apiClient.get<UserAccount[] | { results: UserAccount[] }>(
    "/auth/users/"
  );
  users.value = Array.isArray(response.data) ? response.data : response.data.results;
}

async function saveUser() {
  if (!form.username) {
    ElMessage.error("用户名必填");
    return;
  }
  if (!editingId.value && !form.password) {
    ElMessage.error("新用户必须设置密码");
    return;
  }

  const payload = {
    username: form.username,
    password: form.password,
    is_staff: form.is_staff,
    is_active: form.is_active
  };

  if (editingId.value) {
    await apiClient.patch(`/auth/users/${editingId.value}/`, payload);
    ElMessage.success("已更新");
  } else {
    await apiClient.post("/auth/users/", payload);
    ElMessage.success("已保存");
  }
  closeDialog();
  await loadUsers();
}

async function toggleActive(user: UserAccount) {
  await apiClient.patch(`/auth/users/${user.id}/`, {
    is_active: !user.is_active
  });
  await loadUsers();
}

onMounted(loadUsers);
</script>

