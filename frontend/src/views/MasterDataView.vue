<template>
  <section class="page-header">
    <div>
      <h1>{{ title }}</h1>
    </div>
    <el-button type="primary" @click="addRecord">保存</el-button>
  </section>

  <section class="work-panel">
    <el-form :model="form" label-width="96px" class="form-grid">
      <el-form-item label="编码">
        <el-input v-model="form.code" />
      </el-form-item>
      <el-form-item label="名称">
        <el-input v-model="form.name" />
      </el-form-item>
      <el-form-item v-if="isPartner" label="联系人">
        <el-input v-model="form.contact_name" />
      </el-form-item>
      <el-form-item v-if="isPartner" label="电话">
        <el-input v-model="form.phone" />
      </el-form-item>
      <el-form-item v-if="isPartner" label="地址">
        <el-input v-model="form.address" />
      </el-form-item>
      <el-form-item v-if="!isPartner" label="规格型号">
        <el-input v-model="form.spec" />
      </el-form-item>
      <el-form-item v-if="!isPartner" label="单位">
        <el-input v-model="form.unit" />
      </el-form-item>
      <el-form-item v-if="!isPartner" label="类别">
        <el-input v-model="form.category" />
      </el-form-item>
      <el-form-item label="备注">
        <el-input v-model="form.remark" />
      </el-form-item>
    </el-form>
  </section>

  <section class="work-panel">
    <div class="panel-title">
      <h2>{{ title }}列表</h2>
    </div>
    <el-table :data="records" border empty-text="暂无数据">
      <el-table-column prop="code" label="编码" width="140" />
      <el-table-column prop="name" label="名称" min-width="180" />
      <el-table-column v-if="isPartner" prop="contact_name" label="联系人" width="120" />
      <el-table-column v-if="isPartner" prop="phone" label="电话" width="150" />
      <el-table-column v-if="!isPartner" prop="spec" label="规格型号" min-width="180" />
      <el-table-column v-if="!isPartner" prop="unit" label="单位" width="90" />
      <el-table-column prop="remark" label="备注" min-width="160" />
    </el-table>
  </section>
</template>

<script setup lang="ts">
import { ElMessage } from "element-plus";
import { computed, reactive, ref, watch } from "vue";

const props = defineProps<{
  title: string;
  entityType: string;
}>();

interface MasterRecord {
  code: string;
  name: string;
  contact_name: string;
  phone: string;
  address: string;
  spec: string;
  unit: string;
  category: string;
  remark: string;
}

const isPartner = computed(() =>
  ["customer", "supplier"].includes(props.entityType)
);

const form = reactive<MasterRecord>({
  code: "",
  name: "",
  contact_name: "",
  phone: "",
  address: "",
  spec: "",
  unit: "",
  category: "",
  remark: ""
});

const records = ref<MasterRecord[]>([]);

function resetForm() {
  Object.assign(form, {
    code: "",
    name: "",
    contact_name: "",
    phone: "",
    address: "",
    spec: "",
    unit: "",
    category: "",
    remark: ""
  });
}

function addRecord() {
  if (!form.code || !form.name) {
    ElMessage.error("编码和名称必填");
    return;
  }
  records.value.unshift({ ...form });
  resetForm();
  ElMessage.success("已保存");
}

watch(
  () => props.entityType,
  () => {
    records.value = [];
    resetForm();
  }
);
</script>
