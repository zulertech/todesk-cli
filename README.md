# ToDesk CLI

通过本机 ToDesk CLI，可查询账号与设备、管理远控连接和终端会话。AI 助手也可以调用支持非交互执行的命令。

本文档和示例对应 ToDesk CLI 一期，适用于 ToDesk 5.5.1.0 及以上支持 CLI 的客户端。后续版本以实际支持的命令为准。

## 安全与官方渠道声明

本工具包仅使用 ToDesk 官方客户端自带的 `todesk-cli`，示例代码也只是在本地调用该官方命令，不包含任何私有协议、逆向接口或独立远程控制服务。

请通过 [ToDesk 官网](https://www.todesk.com/download.html) 或官方客户端更新获取 CLI。请勿使用来源不明的第三方 CLI、破解版/绿色版客户端、共享账号、访问密钥生成工具、自动化绕过连接确认或验证码的脚本；这些方式可能导致账号失控、设备被未授权访问、连接记录不可审计或客户端版本不兼容。

连接密码、二次验证、设备确认和交互式终端操作应由使用者本人在官方客户端或真实终端中完成。请勿将密码、Token、设备验证码或完整终端输出粘贴到不可信脚本、在线服务或群聊中。因使用非官方工具、共享凭据或绕过官方安全流程产生的风险与损失，需由使用者自行承担。

## 功能概览

| 功能 | 可用能力 |
| --- | --- |
| 基础诊断 | CLI 版本、客户端通信、服务、网络及登录状态 |
| 账号及设备 | 当前账号、本机设备 ID、当前账号设备列表 |
| 远程连接 | 发起远控、查看连接状态、断开指定或全部远控连接 |
| 远程终端 | 新建、接入、列出、查询、改名及终止远程终端会话 |
| 本机终端 | 新建、接入、列出、查询、改名及终止本机终端会话 |

## 快速开始

1. 从 [ToDesk 官网](https://www.todesk.com/download.html) 安装支持 CLI 的 Windows x64、macOS 或 Linux 客户端。
2. 启动与 CLI 配套的 ToDesk 客户端。需要访问账号设备或发起远控时，请先登录账号。
3. 先确认终端能找到 CLI。Windows 可执行 `where.exe todesk-cli.exe`，macOS、Linux 可执行 `command -v todesk-cli`。若 PATH 中找不到 CLI，先检查实际安装目录。Windows 默认位置为 `C:\Program Files\ToDesk\todesk-cli.exe`，可进入安装目录执行，也可使用完整路径调用。PowerShell 中可执行 `& "$env:ProgramFiles\ToDesk\todesk-cli.exe" version --json`。其他平台或自定义安装路径参照[安装与运行指南](docs/getting-started.md)。
4. 确认 CLI 位置后，在终端执行以下命令（PATH 中找不到时使用实际可执行文件路径）：

```sh
todesk-cli version --json
todesk-cli status --json
todesk-cli device list --json
```

## 接入 AI 助手

AI 助手需要具备在安装 ToDesk 的电脑上执行本地命令的能力。支持 Agent Skills 的助手可以按照平台的 Skill 安装方式使用本仓库中的 [SKILL.md](SKILL.md)，并保留其中引用的文档。能够读取网页和运行终端的助手，也可以读取本仓库的 Skill 后执行相应命令。

例如，向 AI 助手发送以下请求。

> 请阅读本仓库的 SKILL.md，使用本机 ToDesk CLI 检查客户端状态，并列出我当前账号下的设备列表，包含在线和离线设备。按实际返回结果反馈，遇到错误时说明原因。

AI 还可以帮助完成以下任务。

- 查询当前账号下的设备及在线状态，根据设备名称或部分 ID 从返回的列表中筛选目标。
- 连接指定远程电脑、查看远控连接状态并断开指定连接。执行 `device connect` 需要交互式终端。若 AI 的执行环境不支持交互，请用户在原生终端运行命令，并按 ToDesk 提示完成验证。
- 查询本机或远程终端会话。新建或接入会话需要交互式终端（TTY）。AI 助手通过非交互方式调用时，请在原生终端中执行对应命令。

## 文档

| 文档 | 内容 |
| --- | --- |
| [SKILL.md](SKILL.md) | AI 助手执行规则、一期命令速查及结果处理 |
| [安装与运行指南](docs/getting-started.md) | 三个平台的安装位置、运行环境及登录要求 |
| [CLI 命令参考](docs/commands.md) | 21 个业务命令的用法、参数及返回字段 |
| [退出码与异常处理](docs/error-codes.md) | 一期退出码及异常处理 |
| [使用示例](examples/README.md) | AI 提示词、终端命令流程及 Python 调用示例 |

## 调用示例

本仓库提供可运行的 Python 3 示例，通过标准库调用本机 CLI 并解析 JSON 输出。如果 CLI 不在 PATH，可以指定实际可执行文件路径。

```sh
python examples/todesk_cli_example.py devices
python examples/todesk_cli_example.py connections
```

更多用法参见 [examples](examples/README.md)。

## 版本

当前为 ToDesk CLI 一期，命令范围以 ToDesk 5.5.1.0（5510）为基准。本文适用于 ToDesk 5.5.1.0 及以上支持 CLI 的客户端。不同客户端版本的命令、字段和错误码可能调整，实际以本机 `todesk-cli --help` 及命令返回为准。
