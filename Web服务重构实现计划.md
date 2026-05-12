# 进销存管理 Web 服务重构实现计划

源文件：`进销存管理.XLSM`

数据导出目录：`exports_进销存管理_20260512_214038`

目标：将 Excel VBA 进销存系统重构为可维护、可备份、可一键启动的本地 Web 应用。

## 1. 技术栈和交付架构

### 1.1 技术栈

```text
后端语言：Python 3.13
后端框架：Django 5.2 + Django REST Framework
前端语言：TypeScript
前端框架：Vue 3 + Element Plus
数据库：SQLite
导入导出：Excel / CSV
打印：HTML 模板 / PDF
运行方式：Windows 单机服务 / 一键启动包
开发环境：pixi
```

当前开发环境已通过 `pixi run check-env` 验证：

```text
Python 3.13.13
Node.js 22.22.2
uv 0.11.13
Django 5.2.14
```

### 1.2 交付形态

最终用户不需要安装 `pixi`、Python、Node、PostgreSQL 或 Docker。

```text
JinXiaoCun/
  jinxiaocun-server.exe
  start.exe
  stop.exe
  web/
  data/
    app.sqlite3
    media/
    backups/
  config/
    app.env
  logs/
```

要求：

- 安装后可注册为 Windows 服务。
- 支持开机自启。
- 默认访问 `http://127.0.0.1:8000`。
- 局域网访问需要用户显式开启。
- 数据文件、附件、配置、备份路径固定且可迁移。

### 1.3 应用架构

采用：

```text
前后端分离开发，单体化部署
```

开发期：

- Vue 前端通过 REST API 调用 Django 后端。
- Node 只用于前端开发和构建。
- Django 提供 API、鉴权、数据模型、导入导出、打印、备份恢复。

交付期：

- Vue 构建后的静态文件由 Django 托管。
- SQLite 作为本地数据库文件。
- 使用 Waitress 或打包后的服务程序启动 Django。
- 最终只启动一个本地服务进程。

运行结构：

```text
浏览器
  ↓
Django / Waitress 服务
  ├─ Vue 静态页面
  ├─ REST API
  ├─ 登录鉴权和权限
  ├─ SQLite 数据库
  ├─ media 附件目录
  ├─ Excel/CSV 导入导出
  ├─ HTML/PDF 打印
  └─ 备份恢复
```

PostgreSQL 只作为后续服务器版迁移目标，不作为第一版默认依赖。

## 2. 产品范围

第一版定位：

```text
轻量进销存 + 收付款 + 客户/供应商对账工具
```

第一版必须保留的业务闭环：

- 客户 -> 成品销售 -> 收款 -> 客户对账 -> 导出/打印。
- 供应商 -> 原料入库/采购 -> 付款 -> 供应商对账 -> 导出/打印。
- 原料 -> 原料入库/原料出库 -> 原料库存流水。
- 成品 -> 成品入库/成品销售 -> 成品库存流水。

第一版不做：

- 完整 ERP。
- 复杂成本核算。
- 生产制造。
- 多账套。
- 多仓复杂调拨。
- 审批流引擎。
- 银行流水自动识别。
- 发票接口。
- 移动端。

## 3. UI 设计规范

### 3.1 风格定位

```text
稳定、干净、大气、现代
```

推荐方向：

```text
企业后台骨架 + 单据工作台首页 + 财务式对账表格 + 轻量现代视觉细节
```

### 3.2 布局

- 左侧导航按业务域分组：客户、供应商、商品、原料、成品、入库、出库、收款、付款、对账、报表、系统设置。
- 顶部工具栏只放全局搜索、导入导出、备份、当前用户。
- 主内容区使用浅灰背景，业务内容容器使用白底。
- 主区域以列表页、详情页、单据页为主。
- 高频编辑使用抽屉或详情页，复杂单据不放进小弹窗。
- 不做营销式 Hero，不使用大面积装饰图。

### 3.3 表格

- 表格是核心工作区，默认中等偏紧凑密度。
- 金额列右对齐，保留两位小数。
- 数量列右对齐，精度按业务配置。
- 日期统一 `yyyy-MM-dd`。
- 单号、客户、供应商、商品编码等关键列固定在左侧。
- 操作列固定在右侧。
- 支持筛选、排序、列显隐、批量导出。

### 3.4 表单和单据

- 单据页采用“基础信息 + 明细表格 + 底部汇总”结构。
- 高频字段放首屏，低频字段折叠。
- 保存、确认、作废、打印、导出按钮位置固定。
- 状态统一使用 Tag。
- 状态文案包括：`草稿`、`已确认`、`部分收款`、`已收款`、`部分付款`、`已付款`、`已作废`。

### 3.5 颜色

- 主色：稳重蓝，用于主按钮、当前菜单、关键链接。
- 成功色：绿色，用于已完成、已收款、已核销。
- 警示色：橙色，用于部分收款、待确认、库存预警。
- 危险色：红色，用于作废、删除、逾期、异常。
- 中性色：灰色，用于草稿、禁用、辅助说明。

### 3.6 首页和对账

首页优先做单据工作台：

- 快捷入口：原料入库、原料出库、成品入库、成品销售、收款、付款、客户对账、供应商对账。
- 关键数字：本月销售、本月收款、应收余额、应付余额、库存预警、待处理单据。

对账页采用财务账本风格：

- 按日期、单号、摘要、应收/应付、收款/付款、余额展示。
- 合计行清楚固定。
- 页面、导出、打印口径一致。

## 4. 数据和迁移规范

### 4.1 已导出数据表

| 现有表 | CSV 文件 | 用途 | 主键/业务键 |
| --- | --- | --- | --- |
| 客户信息 | `19_客户信息.csv` | 客户主数据 | `编码` |
| 供应商信息 | `18_供应商信息.csv` | 供应商主数据 | `编码` |
| 成品代码 | `21_成品代码.csv` | 成品/服务档案 | `货品编码` |
| 原料代码 | `20_原料代码.csv` | 原料档案 | `货品编码` |
| 成品数据库 | `16_成品数据库.csv` | 成品出入库/销售流水 | `单号 + 编码 + __source_row` |
| 原料数据库 | `17_原料数据库.csv` | 原料出入库流水 | `单号 + 编码 + __source_row` |
| 收款明细 | `08_收款明细.csv` | 客户收款 | `日期 + 编号 + 金额 + __source_row` |
| 付款明细 | `07_付款明细.csv` | 供应商付款 | `日期 + 编号 + 金额 + __source_row` |
| 客户对账 | `05_客户对账.csv` | 历史客户对账视图 | 辅助校验 |
| 供应商对账 | `03_供应商对账.csv` | 历史供应商对账视图 | 辅助校验 |
| BOM | `10_BOM.csv` | BOM 关系 | `成品编码 + 原料编码 + __source_row` |
| 其他信息 | `11_其他信息.csv` | 字典配置 | `类别 + 名称 + __source_row` |

其余报表、界面、隐藏表只作为参考，不作为事实表。

### 4.2 迁移原则

- Excel 只作为导入导出格式，不作为新系统数据库。
- 系统内部主键使用自增 ID 或 UUID。
- 所有导入数据保留 `__source_file`、`__sheet_name`、`__source_row`。
- 原始流水优先，历史报表只做校验参考。
- 无法匹配的数据进入导入异常表，不静默丢弃。
- Excel 日期序列号统一转换为 `yyyy-MM-dd`。
- 当前负库存作为历史事实导入，不在迁移阶段自动修正。

### 4.3 导入顺序

```text
1. 客户信息
2. 供应商信息
3. 成品代码
4. 原料代码
5. 成品数据库
6. 原料数据库
7. 收款明细
8. 付款明细
9. BOM
10. 其他信息
```

### 4.4 导入审计

建立 `ImportBatch`：

- `source_file`
- `source_dir`
- `started_at`
- `finished_at`
- `operator`
- `status`
- `total_rows`
- `success_rows`
- `failed_rows`

建立 `ImportError`：

- `batch`
- `sheet_name`
- `csv_file`
- `source_row`
- `field_name`
- `raw_value`
- `error_type`
- `message`

## 5. 目标数据模型

### 5.1 基础资料

`Customer` 客户：

- `code`
- `name`
- `contact_name`
- `phone`
- `address`
- `opening_balance`
- `remark`
- `is_active`
- `source_file`
- `source_row`

`Supplier` 供应商：

- `code`
- `name`
- `contact_name`
- `phone`
- `address`
- `opening_balance`
- `remark`
- `is_active`

`Item` 商品/原料/成品：

- `code`
- `name`
- `spec`
- `unit`
- `item_type`：`raw_material` / `finished_good` / `service`
- `sale_price`
- `purchase_price`
- `category`
- `opening_qty`
- `current_qty`
- `stock_warning_qty`
- `is_active`

### 5.2 统一单据

使用统一单据模型承载原料入库、原料出库、成品入库、成品销售等业务。

`BusinessDocument` 单据头：

- `document_no`
- `document_type`
- `partner_type`：`customer` / `supplier` / `internal`
- `customer`
- `supplier`
- `document_date`
- `warehouse`
- `business_type`
- `shipping_method`
- `contact_name`
- `phone`
- `address`
- `total_amount`
- `status`
- `created_by_name`
- `remark`
- `source_file`
- `source_sheet`

`document_type`：

- `raw_purchase_in`：原料入库/采购入库。
- `raw_sale_out`：原料出库/原料销售。
- `raw_production_out`：原料生产领用。
- `finished_production_in`：成品入库。
- `finished_sale_out`：成品销售出库。
- `finished_other_out`：成品其他出库。

`BusinessDocumentLine` 单据明细：

- `document`
- `line_no`
- `item`
- `item_code`
- `item_name`
- `spec`
- `unit`
- `unit_price`
- `quantity`
- `discount_rate`
- `amount`
- `remark`
- `source_row`

历史数据唯一约束建议：`source_file + source_sheet + source_row`。

新增业务数据唯一约束建议：`document + line_no`。

### 5.3 库存流水

`InventoryTransaction`：

- `item`
- `warehouse`
- `direction`：`in` / `out`
- `quantity`
- `unit_cost`
- `amount`
- `document`
- `document_line`
- `transaction_date`
- `source_type`
- `remark`

第一版记录数量流水和余额展示，不做复杂成本核算。库存余额必须可由期初和流水重算。

### 5.4 收付款和核销

`PaymentRecord`：

- `payment_no`
- `payment_type`：`receive` / `pay`
- `customer`
- `supplier`
- `payment_date`
- `amount`
- `account`
- `payment_method`
- `remark`
- `source_row`

`PaymentAllocation`：

- `payment`
- `document`
- `invoice_record`
- `allocated_amount`
- `allocated_at`
- `remark`

导入阶段收付款可先进入未分配状态，后续通过人工核销或半自动建议进行分配。

### 5.5 开票和对账

`InvoiceRecord`：

- `invoice_no`
- `customer`
- `invoice_date`
- `invoice_type`
- `amount`
- `tax_amount`
- `total_amount`
- `related_document`
- `status`
- `remark`
- `attachment`

`ReconciliationStatement`：

- `statement_no`
- `partner_type`
- `customer`
- `supplier`
- `period_start`
- `period_end`
- `opening_balance`
- `document_amount`
- `invoice_amount`
- `payment_amount`
- `ending_balance`
- `status`
- `generated_at`
- `confirmed_at`
- `remark`

`ReconciliationLine`：

- `statement`
- `date`
- `document_type`
- `document_no`
- `description`
- `debit_amount`
- `credit_amount`
- `balance`
- `related_document`
- `related_payment`
- `related_invoice`

## 6. 功能模块

第一版必做：

- 登录、用户、角色、权限。
- 客户管理。
- 供应商管理。
- 商品/原料/成品管理。
- 原料入库。
- 原料出库/原料销售。
- 成品入库。
- 成品出库/成品销售。
- 收款登记。
- 付款登记。
- 开票登记。
- 客户应收余额。
- 供应商应付余额。
- 客户对账单。
- 供应商对账单。
- Excel/CSV 导入导出。
- 入库单、出库单、销售单、对账单打印。
- 操作日志。
- 一键备份和恢复。

后续增强：

- 自定义字段。
- 自定义导出模板。
- 自定义打印模板。
- 单号规则配置。
- 客户分类。
- 收款方式配置。
- 费用。
- 完整采购订单流程。
- 库存成本核算。
- 库存调拨。
- 发票接口。
- 银行流水导入。
- 企业微信/钉钉通知。
- 移动端简版。

## 7. API 规范

基础接口：

```text
/api/auth/login/
/api/auth/logout/
/api/auth/me/
/api/auth/change-password/
/api/customers/
/api/suppliers/
/api/items/
/api/business-documents/
/api/business-documents/{id}/lines/
/api/inventory-transactions/
/api/invoices/
/api/payments/
/api/payment-allocations/
/api/reconciliation-statements/
/api/import-batches/
/api/export-jobs/
/api/print-templates/
/api/backups/
/api/audit-logs/
```

动作接口：

```text
POST /api/business-documents/{id}/confirm/
POST /api/business-documents/{id}/void/
POST /api/business-documents/{id}/print/
POST /api/payments/{id}/allocate/
POST /api/reconciliation-statements/generate/
POST /api/import-batches/upload/
POST /api/backups/create/
POST /api/backups/{id}/restore/
```

## 8. 页面规划

- 登录页。
- 首页工作台。
- 客户列表和详情。
- 供应商列表和详情。
- 商品/原料/成品档案。
- 原料入库单。
- 原料出库单。
- 成品入库单。
- 成品销售出库单。
- 库存流水。
- 收款列表和登记。
- 付款列表和登记。
- 开票列表和登记。
- 客户对账单。
- 供应商对账单。
- 数据导入。
- 数据导出。
- 打印模板。
- 备份恢复。
- 用户权限。
- 操作日志。

## 9. 登录鉴权和权限

### 9.1 鉴权方案

第一版基于 Django 官方认证体系：

- 用户模型使用 Django `User` 或自定义 `User` 扩展。
- 密码使用 Django 默认哈希存储。
- 后端管理使用 Django Admin。
- 前端业务接口使用 Django Session Authentication + CSRF。

后续如果需要移动端或第三方 API，再增加 DRF Token 或 JWT。第一版不默认使用 JWT。

### 9.2 默认账号

```text
用户名：admin
密码：889600
角色：系统管理员
```

规则：

- 仅在数据库没有任何用户时自动创建。
- 已存在用户时不覆盖密码。
- 首次登录后提示修改密码。
- 修改密码和管理员重置密码必须记录操作日志。
- 备份恢复后保持原有账号密码。

### 9.3 角色

- `系统管理员`
- `业务主管`
- `销售/制单`
- `财务`
- `只读查看`

### 9.4 权限

- 查看/编辑客户。
- 查看/编辑供应商。
- 查看/编辑商品。
- 查看/新增/编辑/确认/作废入库单。
- 查看/新增/编辑/确认/作废出库单。
- 登记收款。
- 登记付款。
- 登记开票。
- 生成对账单。
- 导入数据。
- 导出数据。
- 打印单据。
- 备份恢复。
- 查看金额。

金额字段是否可见单独控制。

### 9.5 安全要求

- 登录失败做基础频率限制。
- 修改密码需要输入原密码。
- 关键操作日志记录用户、时间、IP、对象、动作和变更摘要。
- 生产模式关闭 Django Debug。
- 默认监听 `127.0.0.1`，局域网访问由用户显式开启。

## 10. 打印、导入导出、备份

### 10.1 打印

第一版模板：

- 原料入库单。
- 原料出库单。
- 成品入库单。
- 成品出库单。
- 销售单。
- 送货单。
- 客户对账单。
- 供应商对账单。
- 开票申请单。
- 收款确认单。
- 付款确认单。

要求：

- 使用 HTML 模板生成打印页。
- 支持浏览器预览。
- 支持 PDF 导出。
- 黑白打印清楚。
- 表头、明细、合计、签字栏布局稳定。

### 10.2 导入导出

导入流程：

```text
上传文件 -> 字段映射 -> 预校验 -> 错误报告 -> 确认导入 -> 导入批次日志
```

导出流程：

```text
当前筛选条件 -> 选择导出字段 -> 下载 Excel/CSV
```

所有导入必须保留：

- 原文件名。
- 原工作表名。
- 原始行号。
- 导入批次号。
- 导入时间。
- 操作人。

### 10.3 备份恢复

备份内容：

- SQLite 数据库文件。
- `media` 附件目录。
- 打印模板。
- 导入原始文件。
- 配置文件。
- 系统版本信息。

备份能力：

- 手动一键备份。
- 每日自动备份。
- 保留最近 N 份。
- 支持下载备份包。

恢复流程：

```text
上传备份包 -> 校验版本 -> 生成当前快照 -> 停止写入 -> 恢复数据库和附件 -> 重启服务
```

SQLite 要求：

- 默认开启 WAL 模式。
- 备份时使用 SQLite 在线备份 API 或短暂停止写入。
- 后续迁移 PostgreSQL 时通过 Django ORM 或 JSON/CSV 迁移，不依赖 SQLite 私有特性。

## 11. 实施阶段

### 阶段 0：数据确认和模型冻结

交付物：

- 数据字典。
- ER 图。
- 迁移规则。
- 异常数据清单。

验收：

- 21 个 CSV 字段含义明确。
- 主键、业务键、关联关系明确。
- 第一版模型冻结。

### 阶段 1：原型验证

功能：

- 客户、供应商、商品/原料/成品导入。
- 成品数据库、原料数据库导入。
- 收款明细、付款明细导入。
- 统一单据列表和详情。
- 基础库存流水。
- 基础应收/应付余额。
- 基础打印和导出。

验收：

- 能按客户查看历史成品销售和收款。
- 能按供应商查看历史原料入库和付款。
- 能生成客户应收余额。
- 能生成供应商应付余额。
- 能打印入库单、出库单、销售单和对账单。

### 阶段 2：可交付版本

功能：

- 用户权限。
- 操作日志。
- Excel 导入导出。
- 客户/供应商对账单。
- 打印模板管理。
- 附件上传。
- 一键备份恢复。
- 自动备份。
- 导入错误报告。

验收：

- 数据导入可重复验证。
- 关键操作有日志。
- 备份包可恢复到新环境。
- 对账金额可追溯到单据、开票、收付款。

### 阶段 3：行业化定制

功能：

- 自定义字段。
- 自定义导出模板。
- 自定义打印模板。
- 单号规则配置。
- 客户分类。
- 收付款方式配置。
- 基础状态流配置。

### 阶段 4：增强扩展

按真实需求追加：

- 完整采购订单。
- 成本核算。
- 库存调拨。
- 费用。
- 发票接口。
- 银行流水导入。
- 企业微信/钉钉通知。
- 移动端简版。

## 12. 风险和约束

- Excel 原始数据没有严格主键：系统使用内部主键，并保留源文件、源表、源行号。
- 历史报表和新系统口径可能不一致：以原始流水为事实表，历史报表只做对照。
- 收付款无法自动匹配单据：初始导入先进入未分配状态，提供人工核销。
- 库存存在负数：作为历史事实导入，后续通过盘点或调整单修正。
- 打印格式可能频繁变化：模板版本化，不把样式写死在业务逻辑中。

## 13. 下一步

1. 生成数据字典。
2. 绘制 ER 图。
3. 创建 Django + Vue 项目骨架。
4. 编写 SQLite 初始迁移和导入脚本。
5. 导入核心 CSV，验证数量、金额、库存流水、应收应付余额。

## 14. 编译和启动方案

### 14.1 开发环境前提

开发期使用 `pixi` 管理 Python、Node 和项目依赖。当前项目根目录已提供 `pixi.toml`，后续开发命令统一在项目根目录执行。

环境检查：

```powershell
pixi run check-env
```

后端、前端依赖检查：

```powershell
pixi run backend-check
pixi run frontend-install
```

说明：

- `backend-check` 只检查 Django 配置、URL、应用注册和基础系统配置。
- `frontend-install` 会在 `frontend/` 下安装 npm 依赖，生成 `package-lock.json`。
- `node_modules/` 不进入代码仓库。

### 14.2 后端启动

开发期后端启动：

```powershell
pixi run backend-dev
```

默认监听：

```text
http://127.0.0.1:8000
```

健康检查：

```text
GET http://127.0.0.1:8000/api/health/
```

预期返回：

```json
{"status": "ok"}
```

数据库迁移：

```powershell
pixi run backend-migrate
```

默认 SQLite 数据库路径：

```text
data/app.sqlite3
```

该文件是运行数据，不提交到代码仓库。迁移或导入数据前应先确认当前数据库是否需要备份。

### 14.3 前端启动

开发期前端启动：

```powershell
pixi run frontend-dev
```

默认监听：

```text
http://127.0.0.1:5173
```

开发期前端通过 Vite 代理访问后端：

```text
/api   -> http://127.0.0.1:8000
/admin -> http://127.0.0.1:8000
```

开发期推荐启动顺序：

```text
1. pixi run backend-migrate
2. pixi run backend-dev
3. pixi run frontend-dev
4. 浏览器访问 http://127.0.0.1:5173
```

### 14.4 编译和静态文件收集

前端生产构建：

```powershell
pixi run frontend-build
```

构建产物目录：

```text
frontend/dist/
```

Django 静态文件收集：

```powershell
pixi run python backend/manage.py collectstatic --noinput
```

收集产物目录：

```text
staticfiles/
```

说明：

- `frontend/dist/` 是前端构建产物，不作为源码维护重点。
- `staticfiles/` 是 Django 托管静态文件的收集目录，实际产物不提交。
- 后续单机交付包应优先使用已构建的前端静态文件，由 Django/Waitress 统一服务。

### 14.5 测试和质量检查

后端测试：

```powershell
pixi run backend-test
```

后端 lint：

```powershell
pixi run lint
```

前端构建检查：

```powershell
pixi run frontend-build
```

每次涉及后端配置、模型、API 或导入逻辑时，至少执行：

```powershell
pixi run backend-check
pixi run backend-test
pixi run lint
```

每次涉及前端页面、路由、组件或 API client 时，至少执行：

```powershell
pixi run frontend-build
```

### 14.6 本地单机运行方案

第一版本地单机服务使用：

```text
浏览器 -> Django/Waitress -> SQLite + media + staticfiles
```

本地服务默认只监听：

```text
127.0.0.1:8000
```

局域网访问需要用户显式开启，并同步调整：

- `DJANGO_ALLOWED_HOSTS`
- `DJANGO_CORS_ALLOWED_ORIGINS`
- 服务监听地址
- Windows 防火墙规则

生产运行建议命令形态：

```powershell
pixi run waitress-serve --listen=127.0.0.1:8000 config.wsgi:application
```

实际交付时不要求用户安装 `pixi`。上述命令仅用于开发期验证，最终应封装为可执行程序或 Windows 服务。

### 14.7 Windows 交付启动方案

最终交付包建议结构：

```text
JinXiaoCun/
  jinxiaocun-server.exe
  start.exe
  stop.exe
  web/
  data/
    app.sqlite3
    media/
    backups/
  config/
    app.env
  logs/
```

启动流程：

```text
1. 读取 config/app.env
2. 确认 data/、media/、backups/、logs/ 目录存在
3. 执行数据库迁移
4. 检查默认管理员是否需要初始化
5. 启动 Django/Waitress 服务
6. 打开默认浏览器访问 http://127.0.0.1:8000
```

停止流程：

```text
1. 停止接收新请求
2. 等待当前写入完成
3. 关闭服务进程
4. 写入停止日志
```

Windows 服务能力：

- 支持注册为 Windows 服务。
- 支持开机自启。
- 服务日志写入 `logs/`。
- 服务启动前不自动覆盖数据库或配置。
- 备份恢复前必须先生成当前快照。

### 14.8 当前已验证命令

当前代码架构初始化后已验证：

```powershell
pixi run backend-check
pixi run backend-migrate
pixi run backend-test
pixi run lint
pixi run frontend-install
pixi run frontend-build
```

当前本地访问已验证：

```text
http://127.0.0.1:8000/api/health/ -> {"status": "ok"}
http://127.0.0.1:5173/ -> Vue 工作台页面
```
