# BizSuite Windows installer

目标：安装机不需要 Python、Node、pixi、Inno Setup 或 .NET SDK。构建机负责生成一个完整的 `BizSuite-Setup-x64.exe`，安装后只有一个后端端口 `8000`，业务页面由浏览器打开。

## 产物形态

安装目录可由用户自定义，默认：

```text
C:\Program Files\BizSuite\
```

运行数据固定在：

```text
C:\ProgramData\BizSuite\
  config\app.env
  data\app.sqlite3
  media\
  backups\
  logs\
```

安装内容：

- 内置 Python 运行时和 Python 依赖。
- Django 后端。
- Vue 构建产物。
- Waitress 本机服务启动脚本。
- WinSW 服务包装器。
- BizSuite 右下角应用图标。
- Inno Setup 卸载程序。

## 构建前提

只要求构建机具备这些工具，安装机不需要：

- pixi：用于复用当前项目环境。
- .NET SDK 8+：用于编译托盘程序为单文件 exe。
- Inno Setup 6：用于生成安装包。
- `packaging/windows/vendor/WinSW-x64.exe`：服务包装器，放入仓库外或构建环境中。

`WinSW-x64.exe` 不随源码提交；构建脚本会检查它是否存在。

## 构建

```powershell
.\packaging\windows\build-release.ps1
```

生成：

```text
dist\windows\installer\BizSuite-Setup-x64.exe
```

## 安装行为

安装器会：

1. 复制完整运行文件到用户选择的安装目录。
2. 创建 `C:\ProgramData\BizSuite` 数据目录。
3. 写入 `C:\ProgramData\BizSuite\config\app.env`。
4. 执行数据库迁移和静态文件收集。
5. 注册 `BizSuiteService` Windows 服务。
6. 启动服务。
7. 注册托盘程序登录自启。
8. 启动右下角 BizSuite 图标。

默认只监听本机：

```text
127.0.0.1:8000
```

安装时勾选“允许局域网访问 8000 端口”后：

```text
0.0.0.0:8000
```

并写入 Windows 防火墙规则 `BizSuite 8000`。

## 右下角菜单

托盘菜单保持简单：

```text
打开业务系统
访问地址：http://127.0.0.1:8000

服务状态：运行中
启动服务
停止服务
重启服务

立即备份
打开数据目录
打开备份目录
查看日志

开机自启：已启用
退出应用
```

`退出应用` 的含义是停止后端服务并关闭右下角图标。

## 注册表

安装器写入：

```text
HKLM\Software\Microsoft\Windows\CurrentVersion\Uninstall\BizSuite_is1
HKLM\Software\BizSuite
HKCU\Software\Microsoft\Windows\CurrentVersion\Run\BizSuiteTray
HKLM\SYSTEM\CurrentControlSet\Services\BizSuiteService
```

服务注册表由 WinSW 创建和删除，不直接手工写服务项。

## 卸载行为

Windows “设置 -> 应用 -> 已安装的应用 -> 卸载”会调用 Inno Setup 生成的：

```text
C:\Program Files\BizSuite\unins000.exe
```

卸载会：

1. 关闭托盘进程。
2. 停止并删除 `BizSuiteService`。
3. 删除防火墙规则 `BizSuite 8000`。
4. 删除托盘登录自启注册表。
5. 删除 `HKLM\Software\BizSuite`。
6. 删除开始菜单和桌面快捷方式。
7. 删除安装目录。

默认保留：

```text
C:\ProgramData\BizSuite
```

业务数据和备份不随普通卸载删除。卸载器会询问是否同时删除该目录，并要求二次确认；只有确认后才会删除业务数据、备份、日志和配置。
