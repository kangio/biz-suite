import { createRouter, createWebHistory } from "vue-router";

import DashboardView from "./views/DashboardView.vue";
import DocumentFormView from "./views/DocumentFormView.vue";
import DocumentsView from "./views/DocumentsView.vue";

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: "/",
      name: "dashboard",
      component: DashboardView
    },
    {
      path: "/documents",
      name: "documents",
      component: DocumentsView
    },
    {
      path: "/documents/new",
      name: "document-new",
      component: DocumentFormView
    }
  ]
});
