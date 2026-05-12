# 进销存管理 Web 服务重构实现计划

源文件：`进销存管理.XLSM`

数据导出目录：`exports_进销存管理_20260512_214038`

计划目标：从 Excel VBA 宏系统迁移为可维护、可部署、可备份、可持续二开的 Web 服务。

## 0. 技术栈和运行环境摘要

### 0.1 第一版默认技术栈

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

### 0.2 当前开发环境

项目根目录已经配置 `pixi.toml` 和 `pixi.lock`。

当前验证通过的开发环境：

```text
Python 3.13.13
Node.js 22.22.2
uv 0.11.13
Django 5.2.14
```

检查命令：

```powershell
pixi run check-env
```

### 0.3 交付环境原则

最终用户不需要安装 `pixi`、Python、Node、PostgreSQL 或 Docker。

交付目标是：

```text
安装后可开机自启
本机或局域网浏览器访问
数据存放在 SQLite 文件和附件目录中
支持一键备份、一键恢复
后续可迁移到 PostgreSQL 服务器版
```

## 1. 产品定位

第一版不要做完整 ERP，但也不要只做单一销售表单。它应该是：

**轻量进销存 + 收付款 + 客户/供应商对账工具**

核心链路：

```text
客户 -> 成品销售 -> 收款 -> 客户对账 -> 导出/打印
供应商 -> 原料入库/采购 -> 付款 -> 供应商对账 -> 导出/打印
原料 -> 原料入库/原料出库 -> 原料库存流水
成品 -> 成品入库/成品销售 -> 成品库存流水
```

第一版不追求完整财务、复杂成本核算、生产制造和多组织管理，但要保留现有 Excel 已经存在且业务上自闭环的模块：

- 原料入库。
- 原料出库/原料销售。
- 成品入库。
- 成品出库/成品销售。
- 收款。
- 付款。
- 客户对账。
- 供应商对账。
- 商品/原料/成品基础资料。
- 客户/供应商基础资料。

这样既保持第一版可落地，又避免数据模型过窄导致后续无法承接现有业务。

## 2. 推荐技术选型

推荐主路线：

```text
后端：Django + Django REST Framework
前端：Vue 3 + TypeScript + Element Plus
数据库：SQLite
异步任务：Celery + Redis
部署：Windows 单机服务 / 一键启动包
导入导出：openpyxl / pandas / CSV
打印：HTML 模板 -> PDF
备份：SQLite 数据库文件 + media 附件目录 + 配置文件打包
```

选择 Django 的原因：

- 自带用户、权限、后台管理、ORM、迁移系统，适合客户、订单、收款、开票、对账类 CRUD 系统。
- 数据模型可控，后续能按客户需求扩字段、改导入模板、改打印模板。
- Django Admin 可作为内部运维后台，前端 Vue 专注业务操作界面。
- SQLite 无需额外数据库服务，适合单机、低并发、无专职运维的 Windows 用户。

可选服务器增强版：

```text
Django + Vue 3 + PostgreSQL
```

当后续出现多用户高并发、集中服务器部署、复杂权限隔离或大量数据分析需求时，再迁移 PostgreSQL。第一版不把 PostgreSQL 作为默认依赖。

### 2.1 最终交付形态

最终交付包应尽量做到用户无额外依赖：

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

运行方式：

- 安装后可注册为 Windows 服务。
- 开机自启。
- 默认浏览器访问 `http://127.0.0.1:8000`。
- 局域网场景可访问 `http://电脑IP:8000`。

开发环境可以使用 `pixi` 管理 Python、Node 和构建工具，但最终用户不需要安装 `pixi`、Python、Node、PostgreSQL 或 Docker。

## 3. 参考系统借鉴点

参考对象不是为了照搬功能，而是学习成熟系统的业务划分和交互方式。

- Dolibarr：参考客户、产品、订单、发票、收款、库存模块的拆分方式。
- Invoice Ninja：参考发票、客户、付款记录的列表/详情/状态流体验。其文档强调付款记录应关联客户，通常也关联发票，用于保持余额和报表准确。
- Akaunting：参考轻量财务中的客户、发票、付款、导入导出、角色权限、仪表盘结构。
- ERPNext：参考 Payment Entry 的核销思想。ERPNext 将收付款记录与销售发票、采购发票、订单预付款等单据关联，这个思路适合后续做应收应付核销。

参考资料：

- Dolibarr 文档：https://wiki.dolibarr.org/
- Invoice Ninja Invoices：https://invoiceninja.github.io/docs/user-guide/invoices
- Invoice Ninja Payments：https://invoiceninja.github.io/docs/user-guide/payments
- Akaunting 文档：https://akaunting.com/hc/docs/
- ERPNext Payment Entry：https://docs.frappe.io/erpnext/v14/user/manual/en/accounts/payment-entry

## 4. UI 和交互原则

整体 UI 应偏向企业内部业务系统，而不是营销页面。

### 4.1 布局

- 左侧主导航：客户、供应商、商品、原料、成品、入库、出库、收款、付款、对账、报表、系统设置。
- 顶部工具区：当前账套、快速搜索、导入、导出、备份、用户菜单。
- 主区域以列表页和详情页为主，少用大卡片。
- 高频业务使用抽屉或弹窗编辑，减少页面跳转。
- 每个列表页提供筛选、排序、列显隐、批量导出。

### 4.2 列表页

列表页应是核心工作台。

通用能力：

- 关键字段固定列。
- 金额右对齐。
- 日期统一 `yyyy-MM-dd`。
- 状态用 Tag 展示，例如 `草稿`、`已确认`、`部分收款`、`已收款`、`已作废`。
- 支持按客户、日期范围、单号、状态、制单人筛选。
- 支持保存常用筛选视图。

### 4.3 详情页

详情页建议采用：

```text
顶部：单据编号、客户、状态、操作按钮
中部：基础信息 + 明细行
底部：开票记录、收款记录、附件、操作日志
```

核心操作按钮：

- 保存草稿
- 确认
- 作废
- 打印
- 导出
- 生成开票记录
- 登记收款

### 4.4 导入导出

Excel 是一等功能，但不能再作为数据库。

导入流程：

```text
上传文件 -> 字段映射 -> 预校验 -> 错误报告 -> 确认导入 -> 生成导入批次日志
```

导出流程：

```text
当前筛选条件 -> 选择导出字段 -> 下载 Excel/CSV
```

所有导入必须保留：

- 原文件名
- 原工作表名
- 原始行号
- 导入批次号
- 导入时间
- 操作人

当前已导出的 CSV 中已有：

- `__source_file`
- `__sheet_name`
- `__source_row`

这些字段应进入迁移日志或原始数据追踪字段。

## 5. 现有数据表清单

当前导出目录包含 21 张业务数据表。

| 现有表 | CSV 文件 | 建议用途 | 主键/业务键 |
| --- | --- | --- | --- |
| 客户信息 | `19_客户信息.csv` | 客户主数据 | `编码` |
| 供应商信息 | `18_供应商信息.csv` | 供应商主数据 | `编码` |
| 成品代码 | `21_成品代码.csv` | 商品/服务主数据 | `货品编码` |
| 原料代码 | `20_原料代码.csv` | 原料主数据 | `货品编码` |
| 成品数据库 | `16_成品数据库.csv` | 成品出入库/销售流水 | `序号`，业务键：`单号 + 编码 + __source_row` |
| 原料数据库 | `17_原料数据库.csv` | 原料出入库流水 | `序号`，业务键：`单号 + 编码 + __source_row` |
| 收款明细 | `08_收款明细.csv` | 客户收款记录 | `__source_row`，业务键：`日期 + 编号 + 金额` |
| 付款明细 | `07_付款明细.csv` | 供应商付款记录 | `__source_row`，业务键：`日期 + 编号 + 金额` |
| 客户对账 | `05_客户对账.csv` | 历史客户对账视图 | `客户编码/单号 + __source_row` |
| 供应商对账 | `03_供应商对账.csv` | 历史供应商对账视图 | `供应商编码/单号 + __source_row` |
| 客户总览 | `06_客户总览.csv` | 历史汇总结果 | `客户编码/客户名称` |
| 供应商总览 | `04_供应商总览.csv` | 历史汇总结果 | `供应商编码/供应商名称` |
| 成品入库 | `14_成品入库.csv` | 单据模板/当前录入区数据 | `单号 + __source_row` |
| 成品出库 | `15_成品出库.csv` | 单据模板/当前录入区数据 | `单号 + __source_row` |
| 原料入库 | `12_原料入库.csv` | 单据模板/当前录入区数据 | `单号 + __source_row` |
| 原料出库 | `13_原料出库.csv` | 单据模板/当前录入区数据 | `单号 + __source_row` |
| BOM | `10_BOM.csv` | BOM 关系 | `成品编码 + 原料编码 + __source_row` |
| 其他信息 | `11_其他信息.csv` | 字典配置 | `类别 + 名称 + __source_row` |
| 账户总览 | `01_账户总览.csv` | 账户余额视图 | 原表无严格 ID |
| 日记账 | `02_日记账.csv` | 资金流水视图 | 原表无严格 ID |
| 单品台账 | `09_单品台账.csv` | 单品流水/查询结果 | `货品编码/单号 + __source_row` |

未作为业务主数据导出的表：

- `主界面`：操作界面。
- `使用说明`：说明页。
- `系统设置`：配置和密码参数。
- `数据查询`：查询条件区。
- `原材料报表`、`成品报表`：公式报表结果。
- `SanTem`、`temp`：隐藏模板/临时表。
- `Sheet1`：登录用户和界面辅助数据。

完整扫描见：`exports_进销存管理_20260512_214038/工作表扫描清单.csv`

## 6. 目标数据模型

第一版建议模型如下。

### 6.1 基础资料

#### Customer 客户

来源：`客户信息`

字段：

- `code`：客户编码，唯一。
- `name`：客户名称。
- `contact_name`
- `phone`
- `address`
- `opening_balance`
- `remark`
- `is_active`
- `source_file`
- `source_row`

#### Supplier 供应商

来源：`供应商信息`

字段：

- `code`：供应商编码，唯一。
- `name`：供应商名称。
- `contact_name`
- `phone`
- `address`
- `opening_balance`
- `remark`
- `is_active`

#### Item 商品/服务

来源：`成品代码`、`原料代码`

字段：

- `code`：货品编码，唯一。
- `name`
- `spec`
- `unit`
- `item_type`：`finished_good` / `raw_material` / `service`
- `sale_price`
- `purchase_price`
- `category`
- `opening_qty`
- `current_qty`
- `stock_warning_qty`
- `is_active`

说明：

- 第一阶段可以把“原料”和“成品”统一到 `Item`，用 `item_type` 区分。
- 原料和成品都应进入第一版模型；区别在于第一版先做数量流水和基础对账，不做复杂成本核算。

### 6.2 销售闭环

第一版的业务模型不要只覆盖销售订单。为了复用现有 Excel 数据，应将“单据头 + 单据明细 + 收付款 + 对账”抽象为可扩展结构。销售、采购/原料入库、原料出库、成品入库、成品出库都可以使用相同的单据模式，只是业务类型、往来单位和库存方向不同。

推荐建立统一的业务单据模型：

- `BusinessDocument`：单据头。
- `BusinessDocumentLine`：单据明细。
- `PaymentRecord`：收款/付款记录。
- `ReconciliationStatement`：对账单。
- `InventoryTransaction`：库存流水。

其中销售订单可以是 `BusinessDocument.document_type = finished_sale` 的一种业务单据。文档下方继续保留 `SalesOrder` 命名，是为了便于理解销售闭环；实际实现时建议统一建模，避免后续为每类单据重复建表。

### 6.2.1 统一业务单据

#### BusinessDocument 单据头

来源：

- `成品数据库`
- `原料数据库`
- `成品入库`
- `成品出库`
- `原料入库`
- `原料出库`

字段：

- `document_no`：单号。
- `document_type`：单据类型。
- `partner_type`：`customer` / `supplier` / `internal`。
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

建议单据类型：

- `raw_purchase_in`：原料入库/采购入库。
- `raw_sale_out`：原料出库/原料销售。
- `raw_production_out`：原料生产领用。
- `finished_production_in`：成品入库。
- `finished_sale_out`：成品销售出库。
- `finished_other_out`：成品其他出库。

#### BusinessDocumentLine 单据明细

字段：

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

主键策略：

- 数据库主键使用自增 ID 或 UUID。
- 历史数据唯一约束建议：`source_file + source_sheet + source_row`。
- 新增业务数据唯一约束建议：`document + line_no`。

#### InventoryTransaction 库存流水

字段：

- `item`
- `warehouse`
- `direction`：`in` / `out`。
- `quantity`
- `unit_cost`
- `amount`
- `document`
- `document_line`
- `transaction_date`
- `source_type`
- `remark`

说明：

- 第一版可以先记录数量流水，不做复杂移动加权成本。
- 当前 Excel 中存在负库存，迁移时不要强行修正，先保留历史事实。
- 库存余额可以由期初数量 + 流水汇总得到，也可以维护缓存字段，但缓存值必须可重算。

#### SalesOrder 销售订单

来源：优先从 `成品数据库` 按 `单号` 聚合。

字段：

- `order_no`：单号，唯一。
- `customer`
- `order_date`
- `warehouse`
- `business_type`
- `shipping_method`
- `contact_name`
- `phone`
- `address`
- `total_amount`
- `discount_amount`
- `status`
- `created_by_name`
- `remark`
- `source_file`
- `source_sheet`

状态建议：

- `draft`
- `confirmed`
- `partially_invoiced`
- `invoiced`
- `partially_paid`
- `paid`
- `voided`

#### SalesOrderLine 销售订单明细

来源：`成品数据库` 每一行。

字段：

- `order`
- `line_no`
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

主键策略：

- 数据库主键使用自增 ID 或 UUID。
- 业务唯一约束建议：`order + source_row`。
- 后续手工新增明细使用 `order + line_no`。

#### InvoiceRecord 开票记录

第一版新增表，Excel 中没有完整开票主表。

字段：

- `invoice_no`
- `customer`
- `invoice_date`
- `invoice_type`
- `amount`
- `tax_amount`
- `total_amount`
- `related_order`
- `status`
- `remark`
- `attachment`

状态建议：

- `draft`
- `issued`
- `voided`

#### PaymentRecord 收款记录

来源：`收款明细`

字段：

- `payment_no`
- `customer`
- `payment_date`
- `amount`
- `account`
- `payment_method`
- `remark`
- `source_row`

说明：

- Excel 中收款明细的 `编号` 是客户编码，不是收款单号。
- 导入时应生成系统内部 `payment_no`，例如 `SK-20220218-0001`。

#### PaymentAllocation 收款核销

第一版建议设计，但可以后置到阶段 2。

字段：

- `payment`
- `sales_order`
- `invoice_record`
- `allocated_amount`
- `allocated_at`
- `remark`

用途：

- 支持一笔收款核销多个订单。
- 支持一个订单被多笔收款部分核销。
- 支持只登记收款但暂不分配。

### 6.3 对账

#### ReconciliationStatement 对账单

字段：

- `statement_no`
- `customer`
- `period_start`
- `period_end`
- `opening_balance`
- `sales_amount`
- `invoice_amount`
- `payment_amount`
- `ending_balance`
- `status`
- `generated_at`
- `confirmed_at`
- `remark`

#### ReconciliationLine 对账明细

字段：

- `statement`
- `date`
- `document_type`
- `document_no`
- `description`
- `debit_amount`
- `credit_amount`
- `balance`
- `related_order`
- `related_payment`
- `related_invoice`

## 7. 历史数据迁移策略

### 7.1 导入顺序

建议按以下顺序导入：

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

### 7.2 成品数据库迁移

`成品数据库` 是销售业务最重要的历史流水。

迁移方式：

```text
按 单号 聚合生成 SalesOrder
每一行生成 SalesOrderLine
按 单号 汇总金额生成订单总金额
保留原始 source_file/source_sheet/source_row
```

注意点：

- 同一单号可能有多行商品。
- `单位编号` 对应客户编码。
- `编码` 对应商品编码。
- `日期` 已在 CSV 中转成 `yyyy-MM-dd`。
- Excel 中存在负库存和历史库存异常，第一版迁移不直接重算库存，先保留原始数量和金额。

### 7.3 收款明细迁移

`收款明细` 的 `编号` 对应客户编码。

迁移方式：

```text
每行生成 PaymentRecord
按 编号 匹配 Customer.code
无法匹配客户时进入导入异常表
```

收款和订单的自动核销规则：

第一版建议不强行自动核销，只生成未分配收款。后续提供人工核销界面。

可选半自动规则：

- 同客户。
- 收款日期晚于订单日期。
- 按订单日期从早到晚核销。
- 金额完全匹配时自动关联。
- 金额不完全匹配时标记为待确认。

### 7.4 客户和商品主数据去重

客户：

- 以 `编码` 为唯一键。
- 名称变化时保留当前名称，将历史名称写入备注或别名表。

商品：

- 以 `货品编码` 为唯一键。
- `成品代码` 和 `原料代码` 可以导入同一 `Item` 表。
- 如果编码重复但类型不同，需要人工处理。

### 7.5 导入审计表

建议建立 `ImportBatch` 和 `ImportError`：

#### ImportBatch

- `id`
- `source_file`
- `source_dir`
- `started_at`
- `finished_at`
- `operator`
- `status`
- `total_rows`
- `success_rows`
- `failed_rows`

#### ImportError

- `batch`
- `sheet_name`
- `csv_file`
- `source_row`
- `field_name`
- `raw_value`
- `error_type`
- `message`

## 8. 第一版功能范围

### 8.1 必做功能

- 登录、用户、角色、权限。
- 客户管理。
- 供应商管理。
- 商品/服务管理。
- 原料管理。
- 成品管理。
- 原料入库。
- 原料出库/原料销售。
- 成品入库。
- 成品出库/成品销售。
- 收款登记。
- 付款登记。
- 开票登记。
- 客户应收余额。
- 供应商应付余额。
- 客户对账单生成。
- 供应商对账单生成。
- Excel/CSV 导入。
- Excel/CSV 导出。
- 入库单、出库单、销售单、对账单打印。
- 操作日志。
- 一键备份和恢复。

### 8.2 暂缓功能

- 完整库存成本核算。
- 生产制造。
- 工资、人事。
- 银行流水自动识别。
- 发票接口。
- 移动端。
- 多账套。
- 多仓复杂调拨。
- 多币种。
- 审批流引擎。

### 8.3 可保留但不复杂化的功能

- BOM 查询。
- 库存数量展示。
- 基础采购/入库记录。
- 基础付款记录。
- 基础供应商对账。

这些可以先做基础闭环，暂不做复杂成本、审批和自动化核销。

## 9. API 设计草案

后端 API 建议采用 REST 风格。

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
/api/sales-orders/
/api/sales-orders/{id}/lines/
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

关键动作接口：

```text
POST /api/sales-orders/{id}/confirm/
POST /api/sales-orders/{id}/void/
POST /api/sales-orders/{id}/create-invoice/
POST /api/sales-orders/{id}/register-payment/
POST /api/business-documents/{id}/confirm/
POST /api/business-documents/{id}/void/
POST /api/business-documents/{id}/print/
POST /api/payments/{id}/allocate/
POST /api/reconciliation-statements/generate/
POST /api/import-batches/upload/
POST /api/backups/create/
POST /api/backups/{id}/restore/
```

## 10. 页面规划

### 10.0 登录和账号

页面：

- 登录页。
- 修改密码。
- 当前用户信息。
- 用户管理。
- 角色权限管理。

默认初始化账号：

```text
用户名：admin
密码：889600
```

首次登录后应提示修改密码。初始化脚本如果发现数据库没有用户，应自动创建该默认管理员；如果已有用户，不应覆盖现有密码。

### 10.1 首页仪表盘

展示：

- 本月销售额。
- 本月收款额。
- 应收余额。
- 逾期客户数。
- 最近订单。
- 最近收款。
- 待开票订单。

### 10.2 客户管理

页面：

- 客户列表。
- 客户详情。
- 客户交易流水。
- 客户应收余额。
- 客户对账单。

### 10.3 供应商管理

页面：

- 供应商列表。
- 供应商详情。
- 供应商交易流水。
- 供应商应付余额。
- 供应商对账单。

### 10.4 商品/服务管理

页面：

- 商品列表。
- 商品详情。
- 成品/原料分类筛选。
- 价格和库存字段。

### 10.5 原料业务

页面：

- 原料档案。
- 原料入库单。
- 原料出库单。
- 原料销售单。
- 原料库存流水。

### 10.6 成品业务

页面：

- 成品档案。
- 成品入库单。
- 成品销售出库单。
- 成品库存流水。

### 10.7 销售订单

页面：

- 订单列表。
- 订单详情。
- 新建/编辑订单。
- 订单打印。
- 订单导出。

说明：

- 如果第一版直接以 `BusinessDocument` 实现，销售订单页面可以是筛选了 `finished_sale_out` 的单据视图。
- 后续如果需要报价、合同、正式订单等更细流程，再拆出独立销售订单状态流。

### 10.8 开票记录

页面：

- 开票列表。
- 开票详情。
- 按客户、日期、状态筛选。
- 从订单生成开票记录。

### 10.9 收付款记录

页面：

- 收款列表。
- 收款详情。
- 收款登记。
- 收款核销。
- 未分配收款列表。
- 付款列表。
- 付款详情。
- 付款登记。
- 付款核销。
- 未分配付款列表。

### 10.10 对账

页面：

- 客户对账单生成。
- 客户对账单列表。
- 客户对账单详情。
- 供应商对账单生成。
- 供应商对账单列表。
- 供应商对账单详情。
- PDF 打印。
- Excel 导出。

### 10.11 系统工具

页面：

- 数据导入。
- 数据导出。
- 备份恢复。
- 打印模板。
- 操作日志。
- 用户权限。

## 11. 打印和模板

第一版模板：

- 销售单。
- 送货单。
- 原料入库单。
- 原料出库单。
- 成品入库单。
- 成品出库单。
- 对账单。
- 供应商对账单。
- 开票申请单。
- 收款确认单。
- 付款确认单。

技术实现：

```text
Django 模板渲染 HTML
浏览器预览
WeasyPrint / Playwright 生成 PDF
模板配置保存在数据库
```

模板字段应使用白名单变量，例如：

```text
customer.name
customer.code
order.order_no
order.order_date
order.total_amount
lines[].item_name
lines[].quantity
lines[].unit_price
payments[].amount
statement.ending_balance
```

## 12. 备份恢复

第一版必须产品化。

### 12.1 备份内容

- SQLite 数据库文件，例如 `data/app.sqlite3`。
- media 附件目录。
- 打印模板文件。
- 导入原始文件。
- 系统版本信息。

### 12.2 备份方式

- 手动一键备份。
- 每日自动备份。
- 保留最近 N 份。
- 支持下载备份包。

### 12.3 恢复方式

恢复必须二次确认，并在恢复前自动生成当前快照。SQLite 场景下，恢复流程应先暂停写入，再替换数据库文件和附件目录。

流程：

```text
上传备份包 -> 校验版本 -> 生成当前快照 -> 停止写入 -> 恢复数据库和附件 -> 重启服务
```

SQLite 建议：

- 默认开启 WAL 模式。
- 备份时使用 SQLite 在线备份 API 或短暂停止写入。
- 备份包包含数据库文件、附件目录、配置文件和版本信息。
- 后续迁移 PostgreSQL 时，通过 Django ORM 或导出 JSON/CSV 迁移，不直接依赖 SQLite 私有特性。

## 13. 登录鉴权和权限设计

### 13.1 鉴权方案

第一版基于 Django 官方认证体系实现：

- 用户模型优先使用 Django `User` 或自定义 `User` 扩展。
- 密码使用 Django 默认哈希存储，不保存明文密码。
- 后端管理使用 Django Admin。
- 前端业务接口使用登录态鉴权。

单机部署优先推荐：

```text
Django Session Authentication + CSRF
```

原因：

- 简单可靠。
- 适合浏览器访问的单机/局域网 Web 应用。
- 不需要额外引入 OAuth、OIDC、Keycloak 等复杂依赖。
- 和 Django Admin、权限体系天然兼容。

如果后续需要移动端或第三方 API，再增加：

```text
DRF Token / JWT
```

第一版不建议默认上 JWT，因为会增加刷新、过期、退出、泄露处理复杂度。

### 13.2 默认账号

初始化默认管理员：

```text
用户名：admin
密码：889600
角色：系统管理员
```

规则：

- 仅在数据库没有任何用户时自动创建。
- 已存在用户时，不覆盖密码。
- 首次登录后提示修改密码。
- 修改密码操作必须记录操作日志。
- 备份恢复后保持原有账号密码，不重新初始化默认密码。

### 13.3 参考业界实践

参考方向：

- Django Admin：后台用户、角色、权限、密码哈希、登录会话。
- Django permissions：按模型和操作控制增删改查。
- DRF permissions：按 API 端点控制访问。
- Akaunting / Dolibarr：按角色区分管理员、财务、业务、只读用户。

不引入重型 IAM 系统，除非后续出现企业统一登录、LDAP、OAuth 或多系统集成需求。

### 13.4 角色设计

第一版角色：

- `系统管理员`
- `业务主管`
- `销售/制单`
- `财务`
- `只读查看`

### 13.5 权限粒度

- 查看客户。
- 编辑客户。
- 查看供应商。
- 编辑供应商。
- 查看订单。
- 新增/编辑订单。
- 确认订单。
- 作废订单。
- 查看入库单。
- 新增/编辑入库单。
- 查看出库单。
- 新增/编辑出库单。
- 查看金额。
- 登记收款。
- 登记付款。
- 登记开票。
- 生成对账单。
- 导入数据。
- 导出数据。
- 备份恢复。

金额字段是否可见建议单独控制。

### 13.6 安全要求

- 登录失败应有基础频率限制，避免本机服务被局域网暴力尝试。
- 密码修改需要输入原密码。
- 管理员重置他人密码必须写操作日志。
- 关键操作日志必须记录用户、时间、IP、对象、动作和变更摘要。
- 生产模式关闭 Django Debug。
- 单机局域网部署时，默认只监听 `127.0.0.1`；需要局域网访问时由用户显式开启。

## 14. 实施阶段

### 阶段 0：数据确认和模型冻结

目标：

- 确认 CSV 数据字段。
- 确认主键和关联关系。
- 确认第一版范围。

交付物：

- 数据字典。
- ER 图。
- 迁移规则文档。
- 异常数据清单。

### 阶段 1：原型验证

目标：跑通销售闭环。

功能：

- 客户管理。
- 供应商管理。
- 商品管理。
- 原料/成品基础资料。
- 原料入库、原料出库。
- 成品入库、成品出库/销售。
- 收款记录。
- 付款记录。
- 开票记录。
- 基础应收余额。
- 基础应付余额。
- 基础导出。
- 基础打印。
- 历史数据导入脚本。

验收标准：

- 能导入现有客户、商品、成品数据库、收款明细。
- 能导入供应商、原料代码、原料数据库、付款明细。
- 能按客户查看历史订单和收款。
- 能按供应商查看历史入库和付款。
- 能生成客户应收余额。
- 能生成供应商应付余额。
- 能打印入库单、出库单、销售单和对账单。

### 阶段 2：可交付版本

目标：可给真实中小企业使用。

功能：

- 用户权限。
- 操作日志。
- Excel 导入导出。
- 对账单生成。
- 打印模板管理。
- 附件上传。
- 一键备份恢复。
- 自动备份。
- 导入错误报告。

验收标准：

- 数据导入可重复验证。
- 所有关键操作有日志。
- 备份包可恢复到新环境。
- 对账单金额可追溯到订单、开票、收款。

### 阶段 3：行业化定制

目标：适配不同客户的小差异。

功能：

- 自定义字段。
- 自定义导出模板。
- 自定义打印模板。
- 订单状态流配置。
- 客户分类。
- 收款方式配置。
- 单号规则配置。

### 阶段 4：增强扩展

按真实需求追加：

- 费用。
- 完整采购订单流程。
- 库存成本核算。
- 库存调拨。
- 发票接口。
- 银行流水导入。
- 企业微信/钉钉通知。
- 移动端简版。

## 15. 风险和处理

### 15.1 Excel 原始数据没有严格主键

处理：

- 数据库使用系统自增 ID 或 UUID。
- 保留 `__source_file`、`__sheet_name`、`__source_row`。
- 对主数据使用编码唯一约束。
- 对流水使用业务键 + 源行号辅助去重。

### 15.2 历史报表和新系统计算口径不一致

处理：

- 第一版不要直接承诺完全复刻所有 Excel 报表。
- 先迁移原始流水。
- 报表基于新系统统一口径重算。
- 历史 Excel 报表结果可作为对照，不作为新系统事实表。

### 15.3 收款无法自动匹配订单

处理：

- 初始导入时收款先进入未分配状态。
- 提供人工核销界面。
- 后续再做自动建议。

### 15.4 库存数量异常

处理：

- 第一版保留历史数量，不强行重算成本。
- 第一版建立库存流水和余额展示，但不承诺复杂成本核算。
- 先定义库存事务表、期初库存规则和可重算的库存余额。
- 当前 Excel 中的负库存作为历史事实导入，不在迁移阶段自动修正。

### 15.5 打印格式频繁变化

处理：

- 打印用 HTML 模板。
- 模板版本化。
- 不把样式写死在后端逻辑中。

## 16. 推荐下一步

下一步建议先做三个文档/产物：

1. 数据字典：逐列解释 21 个 CSV 的字段含义、类型、是否必填、目标模型字段。
2. ER 图：确定第一版数据库表关系。
3. 导入脚本原型：先把 `客户信息`、`供应商信息`、`成品代码`、`原料代码`、`成品数据库`、`原料数据库`、`收款明细`、`付款明细` 导入 SQLite，验证关联关系、库存流水、应收余额和应付余额计算。

只要这三步跑通，再开始正式搭 Django + Vue 项目，风险会低很多。
