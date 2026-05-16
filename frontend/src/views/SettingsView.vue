<template>
  <section>
    <div class="page-header">
      <div>
        <h1>设置</h1>
        <p>管理当前账号和安全信息。</p>
      </div>
    </div>

    <div class="settings-grid">
      <el-card shadow="never">
        <template #header>
          <span>账号信息</span>
        </template>
        <el-descriptions :column="1" border>
          <el-descriptions-item label="用户名">
            {{ currentUser.username || "-" }}
          </el-descriptions-item>
          <el-descriptions-item label="角色">
            {{ currentUser.is_staff ? "管理员" : "普通用户" }}
          </el-descriptions-item>
        </el-descriptions>
      </el-card>

      <el-card shadow="never">
        <template #header>
          <span>修改密码</span>
        </template>
        <el-form label-width="96px" :model="passwordForm">
          <el-form-item label="原密码">
            <el-input
              v-model="passwordForm.old_password"
              type="password"
              show-password
              autocomplete="current-password"
            />
          </el-form-item>
          <el-form-item label="新密码">
            <el-input
              v-model="passwordForm.new_password"
              type="password"
              show-password
              autocomplete="new-password"
            />
          </el-form-item>
          <el-form-item label="确认新密码">
            <el-input
              v-model="passwordForm.confirm_password"
              type="password"
              show-password
              autocomplete="new-password"
              @keyup.enter="changePassword"
            />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" :loading="saving" @click="changePassword">
              保存新密码
            </el-button>
          </el-form-item>
        </el-form>
      </el-card>
    </div>
  </section>
</template>

<script setup lang="ts">
import { ElMessage } from "element-plus";
import { onMounted, reactive, ref } from "vue";
import { useRouter } from "vue-router";

import { apiClient } from "../api/client";
import type { CurrentUser } from "../types";

const router = useRouter();
const saving = ref(false);

const currentUser = reactive<CurrentUser>({
  id: 0,
  username: "",
  is_staff: false
});

const passwordForm = reactive({
  old_password: "",
  new_password: "",
  confirm_password: ""
});

async function loadCurrentUser() {
  const response = await apiClient.get<CurrentUser>("/auth/me/");
  Object.assign(currentUser, response.data);
}

async function changePassword() {
  if (!passwordForm.old_password || !passwordForm.new_password) {
    ElMessage.error("请输入原密码和新密码");
    return;
  }
  if (passwordForm.new_password !== passwordForm.confirm_password) {
    ElMessage.error("两次输入的新密码不一致");
    return;
  }

  saving.value = true;
  try {
    await apiClient.post("/auth/change-password/", passwordForm);
    await apiClient.post("/auth/logout/");
    ElMessage.success("密码已修改，请重新登录");
    await router.replace("/login");
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || "修改密码失败");
  } finally {
    saving.value = false;
  }
}

onMounted(loadCurrentUser);
</script>

<style scoped>
.settings-grid {
  display: grid;
  grid-template-columns: minmax(260px, 0.75fr) minmax(360px, 1.25fr);
  gap: 16px;
}

@media (max-width: 860px) {
  .settings-grid {
    grid-template-columns: 1fr;
  }
}
</style>
