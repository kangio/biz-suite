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
