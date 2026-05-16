<template>
  <main class="login-page">
    <section class="login-shell">
      <div class="login-brand-panel">
        <div class="brand-mark">BS</div>
        <div>
          <p class="brand-kicker">BizSuite</p>
          <h1>企业经营管理平台</h1>
          <p class="brand-copy">
            销售、采购、生产、收付款与对账统一管理，适合本地单机部署的轻量业务系统。
          </p>
        </div>

        <div class="login-highlights">
          <span>本地数据</span>
          <span>权限登录</span>
          <span>业务留痕</span>
        </div>
      </div>

      <section class="login-card">
        <div class="login-card-header">
          <div>
            <p class="login-eyebrow">Secure Access</p>
            <h2>登录系统</h2>
          </div>
        </div>

        <el-form :model="form" class="login-form" @submit.prevent>
          <el-form-item>
            <el-input
              v-model="form.username"
              autocomplete="username"
              placeholder="用户名"
              size="large"
              @keyup.enter="login"
            >
              <template #prefix>
                <el-icon><User /></el-icon>
              </template>
            </el-input>
          </el-form-item>
          <el-form-item>
            <el-input
              v-model="form.password"
              type="password"
              show-password
              autocomplete="current-password"
              placeholder="密码"
              size="large"
              @keyup.enter="login"
            >
              <template #prefix>
                <el-icon><Lock /></el-icon>
              </template>
            </el-input>
          </el-form-item>

          <el-button
            class="login-submit"
            type="primary"
            size="large"
            :loading="loading"
            @click="login"
          >
            登录
          </el-button>
        </el-form>

      </section>
    </section>
  </main>
</template>

<script setup lang="ts">
import { Lock, User } from "@element-plus/icons-vue";
import { ElMessage } from "element-plus";
import { reactive, ref } from "vue";
import { useRoute, useRouter } from "vue-router";

import { apiClient } from "../api/client";

const router = useRouter();
const route = useRoute();
const loading = ref(false);

const form = reactive({
  username: "",
  password: ""
});

async function login() {
  if (!form.username || !form.password) {
    ElMessage.error("请输入用户名和密码");
    return;
  }

  loading.value = true;
  try {
    await apiClient.post("/auth/login/", {
      username: form.username.trim(),
      password: form.password
    });
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || "登录失败，请检查用户名和密码");
    loading.value = false;
    return;
  }

  const redirect =
    typeof route.query.redirect === "string" && route.query.redirect !== "/login"
      ? route.query.redirect
      : "/";

  try {
    await router.replace(redirect);
  } catch {
    window.location.href = redirect;
  } finally {
    loading.value = false;
  }
}
</script>

<style scoped>
.login-page {
  display: grid;
  min-height: 100vh;
  padding: 32px;
  background:
    linear-gradient(135deg, rgba(31, 78, 121, 0.1), transparent 34%),
    linear-gradient(315deg, rgba(16, 112, 92, 0.12), transparent 38%),
    #eef3f7;
  place-items: center;
}

.login-shell {
  display: grid;
  grid-template-columns: minmax(0, 1.08fr) minmax(360px, 0.72fr);
  width: min(1040px, 100%);
  min-height: 560px;
  overflow: hidden;
  background: #ffffff;
  border: 1px solid #d8e2ea;
  border-radius: 10px;
  box-shadow: 0 24px 70px rgba(31, 41, 55, 0.16);
}

.login-brand-panel {
  position: relative;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 32px;
  padding: 48px;
  color: #ffffff;
  background:
    linear-gradient(140deg, rgba(9, 53, 82, 0.94), rgba(18, 110, 91, 0.88)),
    repeating-linear-gradient(
      135deg,
      rgba(255, 255, 255, 0.08) 0,
      rgba(255, 255, 255, 0.08) 1px,
      transparent 1px,
      transparent 18px
    );
}

.brand-mark {
  display: grid;
  width: 56px;
  height: 56px;
  place-items: center;
  color: #0f3d5f;
  background: #ffffff;
  border-radius: 8px;
  font-size: 20px;
  font-weight: 800;
}

.brand-kicker,
.login-eyebrow {
  margin: 0 0 10px;
  color: rgba(255, 255, 255, 0.76);
  font-size: 13px;
  font-weight: 700;
  text-transform: uppercase;
}

.login-brand-panel h1 {
  max-width: 520px;
  margin: 0;
  font-size: 40px;
  line-height: 1.18;
}

.brand-copy {
  max-width: 520px;
  margin: 18px 0 0;
  color: rgba(255, 255, 255, 0.82);
  font-size: 16px;
  line-height: 1.8;
}

.login-highlights {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.login-highlights span {
  padding: 8px 12px;
  color: rgba(255, 255, 255, 0.9);
  border: 1px solid rgba(255, 255, 255, 0.26);
  border-radius: 999px;
  font-size: 13px;
}

.login-card {
  display: flex;
  flex-direction: column;
  justify-content: center;
  padding: 48px;
  background: #ffffff;
}

.login-card-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 18px;
  margin-bottom: 28px;
}

.login-eyebrow {
  color: #667085;
}

.login-card h2 {
  margin: 0;
  color: #111827;
  font-size: 28px;
}

.login-form :deep(.el-form-item) {
  margin-bottom: 18px;
}

.login-submit {
  width: 100%;
  margin-top: 4px;
}

@media (max-width: 860px) {
  .login-page {
    padding: 16px;
  }

  .login-shell {
    grid-template-columns: 1fr;
  }

  .login-brand-panel,
  .login-card {
    padding: 28px;
  }

  .login-brand-panel h1 {
    font-size: 30px;
  }
}

@media (max-width: 520px) {
  .login-card-header {
    flex-direction: column;
  }
}
</style>
