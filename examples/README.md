# ToDesk CLI 一期使用示例

以下示例适用于 ToDesk 5.5.1.0 及以上支持 CLI 的客户端，后续版本以实际支持的命令为准。设备 ID、名称及会话名均为示例，执行时替换为实际目标。

## 1. AI 助手提示词示例

| 用户请求 | AI 可用命令 | 预期结果 |
| --- | --- | --- |
| 查看我当前账号下的设备列表 | `status`、`device list` | 返回全部设备及其在线状态 |
| 查找名字包含办公的电脑 | `device list` | 对 `device_name` 在调用侧进行关键词筛选 |
| 查看本机设备 ID | `device id` | 返回本机设备 ID |
| 查询当前登录账号 | `user info` | 返回账号及昵称等信息，手机号和邮箱按客户端规则脱敏 |
| 连接指定远程电脑 | `device connect` | 如需输入密码或完成验证，请用户按 ToDesk 提示操作，再根据返回结果确认连接状态 |
| 查看当前有哪些远控连接 | `device status` | 返回实际连接状态 |
| 查询远程终端会话 | `term list`、`term has` | 返回会话列表，或确认指定会话是否存在、可接入 |
| 查询本机终端会话 | `lterm list`、`lterm has` | 返回会话列表，或确认指定会话是否存在、可接入 |

AI 助手首次使用前应该读取 [SKILL.md](../SKILL.md)。

## 2. 查询当前账号下的设备列表

```sh
todesk-cli status --json
todesk-cli device list --json
```

在 PowerShell 中展示全部设备：

```powershell
$result = todesk-cli device list --json | ConvertFrom-Json
$exitCode = $LASTEXITCODE
if ($exitCode -eq 0 -and $result.success) {
    $result.data.items | Select-Object device_id, device_name, is_online, platform
} else {
    Write-Host $result.data.msg
}
```

在 macOS、Linux 中，如已安装 jq：

```sh
if result=$(todesk-cli device list --json); then
    printf '%s\n' "$result" | jq '.data.items[]?'
else
    printf '%s\n' "$result" >&2
fi
```

如需从名称中查找目标，先取得实际返回的设备列表，在调用侧筛选。

## 3. 远控连接及断开

查询设备列表，确定目标设备 ID 后按需连接。

```sh
todesk-cli device list --json
todesk-cli device connect 111111111
todesk-cli device status --json
```

连接所需验证由 ToDesk 处理。执行完毕后根据真实输出判断是否建立连接，以及被控端是否已解锁。跳过锁屏解锁时也可能返回退出码 0。用户要求断开指定设备时：

```sh
todesk-cli device disconnect 111111111 --json
```

## 4. 远程终端

以下新建、接入命令需要在交互式终端（TTY）中执行。

```sh
todesk-cli term -d 111111111 list --json
todesk-cli term -d 111111111 has work --json
```

根据 `has` 的实际结果二选一。

- 会话不存在且用户要求新建：`todesk-cli term -d 111111111 new work`。
- 会话存在且可接入：`todesk-cli term -d 111111111 attach work`。

会话存在但当前不可直接接入时，按用户要求处理接管确认。进入真实交互终端后，可以运行用户要求的命令。例如 Windows CMD 中的 `dir` 或 POSIX Shell 中的 `pwd`。使用 Ctrl+B 后按 D 可分离并保留会话。

按用户要求管理会话：

```sh
todesk-cli term -d 111111111 rename work build --json
todesk-cli term -d 111111111 kill build --json
```

终止会话时需要用户交互确认。

## 5. 本机终端

以下新建、接入命令需要在交互式终端（TTY）中执行。

```sh
todesk-cli lterm list --json
todesk-cli lterm has work --json
```

会话不存在且用户要求新建时使用 `todesk-cli lterm new work`，已有可接入会话时使用 `todesk-cli lterm attach work`。已有会话不可直接接入时，按客户端提示处理接管确认。

## 6. Python 调用示例

[todesk_cli_example.py](todesk_cli_example.py) 使用 Python 3 标准库调用本机 CLI，解析实际 JSON 及退出码。支持在线设备筛选、完整设备列表、连接状态、本机设备 ID 和本机终端会话查询。

从仓库根目录执行：

```sh
python examples/todesk_cli_example.py devices
python examples/todesk_cli_example.py online
python examples/todesk_cli_example.py connections
python examples/todesk_cli_example.py device-id
python examples/todesk_cli_example.py local-sessions
```

macOS 或 Linux 上可以使用 `python3`。CLI 不在 PATH 时，通过 `--cli` 指定实际位置：

```powershell
python examples/todesk_cli_example.py --cli "C:\Program Files\ToDesk\todesk-cli.exe" devices
```

```sh
python3 examples/todesk_cli_example.py --cli /Applications/ToDesk.app/Contents/MacOS/todesk-cli devices
```

示例脚本只执行查询命令。若脚本收到 CLI 的 JSON 错误结果，将返回对应退出码，并输出错误提示、实际退出码及存在的 `reason`。
