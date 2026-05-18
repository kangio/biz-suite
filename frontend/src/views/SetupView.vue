<template>
  <main class="setup-page">
    <section class="setup-panel">
      <div class="setup-brand">
        <img src="/favicon.svg" alt="" />
        <div>
          <p>BizSuite</p>
          <h1>首次启动配置</h1>
        </div>
      </div>

      <el-form :model="form" label-position="top" class="setup-form" @submit.prevent>
        <el-form-item label="公司名称">
          <el-input
            v-model="form.company_name"
            autocomplete="organization"
            placeholder="请输入公司名称"
            size="large"
          />
        </el-form-item>

        <el-form-item label="系统标题">
          <el-input
            v-model="form.app_title"
            placeholder="企业经营管理平台"
            size="large"
          />
        </el-form-item>

        <el-form-item label="管理员账号">
          <el-input model-value="admin" disabled size="large" />
        </el-form-item>

        <el-form-item label="admin 新密码">
          <el-input
            v-model="form.password"
            type="password"
            show-password
            autocomplete="new-password"
            placeholder="至少 6 位"
            size="large"
          />
        </el-form-item>

        <el-form-item label="确认新密码">
          <el-input
            v-model="form.confirm_password"
            type="password"
            show-password
            autocomplete="new-password"
            placeholder="再次输入新密码"
            size="large"
            @keyup.enter="submitSetup"
          />
        </el-form-item>

        <el-button
          class="setup-submit"
          type="primary"
          size="large"
          :loading="saving"
          @click="submitSetup"
        >
          完成配置
        </el-button>
      </el-form>
    </section>
  </main>
</template>

<script setup lang="ts">
import axios from "axios";
import { ElMessage } from "element-plus";
import { reactive, ref } from "vue";
import { useRouter } from "vue-router";

import { apiClient } from "../api/client";

const router = useRouter();
const saving = ref(false);

const form = reactive({
  company_name: "",
  app_title: "企业经营管理平台",
  password: "",
  confirm_password: ""
});

async function submitSetup() {
  if (!form.company_name.trim()) {
    ElMessage.error("请输入公司名称");
    return;
  }
  if (!form.password) {
    ElMessage.error("请输入 admin 新密码");
    return;
  }
  if (form.password !== form.confirm_password) {
    ElMessage.error("两次输入的密码不一致");
    return;
  }
  if (form.password.length < 6) {
    ElMessage.error("密码至少 6 位");
    return;
  }

  saving.value = true;
  try {
    await apiClient.post("/system/setup/", {
      company_name: form.company_name.trim(),
      app_title: form.app_title.trim(),
      password: form.password,
      confirm_password: form.confirm_password
    });
    ElMessage.success("初始化完成");
    await router.replace("/");
  } catch (error) {
    const detail =
      axios.isAxiosError<{ detail?: string }>(error) && error.response?.data.detail
        ? error.response.data.detail
        : "初始化失败，请检查输入后重试";
    ElMessage.error(detail);
  } finally {
    saving.value = false;
  }
}
</script>

<style scoped>
.setup-page {
  display: grid;
  min-height: 100vh;
  padding: 24px;
  background: #eef3f7;
  place-items: center;
}

.setup-panel {
  width: min(520px, 100%);
  padding: 32px;
  background: #ffffff;
  border: 1px solid #d8e2ea;
  border-radius: 10px;
  box-shadow: 0 20px 56px rgba(31, 41, 55, 0.14);
}

.setup-brand {
  display: flex;
  align-items: center;
  gap: 14px;
  margin-bottom: 28px;
}

.setup-brand img {
  width: 52px;
  height: 52px;
  border-radius: 10px;
}

.setup-brand p {
  margin: 0 0 4px;
  color: #667085;
  font-size: 13px;
  font-weight: 700;
  text-transform: uppercase;
}

.setup-brand h1 {
  margin: 0;
  color: #111827;
  font-size: 26px;
}

.setup-form :deep(.el-form-item) {
  margin-bottom: 18px;
}

.setup-submit {
  width: 100%;
}
</style>
