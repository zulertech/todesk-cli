# 安装与运行指南

## 1. 支持平台和版本

本文对应 ToDesk CLI 一期，适用于 ToDesk 5.5.1.0 及以上支持 CLI 的客户端。后续版本以实际支持的命令为准，客户端安装包需要包含 CLI 功能。

- Windows x64 客户端使用 `todesk-cli.exe`，x86 和 XP 构建关闭 CLI 功能。
- macOS、Linux 使用 `todesk-cli`。

请从 [ToDesk 官网下载页](https://www.todesk.com/download.html) 获取支持 CLI 能力的官方安装包，或直接通过 ToDesk 客户端的官方更新能力升级。

> 安全提示：不要从第三方仓库、网盘、群文件或破解版安装包获取 `todesk-cli`；不要使用逆向接口、共享 Token、绕过连接确认或验证码的非官方工具。连接密码和二次验证只能由使用者本人在官方客户端或真实终端中输入。

## 2. 查找本机 CLI

### Windows

在 PowerShell 中运行：

```powershell
Get-Command todesk-cli.exe -ErrorAction SilentlyContinue
where.exe todesk-cli.exe
```

若 PATH 中未找到，检查默认目录以及实际安装位置。

| 位置 | 说明 |
| --- | --- |
| `%ProgramFiles%\ToDesk\todesk-cli.exe` | 默认 x64 客户端安装目录 |
| 用户实际安装目录 | 安装时选择其他磁盘或自定义目录 |

```powershell
$cli = "$env:ProgramFiles\ToDesk\todesk-cli.exe"
if (Test-Path -LiteralPath $cli) {
    & $cli version --json
}
```

路径含空格时，PowerShell 使用调用运算符 `&`，CMD 使用双引号包住完整路径。

### macOS

```sh
command -v todesk-cli
/Applications/ToDesk.app/Contents/MacOS/todesk-cli version --json
```

命令链接通常位于 `/usr/local/bin/todesk-cli`。若该命令链接不可用，可以直接运行应用包内的 CLI。

### Linux

```sh
command -v todesk-cli
```

依据发行版安装包检查以下位置。

| 路径 | 说明 |
| --- | --- |
| `/usr/local/bin/todesk-cli` | DEB 等包的命令链接 |
| `/usr/bin/todesk-cli` | RPM 等包的命令链接 |
| `/opt/todesk/bin/todesk-cli` | 常规 Linux 客户端 |
| `/opt/apps/todesk/bin/todesk-cli` | 麒麟系统包 |
| `/opt/apps/com.todesk/files/bin/todesk-cli` | UOS 应用包 |

文档中的 `todesk-cli` 表示实际找到的可执行文件。命令找不到时先检查真实安装位置，确认未安装后才引导用户安装。

## 3. 检查运行环境

```sh
todesk-cli version --json
todesk-cli status --json
todesk-cli echo hello --json
```

- `version` 查看安装的 CLI 版本，可独立执行。
- `status` 查看当前客户端版本、操作系统、服务、网络和登录状态。
- `echo` 用于测试 CLI 与客户端之间的通信。
- 如果客户端无法连接，确认 ToDesk 主程序已启动且与 CLI 配套。如果客户端版本过旧或未包含 CLI，可引导用户安装适用的官方版本。

通过 `todesk-cli --help` 检查实际支持的命令。

## 4. 登录要求

下表以一期实现为准。后续版本的登录及授权要求以客户端实际提示为准。如客户端提示未启用 CLI 或缺少权限，请在客户端自行完成设置。

| 操作 | 是否要求登录 |
| --- | --- |
| 帮助、CLI 版本 | 否，可独立执行 |
| 通信测试、客户端状态、本机设备 ID | 否，需要客户端对应能力正常运行 |
| 本机终端 | 否，需要客户端正常运行 |
| 查询账号信息、设备列表、远控连接与连接状态、远程终端 | 是 |

需要登录时，在 ToDesk 客户端完成登录，再执行目标命令。

连接远程设备时遵循 ToDesk 的原有连接验证流程，必要时由用户在客户端或交互终端完成验证。连接失败应根据实际退出码和提示处理。

## 5. 验证接入

```sh
todesk-cli device list --json
```

如果返回 `code: 0`、`success: true`，则从 `data.items` 获取真实设备列表。列表为空也属于成功查询。

进一步接入 AI 助手请阅读 [SKILL.md](../SKILL.md)，其他一期命令参照[命令参考](commands.md)，失败场景参照[退出码说明](error-codes.md)。
