# BizSuite

BizSuite 是一个本地部署的轻量业务管理系统，当前定位是销售管理、收付记录和对账工具。项目从历史 Excel 进销存数据迁移而来，但 Excel 只作为导入导出格式，不作为新系统数据库。

## 技术栈

- 后端：Django 5、Django REST Framework
- 前端：Vue 3、TypeScript、Element Plus、Vite
- 数据库：SQLite
- 静态文件服务：WhiteNoise
- 本机服务：Waitress
- 环境和任务管理：pixi
- 数据导入导出：pandas、openpyxl、CSV/Excel

## 项目内容

当前核心模块包括：

- 客户、供应商等往来单位管理
- 原料、成品等商品资料管理
- 业务单据录入和查询
- 收款、付款记录
- 原料、成品、单品台账和往来对账报表
- Excel/CSV 数据导入基础能力
- Django Admin 管理入口
- 本地 SQLite 数据库、静态文件和日志目录

主要目录：

```text
backend/       Django 后端项目和业务应用
frontend/      Vue 前端项目
data/          本地数据库、media、backups 等运行数据
logs/          本地运行日志
staticfiles/   Django collectstatic 输出目录
```

## 本地使用

首次准备环境：

```powershell
pixi run frontend-install
pixi run backend-migrate
```

开发期启动后端 API：

```powershell
pixi run backend-dev
```

开发期启动前端页面：

```powershell
pixi run frontend-dev
```

默认访问地址：

```text
前端页面：http://127.0.0.1:5173/
前端页面（局域网）：http://192.168.x.x:5173/
后端健康检查：http://127.0.0.1:8000/api/health/
Django Admin：http://127.0.0.1:8000/admin/
```

本地单机服务使用 Waitress：

```powershell
pixi run frontend-build
pixi run python backend/manage.py collectstatic --noinput
cd backend
..\.pixi\envs\default\python.exe -m waitress --listen=0.0.0.0:8000 config.wsgi:application
```

单机服务访问：

```text
http://127.0.0.1:8000/
http://192.168.x.x:8000/
```

## 自定义域名配置

如果需要使用自定义域名访问本地开发环境（例如配置本地 hosts 或使用内网DNS），可以在 `.env` 文件中配置：

```env
# 前端应用域名配置
VITE_APP_DOMAIN=bs.knap.cc
```

配置后，前端和后端会自动加载该域名：

- **前端**：Vite 会自动将该域名添加到允许的主机列表
- **后端**：Django 会自动将该域名添加到 `ALLOWED_HOSTS` 和 CORS 配置

重启开发服务后，可以通过以下方式访问：

```text
http://bs.knap.cc:5173/          # 前端开发服务器
http://bs.knap.cc:5173/api/      # 后端 API（通过代理）
```

## 常用检查

后端检查：

```powershell
pixi run backend-check
pixi run backend-test
pixi run lint
```

前端构建检查：

```powershell
pixi run frontend-build
```

数据库迁移：

```powershell
pixi run backend-migrate
```

静态文件收集：

```powershell
pixi run python backend/manage.py collectstatic --noinput
```

## 项目约定

- 开发使用监听 `0.0.0.0:5173`（前端）和 `127.0.0.1:8000`（后端）。
- 局域网访问配置：在 `.env` 中设置 `DJANGO_CORS_ALLOWED_ORIGINS` 包含本机局域网 IP 的 5173 端口。
- 自定义域名配置：在 `.env` 中设置 `VITE_APP_DOMAIN=your-domain.local`，前端和后端会自动加载该域名配置。
- 生产使用监听 `0.0.0.0:8000`，局域网访问前先确认 `.env` 中的 `DJANGO_ALLOWED_HOSTS` 包含本机局域网 IP。
- SQLite 数据库放在 `data/app.sqlite3`，不提交到 Git。
- 运行日志写入 `logs/`，不提交到 Git。
- 前端构建产物 `frontend/dist/` 和静态收集产物 `staticfiles/` 不作为源码维护重点。
- 原始 Excel 文件和历史导出目录不直接覆盖，新的导出使用带时间戳的新目录。
- 导入迁移脚本应保留来源信息，例如 `__source_file`、`__sheet_name`、`__source_row`。
- 金额、收款、开票、作废、恢复、批量导入等操作要保留可追溯记录。
- 不把密码、密钥、数据库连接串、域名配置写入仓库。

## 业务数据表

当前 SQLite 数据库位于 `data/app.sqlite3`。除 Django 自带的用户、权限、会话、迁移等系统表外，当前业务表如下：

| 表名 | 用途 |
| --- | --- |
| `partners_customer` | 客户主数据。保存客户编码、名称、联系人、电话、地址、期初应收、备注和导入来源信息。 |
| `partners_supplier` | 供应商主数据。保存供应商编码、名称、联系人、电话、地址、期初余额、备注和导入来源信息。 |
| `products_item` | 商品/物料主数据。保存货品编码、名称、规格、单位、类型、售价、进价、分类、库存数量和期初数量/金额。 |
| `documents_businessdocument` | 业务单据主表。保存单号、单据类型、日期、客户/供应商、经手人、送货人、总金额、状态、备注和导入来源信息。 |
| `documents_businessdocumentline` | 业务单据明细表。保存单据行号、仓库、业务类型、货品、数量、单价、折扣、金额和来源行号。 |
| `finance_invoicerecord` | 开票记录。保存发票号、开票日期、客户、关联业务单据、开票类型、金额、状态和备注。 |
| `finance_paymentrecord` | 收付款记录。保存收付款单号、收付款类型、日期、往来单位、金额、账户、方式和备注。 |
| `inventory_warehouse` | 仓库主数据。保存仓库编码、名称、联系人、电话、地址、备注和导入来源信息。 |
| `inventory_employee` | 员工主数据。保存员工编码、姓名、电话、岗位、部门、备注和导入来源信息。 |
| `production_productionwagerecord` | 生产工资记录。保存工资记录号、日期、员工、工作内容、件数、单价、金额和备注。 |

业务表关系：

```text
partners_customer 1 ──< documents_businessdocument
partners_supplier 1 ──< documents_businessdocument

documents_businessdocument 1 ──< documents_businessdocumentline
products_item 1 ──< documents_businessdocumentline

partners_customer 1 ──< finance_invoicerecord
documents_businessdocument 1 ──< finance_invoicerecord

partners_customer 1 ──< finance_paymentrecord
partners_supplier 1 ──< finance_paymentrecord

inventory_employee 1 ──< production_productionwagerecord
```

符号说明：

- `1 ──<` 表示一对多。
- 部分外键允许为空，例如业务单据可按单据类型关联客户或供应商，开票记录和收付款记录也保留了往来单位编码/名称快照。
- 单据明细同时保留 `item_code`、`item_name` 等快照字段，即使 `products_item` 后续资料变化，历史明细仍可追溯。
