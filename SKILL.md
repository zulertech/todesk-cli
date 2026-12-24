---
name: todesk-cli
description: 使用本机 ToDesk CLI 一期能力查询账号与设备、发起和断开远控，以及管理本机与远程终端会话。Use when the user asks to query ToDesk devices, manage remote connections, or operate interactive terminal sessions through the installed ToDesk client.
---

# ToDesk CLI 一期

本文对应 ToDesk CLI 一期，适用于 ToDesk 5.5.1.0 及以上支持 CLI 的客户端，后续版本以实际支持的命令为准。通过本机安装的 ToDesk 客户端完成用户请求的账号与设备查询、远程连接和终端会话操作。仅调用本指南中已支持的命令。

## 0. 官方 CLI 与安全边界

- 只允许调用随官方 ToDesk 客户端发布的 `todesk-cli`，以及本包内仅用于调用该官方 CLI 的示例脚本；不得下载、安装或调用第三方逆向接口、非官方 SDK/命令行、破解版或绿色版客户端、共享账号或访问密钥工具。
- CLI 缺失、版本过低或命令不存在时，只引导用户通过 [ToDesk 官网下载页](https://www.todesk.com/download.html) 或官方客户端更新；不要从第三方代码仓库、网盘、群文件等非官方渠道获取可执行文件。
- 连接密码、设备验证码、二次验证、`y/n` 确认和交互式终端接管，必须由用户在官方客户端或真实终端中完成；不得索取、记录、写入命令参数、日志、脚本或发送到外部服务。
- 不绕过官方登录、权限范围、连接确认、风控策略或审计流程。遇到 `119`、`122` 等错误时按官方提示处理，不尝试破解、重放或绕过。
- 本包中的 Python 示例只是对官方 `todesk-cli` 子进程的本地封装，不代表存在另一套远程控制协议、开放 API 或非官方 SDK。
- 执行断开连接、结束终端会话、连接设备等状态变更操作前，必须确认目标设备或会话；实际结果以 CLI 返回和客户端状态为准。

## 1. 定位 CLI 与检查环境

ToDesk CLI 随支持 CLI 的官方客户端安装。Windows 使用 x64 客户端。

1. Windows 使用 `Get-Command todesk-cli.exe` 或 `where.exe todesk-cli.exe`，macOS、Linux 使用 `command -v todesk-cli`。
2. PATH 中未找到时检查官方安装位置和用户实际安装目录，Windows 还可通过已安装程序信息或运行中的 ToDesk 主程序位置定位。

   | 系统 | 常见位置 |
   | --- | --- |
   | Windows x64 | `%ProgramFiles%\ToDesk\todesk-cli.exe`，或实际安装目录 |
   | macOS | `/Applications/ToDesk.app/Contents/MacOS/todesk-cli`、`/usr/local/bin/todesk-cli` |
   | Linux | `/usr/local/bin/todesk-cli`、`/usr/bin/todesk-cli`、`/opt/todesk/bin/todesk-cli`、`/opt/apps/todesk/bin/todesk-cli`、`/opt/apps/com.todesk/files/bin/todesk-cli` |

3. 找到 CLI 后，执行 `version --json` 确认版本。若路径含空格，使用符合所在 Shell 的引用方式。PowerShell 例如：

   ```powershell
   & "$env:ProgramFiles\ToDesk\todesk-cli.exe" version --json
   ```

   下文中的 `todesk-cli` 表示实际找到的可执行文件。若需确认某命令是否可用，使用对应命令的 `--help`。只有确认 CLI 缺失或安装版本不支持所需能力时，才引导用户到 [ToDesk 官网下载页](https://www.todesk.com/download.html) 安装或更新。
4. 运行 `todesk-cli status --json` 检查 `app_version`、`os_version`、`service_status`、`network_status` 和 `is_logged_in`。必要时使用 `todesk-cli echo hello --json` 检查通信。

`version` 和帮助可独立执行。`echo`、`status`、`device id` 及本机终端 `lterm` 需要主程序正常提供对应能力，但无需账号登录。账号信息、设备列表、远控连接与连接状态、远程终端 `term` 需要客户端登录。出现 101 时引导用户登录；出现 102 时检查并引导用户启动配套客户端。

上述登录要求以一期实现为准。后续版本如提示需要登录、启用 CLI 或授予操作权限，应按实际提示引导用户在客户端自行设置。

`service_status` 可能为 `running`、`stopped`、`unknown`，`network_status` 可能为 `connected`、`disconnected`、`unknown`。保留实际返回的未知状态。

## 2. 一期支持的命令

以下表格省略了 `todesk-cli` 前缀。`<参数>` 必填，`[参数]` 可选。设备 ID 按字符串处理，设备名称或会话名称含空格时使用引号。

### 基础与设备查询

| 命令 | 用途 |
| --- | --- |
| `[命令] --help` | 查看帮助，支持 `-h` |
| `version [--json]` | 查询 CLI 版本，支持 `--version`、`-v` |
| `echo [message] [--json]` | 测试与客户端通信，省略消息时返回 `hello` |
| `status [--json]` | 查看客户端服务、网络和登录状态 |
| `user info [--json]` | 查看当前账号的用户名、昵称、会员状态（手机号和邮箱按客户端规则脱敏） |
| `device id [--json]` | 查看本机设备 ID |
| `device list [--json]` | 列出当前账号下的设备 |

设备列表返回 `data.items`，每项包含 `device_id`、`device_name`、`is_online`、`platform`。如果用户需要按名称、部分设备 ID 查找或仅查看在线设备，先获取设备列表，然后在 AI 助手侧根据对应字段筛选。

### 远控连接

| 命令 | 用途 |
| --- | --- |
| `device connect <deviceid> [--stdin]` | 连接指定设备，等待连接结果 |
| `device status [--json]` | 查询本机发起的远控连接 |
| `device disconnect <deviceid> [--json]` | 断开指定设备的远控连接 |
| `device disconnect [--json]` | 从标准输入读取需要断开的设备 ID |
| `device disconnect all [--json]` | 断开全部远控连接 |

- 先根据用户提供的设备 ID 或当前设备列表确认目标，匹配不唯一时请用户选择。
- `device connect` 是交互命令，不支持 `--json`。在普通交互终端中执行并等待最终结果，连接验证由 ToDesk 负责。需要从标准输入读取一行连接密码时支持 `--stdin`，由用户在安全的终端交互中输入。不要要求用户把密码发送到 AI 对话。退出码 0 表示远控会话已成功建立，用户跳过锁屏解锁时也可能返回 0；根据最终提示确认被控端是否已解锁。
- `device status` 返回本机发起的控制模式连接，包括 `has_active_connections`、`total` 和 `connections`，每项包括 `device_id`、`device_name`、`platform`、`connection_state`、`connection_start_time`。只有 `connected` 表示连接已建立。没有连接时还会返回提示字段 `message`。
- 断开连接优先显式指定设备 ID。省略目标时从标准输入读取一行设备 ID，读取失败、输入为空、为 `all` 或参数格式校验未通过时返回 2。只有用户要求断开所有控制模式连接时才在命令行显式使用 `all`。成功时可读取 `disconnected_count`。

### 远程终端

所有远程终端命令需使用 `-d <deviceid>`（或 `--device <deviceid>`）指定目标设备。

| 命令 | 用途 |
| --- | --- |
| `term -d <deviceid> new <session_name>` | 新建并进入远程终端 |
| `term -d <deviceid> attach <session_name>` | 接入已有远程终端 |
| `term -d <deviceid> list [--json]` | 列出远程终端会话 |
| `term -d <deviceid> has <session_name> [--json]` | 查询会话是否存在且可接入 |
| `term -d <deviceid> rename <old_name> <new_name> [--json]` | 重命名远程终端会话 |
| `term -d <deviceid> kill <session_name> [--json]` | 终止指定终端会话 |

### 本机终端

| 命令 | 用途 |
| --- | --- |
| `lterm new <session_name>` | 新建并进入本机终端 |
| `lterm attach <session_name>` | 接入已有本机终端 |
| `lterm list [--json]` | 列出本机终端会话 |
| `lterm has <session_name> [--json]` | 查询会话是否存在且可接入 |
| `lterm rename <old_name> <new_name> [--json]` | 重命名本机终端会话 |
| `lterm kill <session_name> [--json]` | 终止指定终端会话 |

远程与本机终端共有规则：

- `new`、`attach` 要求真实 TTY，且不支持 `--json`。只有当前执行环境提供交互式终端时才调用。当前执行环境为非交互方式时，提供对应命令并引导用户在原生终端执行。
- 远程终端连接验证由 ToDesk 处理，必要时在交互终端由用户完成输入。`term` 支持可选 `--stdin` 读取一行连接密码，避免把凭据直接拼入命令行。
- 使用 `list` 查询 `data.sessions`。会话状态包括 `running` 和 `detached`。使用 `has` 返回的 `exists` 与 `attachable` 判断是否可直接接入。客户端提示接管已有会话时等待用户确认。
- 终端支持 Ctrl+B 后按 D 分离会话，后续可通过 `attach` 进入。执行 Shell 的 `exit` 可能结束会话。
- `kill` 即使指定 `--json` 也需要真实 TTY 和用户确认，非交互环境返回 108。用户取消终止可能返回 `code: 0`，数据中 `killed: false`、`cancelled: true`，按实际业务结果反馈。

## 3. 输出和退出码

优先对支持 JSON 的命令使用 `--json`，并读取实际进程退出码。统一 JSON 对象包含 `success`（布尔值）、`code`（退出码）、`data`（数据或错误信息）、`timestamp`（UTC 响应时间）。

设备列表格式示例，以下数据仅用于说明：

```json
{
    "success": true,
    "code": 0,
    "data": {
        "items": [
            {
                "device_id": "111111111",
                "device_name": "办公电脑",
                "is_online": true,
                "platform": "windows"
            }
        ]
    },
    "timestamp": "2026-12-21T08:00:00Z"
}
```

普通文本模式的错误输出到 stderr。JSON 失败时读取 `data.msg`，`data.reason` 存在时提供辅助说明。字段顺序不固定。

| 退出码 | 含义 |
| --- | --- |
| 0 | 操作成功或交互正常结束，结合业务数据判断实际结果 |
| 1 | `term/lterm has` 未找到会话或会话当前不可接入 |
| 2 | 命令用法错误，查看 `--help` |
| 101 | 客户端未登录 |
| 102 | 客户端不可用 |
| 104 | 参数无效或资源冲突 |
| 105 | 网络、协议或通用失败（含中心请求频率限制） |
| 106 | 目标设备、连接或会话不存在 |
| 108 | 无法使用交互终端 |
| 110 | 目标设备离线 |
| 118 | 连接验证超时 |
| 119 | 密码鉴权失败、连接验证阶段取消或远程终端密码输入取消 |
| 122 | 权限或连接策略禁止 |

`device connect --stdin` 在发起请求前取消连接密码输入时返回 2。`has` 查询返回 `success: true, code: 1` 时，根据 `exists` 和 `attachable` 说明会话状态，而非报服务异常。用户取消终止会话时也根据 `killed`、`cancelled` 判断是否实际终止。

## 4. 使用场景

以下目标 ID 和会话名仅作示例，实际操作需要用真实值替换。

### 查看当前账号下的设备列表

```sh
todesk-cli status --json
todesk-cli device list --json
```

检查正常后展示 `data.items` 中的全部设备，包含实际设备 ID、名称、在线状态及平台。查找指定名称时同样在返回列表中匹配，失败或列表为空时如实说明。

### 连接并检查远控状态

```sh
todesk-cli device list --json
todesk-cli device connect 111111111
todesk-cli device status --json
```

先确认目标，再进行连接操作。如果需要用户验证，请等待用户在交互环境中完成。用户要求断开时执行 `todesk-cli device disconnect 111111111 --json`。

### 接入远程终端

先查询会话状态。以下新建、接入步骤仅在具备交互式终端（TTY）时执行。

```sh
todesk-cli term -d 111111111 list --json
todesk-cli term -d 111111111 has work --json
```

- `exists: false` 且用户要求新建时，执行 `todesk-cli term -d 111111111 new work`。
- `exists: true, attachable: true` 时，按用户要求执行 `todesk-cli term -d 111111111 attach work`。
- 会话存在但当前不可直接接入时，说明会话状态。若用户需要接管，遵循客户端的接管确认流程。

### 本机终端会话

先查询会话状态。以下新建、接入步骤仅在具备交互式终端（TTY）时执行。

```sh
todesk-cli lterm list --json
todesk-cli lterm has work --json
```

会话不存在且用户要求新建时执行 `todesk-cli lterm new work`；如已有可接入会话，则按用户要求执行 `todesk-cli lterm attach work`。存在但不可直接接入时，按客户端提示处理接管确认。需要真实交互终端而当前 AI 不具备该能力时，给出对应命令并引导用户在本机终端执行。

## 5. 参考文档

按需阅读以下一期文档。

- [安装与运行指南](docs/getting-started.md)
- [CLI 命令参考](docs/commands.md)
- [退出码与异常处理](docs/error-codes.md)
- [使用示例](examples/README.md)
- [Python 调用示例](examples/todesk_cli_example.py)

实际结果以 CLI 回包及终端输出为准。按用户请求确认目标设备、会话以及本机或远程终端的执行位置，再进行相应操作。仅使用本指南所列的 CLI 命令和 ToDesk 的正常连接验证流程。不要编造设备、连接或会话信息，也不要将真实账号、设备信息、连接凭据或终端输出擅自发送给外部服务。
