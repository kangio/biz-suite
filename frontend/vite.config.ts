import vue from "@vitejs/plugin-vue";
import { defineConfig, loadEnv } from "vite";
import path from "path";

export default defineConfig(({ mode }) => {
  // 手动加载根目录的 .env 文件
  const env = loadEnv(mode, path.resolve(process.cwd(), '..'), '');
  const appDomain = env.VITE_APP_DOMAIN;

  return {
    base: process.env.NODE_ENV === "production" ? "/static/" : "/",
    plugins: [vue()],
    server: {
      host: "0.0.0.0",
      port: 5173,
      allowedHosts: appDomain ? [appDomain, `.${appDomain.split('.').slice(-2).join('.')}`] : ['all'],
      proxy: {
        "/api": "http://127.0.0.1:8000",
        "/admin": "http://127.0.0.1:8000"
      }
    },
    build: {
      outDir: "dist",
      emptyOutDir: true
    }
  };
});
