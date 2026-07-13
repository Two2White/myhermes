<p align="center">
  <img src="assets/banner.png" alt="Hermes Agent" width="100%">
</p>

# Hermes Agent ☤
<p align="center">
  <a href="https://hermes-agent.nousresearch.com/">Hermes Agent</a> | <a href="https://hermes-agent.nousresearch.com/">Hermes Desktop</a>
</p>
<p align="center">
  <a href="https://hermes-agent.nousresearch.com/docs/"><img src="https://img.shields.io/badge/Docs-hermes--agent.nousresearch.com-FFD700?style=for-the-badge" alt="文档"></a>
  <a href="https://discord.gg/NousResearch"><img src="https://img.shields.io/badge/Discord-5865F2?style=for-the-badge&logo=discord&logoColor=white" alt="Discord"></a>
  <a href="https://github.com/NousResearch/hermes-agent/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="许可证: MIT"></a>
  <a href="https://nousresearch.com"><img src="https://img.shields.io/badge/由-Nous%20Research%20构建-blueviolet?style=for-the-badge" alt="由 Nous Research 构建"></a>
  <a href="README.zh-CN.md"><img src="https://img.shields.io/badge/Lang-中文-red?style=for-the-badge" alt="中文"></a>
  <a href="README.ur-pk.md"><img src="https://img.shields.io/badge/Lang-اردو-green?style=for-the-badge" alt="اردو"></a>
  <a href="README.es.md"><img src="https://img.shields.io/badge/Lang-Español-orange?style=for-the-badge" alt="Español"></a>
</p>

**由 [Nous Research](https://nousresearch.com) 打造的自进化 AI 代理。** 这是唯一拥有内置学习循环的代理——它从经验中创建技能，在使用过程中不断优化，主动推动自己持久化知识，搜索自己过去的对话，并在多个会话间构建出越来越深入的关于你的用户画像。你可以在 5 美元的 VPS 上运行它，也可以在 GPU 集群上运行，或者使用空闲时几乎不产生费用的无服务器基础设施。它不绑定在你的笔记本上——当它在云端虚拟机工作时，你可以通过 Telegram 与它交谈。

使用任何你想要的模型——[Nous Portal](https://portal.nousresearch.com)、OpenRouter、OpenAI、你自己的端点，以及[更多其他](https://hermes-agent.nousresearch.com/docs/integrations/providers)。使用 `hermes model` 切换——无需代码更改，不绑定供应商。

<table>
<tr><td><b>真实的终端界面</b></td><td>完整的 TUI，支持多行编辑、斜杠命令自动补全、对话历史、中断与重定向，以及流式工具输出。</td></tr>
<tr><td><b>与你同在</b></td><td>Telegram、Discord、Slack、WhatsApp、Signal 和 CLI——全部通过单一网关进程运行。语音备忘录转录、跨平台对话连续性。</td></tr>
<tr><td><b>闭环学习</b></td><td>代理管理的记忆，带有定期推送提醒。完成复杂任务后自主创建技能。技能在使用过程中自我完善。FTS5 会话搜索配合 LLM 摘要实现跨会话回忆。<a href="https://github.com/plastic-labs/honcho">Honcho</a> 辩证用户建模。兼容 <a href="https://agentskills.io">agentskills.io</a> 开放标准。</td></tr>
<tr><td><b>定时自动化</b></td><td>内置 cron 调度器，可投递到任何平台。日报、夜间备份、周度审计——全部使用自然语言，无人值守运行。</td></tr>
<tr><td><b>委派与并行化</b></td><td>生成隔离的子代理进行并行工作流。编写通过 RPC 调用工具的 Python 脚本，将多步管道压缩为零上下文成本的轮次。</td></tr>
<tr><td><b>随处运行，不只是你的笔记本</b></td><td>六种终端后端——本地、Docker、SSH、Singularity、Modal 和 Daytona。Daytona 和 Modal 提供无服务器持久性——你的代理环境在空闲时休眠，按需唤醒，会话间几乎零成本。可在 5 美元的 VPS 或 GPU 集群上运行。</td></tr>
<tr><td><b>研究就绪</b></td><td>批量轨迹生成，轨迹压缩用于训练下一代工具调用模型。</td></tr>
</table>

---

## 快速安装

### Linux、macOS、WSL2、Termux

```bash
curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash
```

### Windows（原生，PowerShell）

> **注意：** 原生 Windows 无需 WSL 即可运行 Hermes——CLI、网关、TUI 和工具均可原生运行。如果你更喜欢使用 WSL2，上面的 Linux/macOS 一行命令同样适用。发现 Bug？请[提交 Issue](https://github.com/NousResearch/hermes-agent/issues)。

在 PowerShell 中运行：

```powershell
iex (irm https://hermes-agent.nousresearch.com/install.ps1)
```

安装程序处理一切：uv、Python 3.11、Node.js、ripgrep、ffmpeg，**以及一个便携式 Git Bash**（MinGit，解压到 `%LOCALAPPDATA%\hermes\git`——无需管理员权限，与任何系统 Git 安装完全隔离）。Hermes 使用此捆绑的 Git Bash 来运行 shell 命令。

如果你已经安装了 Git，安装程序会检测到并使用它。否则，只需约 45MB 的 MinGit 下载——它不会触及或干扰任何系统 Git。

> **Android / Termux：** 已验证的手动安装路径记录在 [Termux 指南](https://hermes-agent.nousresearch.com/docs/getting-started/termux) 中。在 Termux 上，Hermes 安装精选的 `.[termux]` 扩展，因为完整的 `.[all]` 扩展目前会引入不兼容 Android 的语音依赖。
>
> **Windows：** 原生 Windows 完全支持——上面的 PowerShell 一行命令安装所有内容。如果你更喜欢使用 WSL2，Linux 命令同样适用。原生 Windows 安装位于 `%LOCALAPPDATA%\hermes` 下；WSL2 安装与 Linux 一样位于 `~/.hermes` 下。

安装完成后：

```bash
source ~/.bashrc    # 重新加载 shell（或：source ~/.zshrc）
hermes              # 开始聊天！
```

### 故障排除

#### Windows Defender 或杀毒软件将 `uv.exe` 标记为恶意软件

如果你的杀毒软件（Bitdefender、Windows Defender 等）隔离了 Hermes `bin` 文件夹（`%LOCALAPPDATA%\hermes\bin\uv.exe`）中的 `uv.exe`，这是一个**误报**。该文件是 Astral 的 `uv`——Hermes 捆绑用于管理其 Python 环境的 Rust Python 包管理器。基于机器学习的杀毒软件引擎通常会标记未签名的、会下载和安装包的 Rust 二进制文件。

**验证你的副本是正版的：**

```powershell
# 如需要，安装 GitHub CLI
winget install --id GitHub.cli

# 登录 GitHub
gh auth login

# 运行验证
$uv = "$env:LOCALAPPDATA\hermes\bin\uv.exe"
$ver = (& $uv --version).Split(' ')[1]
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$zip = "$env:TEMP\uv.zip"
Invoke-WebRequest "https://github.com/astral-sh/uv/releases/download/$ver/uv-x86_64-pc-windows-msvc.zip" -OutFile $zip -UseBasicParsing
gh attestation verify $zip --repo astral-sh/uv
Expand-Archive $zip "$env:TEMP\uv_x" -Force
(Get-FileHash "$env:TEMP\uv_x\uv.exe").Hash -eq (Get-FileHash $uv).Hash
```

如果认证显示"Verification succeeded"且最后一行打印 `True`，则一切正常。

**将 Hermes 加入白名单：**
- **Windows Defender：** 以管理员身份运行 PowerShell → `Add-MpPreference -ExclusionPath "$env:LOCALAPPDATA\hermes\bin"`
- **Bitdefender：** 在 Bitdefender 控制台中添加例外（保护 > 防病毒 > 设置 > 管理例外）
- 将**文件夹**加入白名单，而非文件哈希——Hermes 更新 `uv` 时哈希会随版本变化

更多信息，请参阅上游 Astral 报告：[astral-sh/uv#13553](https://github.com/astral-sh/uv/issues/13553)、[astral-sh/uv#15011](https://github.com/astral-sh/uv/issues/15011)、[astral-sh/uv#10079](https://github.com/astral-sh/uv/issues/10079)。

---

## 快速入门

```bash
hermes              # 交互式 CLI — 开始对话
hermes model        # 选择你的 LLM 提供商和模型
hermes tools        # 配置启用的工具
hermes config set   # 设置单个配置值
hermes gateway      # 启动消息网关（Telegram、Discord 等）
hermes setup        # 运行完整设置向导（一次性配置所有内容）
hermes claw migrate # 从 OpenClaw 迁移（如果你来自 OpenClaw）
hermes update       # 更新到最新版本
hermes doctor       # 诊断任何问题
```

📖 **[完整文档 →](https://hermes-agent.nousresearch.com/docs/)**

---

## 跳过收集 API 密钥 — Nous Portal

Hermes 可以使用任何你想要的提供商——这一点不会改变。但如果你不想为模型、网页搜索、图像生成、TTS 和云浏览器分别收集五个 API 密钥，**[Nous Portal](https://portal.nousresearch.com)** 在一个订阅下涵盖了所有这些：

- **300+ 模型** — 使用 `/model <name>` 选择任意一个
- **工具网关** — 网页搜索（Firecrawl）、图像生成（FAL）、文本转语音（OpenAI）、云浏览器（Browser Use），全部通过你的订阅路由。无需额外账户。

全新安装只需一个命令：

```bash
hermes setup --portal
```

该命令通过 OAuth 让你登录，将 Nous 设为你的提供商，并开启工具网关。随时使用 `hermes portal info` 查看已连接的配置。完整详情参见[工具网关文档页面](https://hermes-agent.nousresearch.com/docs/user-guide/features/tool-gateway)。

你仍然可以随时为每个工具使用自己的密钥——网关是按后端配置的，不是全有或全无。

---

## CLI 与消息平台快速对照

Hermes 有两个入口点：使用 `hermes` 启动终端 UI，或运行网关并从 Telegram、Discord、Slack、WhatsApp、Signal 或 Email 与之交谈。进入对话后，许多斜杠命令在两个界面中共享。

| 操作                         | CLI                                           | 消息平台                                                                        |
| ------------------------------ | --------------------------------------------- | -------------------------------------------------------------------------------- |
| 开始聊天                       | `hermes`                                      | 运行 `hermes gateway setup` + `hermes gateway start`，然后向机器人发送消息       |
| 开始新对话                     | `/new` 或 `/reset`                            | `/new` 或 `/reset`                                                               |
| 切换模型                       | `/model [provider:model]`                     | `/model [provider:model]`                                                        |
| 设置人格                       | `/personality [name]`                         | `/personality [name]`                                                            |
| 重试或撤销上一轮               | `/retry`、`/undo`                             | `/retry`、`/undo`                                                                |
| 压缩上下文 / 检查使用量        | `/compress`、`/usage`、`/insights [--days N]` | `/compress`、`/usage`、`/insights [days]`                                        |
| 浏览技能                       | `/skills` 或 `/<skill-name>`                  | `/<skill-name>`                                                                  |
| 中断当前工作                   | `Ctrl+C` 或发送新消息                         | `/stop` 或发送新消息                                                             |
| 平台特定状态                   | `/platforms`                                  | `/status`、`/sethome`                                                            |

完整命令列表参见 [CLI 指南](https://hermes-agent.nousresearch.com/docs/user-guide/cli) 和 [消息网关指南](https://hermes-agent.nousresearch.com/docs/user-guide/messaging)。

---

## 文档

所有文档位于 **[hermes-agent.nousresearch.com/docs](https://hermes-agent.nousresearch.com/docs/)**：

| 章节                                                                                             | 涵盖内容                                             |
| --------------------------------------------------------------------------------------------------- | ---------------------------------------------------------- |
| [快速入门](https://hermes-agent.nousresearch.com/docs/getting-started/quickstart)                 | 安装 → 设置 → 2 分钟内完成首次对话           |
| [CLI 使用](https://hermes-agent.nousresearch.com/docs/user-guide/cli)                              | 命令、快捷键、人格、会话             |
| [配置](https://hermes-agent.nousresearch.com/docs/user-guide/configuration)                | 配置文件、提供商、模型、所有选项                |
| [消息网关](https://hermes-agent.nousresearch.com/docs/user-guide/messaging)                | Telegram、Discord、Slack、WhatsApp、Signal、Home Assistant |
| [安全](https://hermes-agent.nousresearch.com/docs/user-guide/security)                          | 命令审批、DM 配对、容器隔离          |
| [工具与工具集](https://hermes-agent.nousresearch.com/docs/user-guide/features/tools)            | 40+ 工具、工具集系统、终端后端               |
| [技能系统](https://hermes-agent.nousresearch.com/docs/user-guide/features/skills)              | 程序性记忆、技能中心、创建技能             |
| [记忆](https://hermes-agent.nousresearch.com/docs/user-guide/features/memory)                     | 持久记忆、用户画像、最佳实践           |
| [MCP 集成](https://hermes-agent.nousresearch.com/docs/user-guide/features/mcp)               | 连接任意 MCP 服务器以扩展能力           |
| [Cron 调度](https://hermes-agent.nousresearch.com/docs/user-guide/features/cron)              | 定时任务与平台投递                     |
| [上下文文件](https://hermes-agent.nousresearch.com/docs/user-guide/features/context-files)       | 影响每次对话的项目上下文             |
| [架构](https://hermes-agent.nousresearch.com/docs/developer-guide/architecture)             | 项目结构、代理循环、关键类                 |
| [贡献指南](https://hermes-agent.nousresearch.com/docs/developer-guide/contributing)             | 开发环境、PR 流程、代码风格                  |
| [CLI 参考](https://hermes-agent.nousresearch.com/docs/reference/cli-commands)                  | 所有命令和标志                                     |
| [环境变量](https://hermes-agent.nousresearch.com/docs/reference/environment-variables) | 完整环境变量参考                                 |

---

## 从 OpenClaw 迁移

如果你来自 OpenClaw，Hermes 可以自动导入你的设置、记忆、技能和 API 密钥。

**首次设置时：** 设置向导（`hermes setup`）会自动检测 `~/.openclaw` 并在配置开始前提供迁移选项。

**安装后随时可用：**

```bash
hermes claw migrate              # 交互式迁移（完整预设）
hermes claw migrate --dry-run    # 预览将要迁移的内容
hermes claw migrate --preset user-data   # 不迁移密钥
hermes claw migrate --overwrite  # 覆盖现有冲突
```

将导入的内容：

- **SOUL.md** — 人格文件
- **记忆** — MEMORY.md 和 USER.md 条目
- **技能** — 用户创建的技能 → `~/.hermes/skills/openclaw-imports/`
- **命令白名单** — 审批模式
- **消息设置** — 平台配置、允许的用户、工作目录
- **API 密钥** — 白名单密钥（Telegram、OpenRouter、OpenAI、Anthropic、ElevenLabs）
- **TTS 资产** — 工作区音频文件
- **工作区指令** — AGENTS.md（使用 `--workspace-target`）

使用 `hermes claw migrate --help` 查看所有选项，或使用 `openclaw-migration` 技能进行带有干运行预览的交互式代理引导迁移。

---

## 贡献

我们欢迎贡献！参见[贡献指南](https://hermes-agent.nousresearch.com/docs/developer-guide/contributing)了解开发环境、代码风格和 PR 流程。

贡献者快速入门——使用标准安装程序，然后在其创建的完整 git 签出目录中工作，位于 `$HERMES_HOME/hermes-agent`（通常是 `~/.hermes/hermes-agent`）。这与 `hermes update`、托管 venv、惰性依赖、网关和文档工具使用的布局匹配。

```bash
curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash
cd "${HERMES_HOME:-$HOME/.hermes}/hermes-agent"
uv pip install -e ".[all,dev]"
scripts/run_tests.sh
```

手动克隆回退方式（用于你故意不想要托管安装布局的一次性克隆/CI）：

在克隆的源码树外部创建 venv——代理操作所在目录内的 venv 可能被代理对其自身签出运行的相对路径命令擦除，从而在会话中途破坏正在运行的运行时。

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
uv venv ~/.hermes/venvs/hermes-dev --python 3.11
source ~/.hermes/venvs/hermes-dev/bin/activate
uv pip install -e ".[all,dev]"
scripts/run_tests.sh
```

---

## 社区

- 💬 [Discord](https://discord.gg/NousResearch)
- 📚 [技能中心](https://agentskills.io)
- 🐛 [Issues](https://github.com/NousResearch/hermes-agent/issues)
- 🔌 [computer-use-linux](https://github.com/avifenesh/computer-use-linux) — 适用于 Hermes 和其他 MCP 主机的 Linux 桌面控制 MCP 服务器，支持 AT-SPI 无障碍树、Wayland/X11 输入、截图和合成器窗口定位。
- 🔌 [HermesClaw](https://github.com/AaronWong1999/hermesclaw) — 社区微信桥接：在同一微信账号上同时运行 Hermes Agent 和 OpenClaw。

---

## 许可证

MIT — 参见 [LICENSE](LICENSE)。

由 [Nous Research](https://nousresearch.com) 构建。
