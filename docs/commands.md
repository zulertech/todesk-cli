# ToDesk CLI 一期命令参考

适用 ToDesk 5.5.1.0 及以上支持 CLI 的客户端。本文对应一期命令范围，后续版本以实际支持的命令为准。下文的登录要求以一期实现为准，后续版本的登录及授权要求以客户端实际提示为准。

## 命令约定

- 表格中省略了 `todesk-cli` 前缀。执行时使用实际 CLI 路径。
- `<参数>` 必填，`[参数]` 可选。执行时不输入尖括号或方括号。
- `<deviceid>` 是 9 位设备 ID，建议按字符串传递。
- 消息内容、会话名称含空格时使用引号。
- `-h / --help` 可用于查看总帮助和各层级帮助。
- 支持 JSON 的命令使用 `--json` 获取结构化结果。交互式连接和终端的新建、接入使用实时终端输出。
- 以下示例 ID、名称和 JSON 数据均是示意值，请替换为实际目标。

## 1. 统一返回格式

常规 JSON 输出包含四个字段。

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `success` | boolean | 命令请求是否成功处理 |
| `code` | integer | 进程退出码，具体含义见[退出码说明](error-codes.md) |
| `data` | object / array / string / null | 命令数据。失败时通常为含 `msg` 的对象 |
| `timestamp` | string / null | 响应时间，UTC ISO 8601 格式；时间获取失败时可为空 |

示例：

```json
{
  "success": true,
  "code": 0,
  "data": {
    "version": "5.5.1.0"
  },
  "timestamp": "2026-12-21T08:00:00Z"
}
```

字段顺序不固定。普通文本模式的失败信息通过 stderr 输出，例如 `(exit_code=106)`。交互式命令输出连接进度、提示和最终结果。

## 2. 基础与账号

| 命令 | 必填参数 | JSON 成功返回 `data` | 登录要求 |
| --- | --- | --- | --- |
| `version [--json]` | 无 | `version` | 无需登录 |
| `echo [message] [--json]` | 无；消息可选 | 字符串，默认 `hello` | 无需登录 |
| `status [--json]` | 无 | 客户端运行环境状态 | 无需登录 |
| `user info [--json]` | 无 | 当前账号信息 | 需要登录 |
| `device id [--json]` | 无 | `device_id` | 无需登录 |

```sh
todesk-cli version --json
todesk-cli --version
todesk-cli echo "hello" --json
todesk-cli status --json
todesk-cli user info --json
todesk-cli device id --json
```

### status 返回字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `app_version` | string | ToDesk 主程序版本 |
| `os_version` | string | 主控端操作系统信息 |
| `service_status` | string | `running` / `stopped` / `unknown` |
| `network_status` | string | `connected` / `disconnected` / `unknown` |
| `is_logged_in` | boolean | 客户端是否已登录账号 |

```json
{
  "success": true,
  "code": 0,
  "data": {
    "app_version": "5.5.1.0",
    "os_version": "Windows 11 64-bit",
    "service_status": "running",
    "network_status": "connected",
    "is_logged_in": true
  },
  "timestamp": "2026-12-21T08:00:00Z"
}
```

### user info 返回字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `username` | string | 账号名称，存在时返回；手机号和邮箱按客户端规则脱敏，普通用户名可能原样返回 |
| `nickname` | string | 当前用户昵称 |
| `is_vip` | boolean | 当前账号是否为会员 |

`device id` 返回本机设备 ID。

## 3. 设备列表

`device list [--json]`

获取当前登录账号下的设备列表。无需提供设备 ID。

```sh
todesk-cli device list --json
```

若需要按设备名称或部分 ID 查找，读取返回的列表并在调用侧按字段筛选。若需要展示在线设备，筛选 `is_online: true`。

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `items` | array | 设备对象列表 |
| `items[].device_id` | string | 设备 ID |
| `items[].device_name` | string | 设备名称 |
| `items[].is_online` | boolean | 是否在线 |
| `items[].platform` | string | 平台，例如 windows、mac、linux、android，实际值以返回为准 |

```json
{
  "success": true,
  "code": 0,
  "data": {
    "items": [
      {
        "device_id": "111111111",
        "device_name": "办公电脑",
        "platform": "windows",
        "is_online": true
      },
      {
        "device_id": "222222222",
        "device_name": "备用电脑",
        "platform": "windows",
        "is_online": false
      }
    ]
  },
  "timestamp": "2026-12-21T08:00:00Z"
}
```

当前账号没有设备时，`items` 是空数组。

## 4. 远控连接

### device connect

`device connect <deviceid> [--stdin]`

| 参数 | 是否必填 | 说明 |
| --- | --- | --- |
| `deviceid` | 是 | 目标设备 ID |
| `--stdin` | 否 | 从标准输入读取一行连接密码，供用户安全输入 |

需要客户端登录。

```sh
todesk-cli device connect 111111111
```

交互命令不支持 `--json`。CLI 会反馈连接进度，连接验证由 ToDesk 处理。必要时由用户在交互环境中完成验证。连接成功后可在 ToDesk 中使用远控窗口。退出码 0 表示远控会话成功建立，用户跳过锁屏解锁时也可能返回 0；结合最终提示确认被控端是否已解锁。

使用 `--stdin` 在发起连接前取消密码输入时返回 2。需要查询连接状态时使用下方命令。

### device status

`device status [--json]`

需要客户端登录，用于查询本机发起的控制模式连接，包括连接中与已连接的会话。

```sh
todesk-cli device status --json
```

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `has_active_connections` | boolean | 是否存在已建立的连接 |
| `total` | integer | 返回的连接数量 |
| `connections` | array | 连接对象列表 |
| `message` | string | 未找到远控连接时返回的提示 |
| `connections[].device_id` | string | 目标设备 ID |
| `connections[].device_name` | string | 设备名称，连接建立前可能为空 |
| `connections[].platform` | string | 被控端平台 |
| `connections[].connection_state` | string | `connecting` 或 `connected` |
| `connections[].connection_start_time` | string / null | UTC 连接开始时间 |

```json
{
  "success": true,
  "code": 0,
  "data": {
    "has_active_connections": true,
    "total": 1,
    "connections": [
      {
        "device_id": "111111111",
        "device_name": "办公电脑",
        "platform": "windows",
        "connection_state": "connected",
        "connection_start_time": "2026-12-21T07:55:00Z"
      }
    ]
  },
  "timestamp": "2026-12-21T08:00:00Z"
}
```

### device disconnect

`device disconnect [<deviceid>|all] [--json]`

需要客户端登录。

| 用法 | 行为 |
| --- | --- |
| `device disconnect 111111111` | 断开指定设备连接 |
| `device disconnect` | 提示用户输入目标设备 ID，从标准输入读取一行 |
| `device disconnect all` | 断开本机发起的全部控制模式连接，包括在途连接请求 |

```sh
todesk-cli device disconnect 111111111 --json
```

成功时返回 `disconnected_count`（数量）及 `message`（操作提示）。省略参数后读取失败、输入为空、为 `all` 或参数格式校验未通过时返回 2。指定设备没有匹配连接时返回 106，显式执行 `all` 但没有连接时正常返回 0，`disconnected_count` 为 0。断开全部连接前应确认用户确实要求该操作。

## 5. 远程终端与本机终端

`term` 在目标设备上建立终端会话，`lterm` 管理本机终端会话。远程终端需要客户端登录，本机终端无需账号登录。

| 操作 | 远程终端命令 | 本机终端命令 |
| --- | --- | --- |
| 新建 | `term -d <deviceid> new <session_name>` | `lterm new <session_name>` |
| 接入 | `term -d <deviceid> attach <session_name>` | `lterm attach <session_name>` |
| 列表 | `term -d <deviceid> list [--json]` | `lterm list [--json]` |
| 可接入查询 | `term -d <deviceid> has <session_name> [--json]` | `lterm has <session_name> [--json]` |
| 改名 | `term -d <deviceid> rename <old_name> <new_name> [--json]` | `lterm rename <old_name> <new_name> [--json]` |
| 终止 | `term -d <deviceid> kill <session_name> [--json]` | `lterm kill <session_name> [--json]` |

`-d` 与 `--device` 等价，远程终端必须提供设备 ID。远程终端如需从标准输入读取连接密码，可使用可选的 `--stdin`，由用户在实际交互终端输入。

### 5.1 新建与接入

```sh
todesk-cli term -d 111111111 new work
todesk-cli term -d 111111111 attach work
todesk-cli lterm new work
todesk-cli lterm attach work
```

根据实际需求选择新建或接入。两个动作均需要真实 TTY，进入控制台后可通过交互输入执行命令。支持现有会话接入，可能需要用户确认接管。想保留会话时可使用 Ctrl+B 后按 D 分离。Shell 执行 `exit` 可能结束会话。

### 5.2 会话列表

```sh
todesk-cli term -d 111111111 list --json
todesk-cli lterm list --json
```

| 返回字段 | 类型 | 说明 |
| --- | --- | --- |
| `is_local` | boolean | 是否本机终端 |
| `device_id`、`device_name` | string | 目标设备标识及名称 |
| `host_os` | string | 终端宿主平台，如 windows、macos、linux、unknown |
| `max_sessions_reached` | boolean | 是否达到会话数量限制 |
| `shell_options` | object | Shell 能力信息 |
| `shell_options.supported` | boolean | 是否提供 Shell 选项 |
| `shell_options.available` | array of string | 可用 Shell 名称 |
| `shell_options.recommended` | string | 推荐 Shell 名称 |
| `sessions` | array | 会话列表 |
| `sessions[].session_id` | string | 会话 ID |
| `sessions[].name` | string | 会话名称 |
| `sessions[].state` | string | `running` 或 `detached` |
| `sessions[].shell` | string | 会话使用的 Shell |
| `sessions[].created_at` | integer | 创建时间（毫秒时间戳） |
| `sessions[].cols`、`sessions[].rows` | integer | 终端尺寸 |
| `sessions[].attached_by_local` | boolean | 本机是否已绑定该会话 |

### 5.3 查询会话是否可接入

```sh
todesk-cli term -d 111111111 has work --json
todesk-cli lterm has work --json
```

返回 `name`、`exists`、`attachable`、`state`，存在时另外返回 `session_id`。

查询成功且可接入返回 0；查询成功但不存在或当前不可接入时返回 1。

```json
{
  "success": true,
  "code": 1,
  "data": {
    "name": "work",
    "exists": false,
    "attachable": false,
    "state": ""
  },
  "timestamp": "2026-12-21T08:00:00Z"
}
```

### 5.4 会话改名

```sh
todesk-cli term -d 111111111 rename work build --json
todesk-cli lterm rename work build --json
```

成功时返回 `session_id`、`old_name`、`name`（新名称）。

### 5.5 会话终止

```sh
todesk-cli term -d 111111111 kill work --json
todesk-cli lterm kill work --json
```

需要真实 TTY，用户确认后终止，成功时返回 `killed: true`、`name` 和 `session_id`。取消操作时 JSON 可返回 `code: 0`、`killed: false`、`cancelled: true`；非交互环境返回 108。

更多端到端场景参见[使用示例](../examples/README.md)。
