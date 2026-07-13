# Hermes Agent - 开发指南

面向 AI 编程助手和开发者的 Hermes-Agent 代码库开发说明。

**永远不要放弃正确的解决方案。**

## Hermes 是什么

Hermes 是一个个人 AI 代理，它在 CLI、消息网关（Telegram、Discord、Slack 以及约 20 个其他平台）、TUI 和 Electron 桌面应用中运行相同的代理核心。它支持跨会话学习（记忆 + 技能）、委派子代理、运行定时任务，并能驱动真实的终端和浏览器。它的扩展主要通过**插件和技能**实现，而非扩大核心。

以下两个特性几乎影响了每一个设计决策，也是审查任何变更的视角：

- **每次对话的提示缓存是神圣不可侵犯的。** 一个长期对话在每一轮都会重用已缓存的前缀。任何在对话中途修改历史上下文、切换工具集或重建系统提示的操作，都会使该缓存失效，使用户成本翻倍。我们不允许这样做（唯一的例外是上下文压缩）。
- **核心是一个窄腰；能力位于边缘。** 我们添加的每一个模型工具都会在每次 API 调用中发送，因此新增*核心*工具的门槛很高。大多数新能力应该以 CLI 命令 + 技能、服务门控工具或插件的形式出现——而不是作为核心暴露面。

## 贡献准则 — 我们想要什么 / 我们不想要什么

这是项目的意图层。有两种使用方式：

1. **对于人和你自己的日常工作** — 什么会被合并、什么会被拒绝，确保贡献瞄准目标。
2. **对于自动化审查（分类清扫器）** — 关于何时可以基于三个允许的理由（`implemented_on_main`、`cannot_reproduce`、`incoherent`）安全关闭 PR 的指导，以及同样重要的，**什么时候不应关闭** PR。基于品味的"我们不想要这个 / 超出范围"的关闭决定**不是**自动化决策——这些留给人工维护者。清扫器在这里的职责是识别设计意图并*避免错误地关闭合法贡献*，而不是自行做出"不予实现"的判断。

正确把握平衡：Hermes 发布了**很多**内容——大多数合并都是针对实际报告的行为的 Bug 修复，产品暴露面（平台、渠道、提供商、模型、桌面/TUI 功能）在积极地、有目的地扩展。以下约束只针对**核心代理 + 模型工具模式**，这是每增加一项都会在每次 API 调用中付费的地方。"最小占用"管控的是*能力如何接入核心*，而不是产品是否可以增长。我们在边缘是扩张的，在腰部是保守的。

### 我们想要的

- **真正修复 Bug。** 大多数落地的是针对实际报告症状的 `fix(...)`。一个好的修复要在当前 `main` 分支上复现该症状，指出具体出现的代码行，并修复整个 Bug 类别——包括相关的调用路径——而不仅仅是报告者触发的那一处。
- **在边缘扩展覆盖范围。** 新的平台适配器、渠道、提供商、模型以及桌面/TUI/面板功能都是受欢迎的，并且经常落地，包括大型的功能（一个新的消息渠道、一个会话容量功能、一个 Windows PTY 桥接）。产品广度是一个目标，而不是占用率问题——只要它与现有的 setup/config UX（`hermes tools`、`hermes setup`、自动安装）良好集成，而不是仅仅粗暴地添加一个环境变量。
- **将神级文件重构为清晰的模块。** 从 `cli.py` / `run_agent.py` / `gateway/run.py` 中提取数千行的代码块到专注的混入或模块是受欢迎的工作，即使差异巨大且是机械性的（大型 `+N/-N` 重构经常被合并）。"每一行都要追溯到请求"的测试适用于*功能*PR；声明式重构的请求本身就是提取。
- **保持核心狭窄。** 新增*模型工具*是昂贵的例外——每个工具都会在每次 API 调用中发送。按以下顺序优先选择：扩展现有代码 → CLI 命令 + 技能 → 服务门控工具（`check_fn`）→ 插件 → 目录中的 MCP 服务器 → 新的核心工具（最后手段）。参见"占用梯度"。
- **扩展，而非重复。** 在添加模块/管理器/钩子之前，检查现有基础设施是否已经覆盖了该用例。当多个 PR 集成相同的*类别*时，设计一个共享接口而不是逐个合并（参见占用梯度下的 ABC + 编排器说明）。
- **行为契约而非快照。** 测试应该断言两段数据必须如何关联（不变量），而不是冻结当前值（模型列表、配置版本字面量、枚举计数）。参见"不要写变更检测测试"。
- **E2E 验证，而不仅仅是单元模拟通过。** 对于任何涉及解析链、配置传播、安全边界、远程后端或文件/网络 I/O 的内容，使用真实导入对临时 `HERMES_HOME` 执行真实路径测试。模拟会隐藏集成 Bug。
- **缓存安全、交替安全和不变安全。** 保持提示缓存、严格的消息角色交替（绝不允许连续两条相同角色的消息；绝不允许在循环中注入合成用户消息）以及在对话生命周期中字节级稳定的系统提示。
- **保留贡献者归属。** 通过 cherry-pick（rebase-merge）抢救外部工作，以便作者信息保留在 git 历史中；当可以在现有基础上构建时，不要从头重新实现。

### 我们不想要的（即使构建得很好的也会被拒绝）

- **投机性基础设施。** 没有具体使用者的钩子、回调或扩展点。添加钩子很容易；在有插件依赖它之后移除就很难了。如果贡献者有真实的、已声明的用例，即使使用者是单独发布的，钩子也不算是投机性的。
- **为非密钥配置新增 `HERMES_*` 环境变量。** `.env` 仅用于密钥（API 密钥、令牌、密码）。所有行为设置——超时、阈值、功能标志、显示偏好——都在 `config.yaml` 中。如果机制需要内部环境变量进行桥接，可以桥接，但面向用户的文档应指向 `config.yaml`。拒绝那些告诉用户"在你的 .env 中设置 X"的 PR，除非 X 是一个凭据。
- **当终端 + 文件已经能做或者一个技能就能做到时，新增核心工具。** 如果唯一的障碍是远程后端上的文件可见性，修复挂载问题，而不是工具集。
- **在教学工具上添加偷懒阅读的逃生口。** 不要在代理必须完整阅读的工具上添加 `offset`/`limit` 分页（技能、提示、剧本）。模型会只读第 1 页而跳过其余部分。
- **"修复"破坏了它所保护的功能。** 一个扼杀功能目的的缓解措施是错误的缓解措施。在限制行为之前，阅读原始提交的意图（`git log -p -S`）；找到一个保留功能的修复方案。
- **没有 opt-in 门控的外发遥测 / 使用归因。** 在存在通用面向用户的 opt-in（配置门 + 设置提示 + `hermes tools` 切换）之前，不允许新的分析、第三方标识符标签或归因标签。加上标签暂存，不要合并。
- **变更检测测试、对话中途破坏缓存、没有 E2E 证明的废弃代码接入、以及触及核心文件的插件。** 插件存在于自己的目录中，并在我们提供的 ABC/钩子内工作；如果插件需要更多，扩展通用的插件接口，不要为核心做特殊处理。
- **集成到核心树中的第三方产品 / 其他人的项目。** 可观测性后端、供应商 SaaS 集成、分析仪表板以及类似的"别人家的产品"插件不应放入此仓库的 `plugins/` 目录下。这些东西会给我们带来持续的维护负担，要求我们在快速迭代的核心上保持它们的正常运行，而这后端不是我们自己的。将它们作为**独立插件仓库**发布，用户安装到 `~/.hermes/plugins/`（或通过 pip 入口点），并在 Nous Research Discord（`#plugins-skills-and-skins`）中推广。这是耦合和维护决策，不是质量门槛——插件可以非常出色，但仍然被关闭。向树中添加此类目录的 PR 将被关闭，并附上将其发布为独立仓库的指引。

### 在称之为 Bug 之前——验证前提（以及何时不要关闭）

写得好的 PR 被关闭的最常见原因不是代码质量——而是该变更建立在**错误的前提**之上，或者将**有意设计当作了缺陷**。这些模式适用于两种情况：它们告诉人工审查者需要审查什么，也告诉自动化清扫器什么时候 PR 不应被作为 `implemented_on_main` / `cannot_reproduce` 安全关闭（拿不准的时候，留给人工处理）。它们来自真实的关闭案例。

- **"这是有意的设计，不是缺陷。"** 一个看起来像疏忽的限制往往是故意的。在"修复"缺失的链接或限制之前，先问自己隔离本身是否就是设计。示例：配置文件是有意设计的独立孤岛——一个添加从默认配置文件继承实时配置的 PR 被关闭了，因为耦合配置文件正是设计所要防止的（复制创建时的 `--clone` 路径已经覆盖了合法的"从我的默认开始"场景）。在假设某些东西不完整之前，先阅读原始提交的意图（`git log -p -S "<symbol>"`）。
- **"前提不成立——与实际 X 的运作方式不符。"** PR 的理由经常建立在对现有机制的错误心智模型之上。在接受理由之前，追踪真实的代码/运行时。两个真实关闭案例：一个速率限制"在冷却期间重新探测"的 PR（断路器仅在*确认账户桶为空*时才触发，所以重新探测只是在反复锤击我们已经证明为空的桶）；一个使用量累加修复，其新分支**在运行时永远不会执行**，因为更早的守卫已经移除了它所依赖的状态。如果你不能精确指出 Bug 表现的具体代码行，并展示修复改变了该行的行为，你就没有验证前提。
- **"这个修复是错的——缺失/省略是故意的。"** 添加看起来明显的缺失部分可能会破坏该省略所保护的东西。示例：恢复"缺失"的 `__init__.py` 文件使测试树可以作为点号包导入，从而遮蔽了真正的插件，在导入时删除了它的 `register()`。缺失本身是承重的。
- **"越界了 / 复活了我们已放弃的方案。"** 超出已达成共识基础的 scope creep，或者复活维护者有意关闭的方向，即使代码能正常工作也会被拒绝。将变更保持在已达成共识的狭窄部分；将其他部分作为聚焦的后续跟进提供。

核心主线：**在编写或合并修复之前，先对照代码库验证声明和意图。** 在当前 `main` 上的确认复现加上行级别的修复作用点说明，比听起来合理的理由更有说服力。当对意图有疑问时，问一问比发布一个与设计冲突的修复更划算。

### 占用梯度（新能力决策）

每一级都比上一级增加了更多的永久暴露面。选择正确解决问题的最高（最小占用）级别：

1. **扩展现有代码**——该能力是现有功能的变体。零新增暴露面。
2. **CLI 命令 + 技能**——管理可由 shell 命令表达的配置/状态/基础设施。代理在技能引导下运行 `hermes <subcommand>`。零模型工具占用。订阅、定时任务、服务设置的默认选择。示例：`hermes webhook`、`hermes cron`、`hermes tools`。
3. **服务门控工具（`check_fn`）**——需要结构化参数/返回值，且仅在配置了先决条件时出现。否则零占用。示例：Home Assistant 工具（由令牌门控）、内存提供者工具。
4. **插件**——不包含在核心中的第三方/利基/用户特定能力。位于 `~/.hermes/plugins/` 或 pip 包中，在运行时发现。
5. **MCP 服务器（在目录中）**——如果能力确实需要是一个工具（代理调用的结构化 I/O）但不是核心基础，优先构建为 MCP 服务器并添加到 MCP 目录，而不是扩大核心工具集。代理通过内置 MCP 客户端连接它；零永久核心模式占用，且可被任何 MCP 主机复用。
6. **新的核心工具**——仅在能力是基础的、对几乎所有用户广泛有用、且无法通过终端 + 文件（或 MCP 服务器）实现时使用。正确核心工具的示例：terminal、read_file、web_search、browser_navigate。

当 3 个以上开放 PR 尝试集成同一*类别*的内容时（内存后端、提供商、通知器），不要逐个合并——设计一个 ABC + 编排器，将现有内置实现包装为第一个提供者，并将竞争的 PR 转为基于该接口的插件。

## 开发环境

```bash
# 优先使用 .venv；如果你的代码签出中是 venv，则回退到 venv。
source .venv/bin/activate   # 或者: source venv/bin/activate
```

`scripts/run_tests.sh` 首先探测 `.venv`，然后 `venv`，最后 `$HOME/.hermes/hermes-agent/venv`（用于与主签出共享 venv 的工作树）。

## 项目结构

文件数量不断变化——不要将以下树视为详尽无遗的。规范来源是文件系统。注释标注了你实际会编辑的关键入口点。

```
hermes-agent/
├── run_agent.py          # AIAgent 类 — 核心对话循环（约 12k 行）
├── model_tools.py        # 工具编排、discover_builtin_tools()、handle_function_call()
├── toolsets.py           # 工具集定义、_HERMES_CORE_TOOLS 列表
├── cli.py                # HermesCLI 类 — 交互式 CLI 编排器（约 11k 行）
├── hermes_state.py       # SessionDB — SQLite 会话存储（FTS5 搜索）
├── hermes_constants.py   # get_hermes_home()、display_hermes_home() — 配置文件感知路径
├── hermes_logging.py     # setup_logging() — agent.log / errors.log / gateway.log（配置文件感知）
├── batch_runner.py       # 并行批处理
├── agent/                # 代理内部（提供商适配器、记忆、缓存、压缩等）
├── hermes_cli/           # CLI 子命令、设置向导、插件加载器、皮肤引擎
├── tools/                # 工具实现 — 通过 tools/registry.py 自动发现
│   └── environments/     # 终端后端（local、docker、ssh、modal、daytona、singularity）
├── gateway/              # 消息网关 — run.py + session.py + platforms/
│   ├── platforms/        # 每个平台的适配器（telegram、discord、slack、whatsapp、
│   │                     #   homeassistant、signal、matrix、mattermost、email、sms、
│   │                     #   dingtalk、wecom、weixin、feishu、qqbot、bluebubbles、
│   │                     #   yuanbao、webhook、api_server 等）。参见 ADDING_A_PLATFORM.md。
│   └── builtin_hooks/    # 始终注册的网关钩子扩展点（尚未搭载任何内容）
├── plugins/              # 插件系统（参见下方"插件"章节）
│   ├── memory/           # 记忆提供者插件（honcho、mem0、supermemory 等）
│   ├── context_engine/   # 上下文引擎插件
│   ├── model-providers/  # 推理后端插件（openrouter、anthropic、gmi 等）
│   ├── kanban/           # 多代理面板调度器 + 工作器插件
│   ├── hermes-achievements/  # 游戏化成就追踪
│   ├── observability/    # 指标/追踪/日志插件
│   ├── image_gen/        # 图像生成提供者
│   └── <others>/         # disk-cleanup、google_meet、platforms、spotify、
│                         #   strike-freedom-cockpit 等
├── optional-skills/      # 已发布但默认不激活的重量级/利基技能
├── skills/               # 仓库附带的内置技能
├── ui-tui/               # Ink（React）终端 UI — `hermes --tui`
│   └── src/              # entry.tsx、app.tsx、gatewayClient.ts + app/components/hooks/lib
├── tui_gateway/          # 用于 TUI 的 Python JSON-RPC 后端
├── acp_adapter/          # ACP 服务器（VS Code / Zed / JetBrains 集成）
├── cron/                 # 调度器 — jobs.py、scheduler.py
├── scripts/              # run_tests.sh、release.py、辅助脚本
├── website/              # Docusaurus 文档站点
└── tests/                # Pytest 测试套件（截至 2026 年 5 月，约 900 个文件中约 17k 个测试）
```

**用户配置：** `~/.hermes/config.yaml`（设置）、`~/.hermes/.env`（仅 API 密钥）。
**日志：** `~/.hermes/logs/` — `agent.log`（INFO+）、`errors.log`（WARNING+），运行网关时的 `gateway.log`。通过 `get_hermes_home()` 实现配置文件感知。
使用 `hermes logs [--follow] [--level ...] [--session ...]` 浏览。

## TypeScript 风格

适用于 Hermes 中的所有 TypeScript：桌面、TUI、网站以及未来的 TS 包。

- 当状态是共享的、被复用的或被远处 UI 读取时，优先使用小型 nanostore 而非组件状态。
- 让每个功能拥有自己的原子。聊天状态靠近聊天，shell 状态靠近 shell，共享状态在 `src/store`。
- 从原子渲染的组件应使用 `useStore`。非渲染操作应使用 `$atom.get()` 读取。
- 当子组件可以直接订阅原子时，不要通过三个组件传递状态。
- 将持久化放在拥有它的原子旁边。
- 保持路由根尽量薄。它们组合路由和外壳；不应成为控制器。
- 禁止单块钩子。一个钩子应该只负责一个狭窄的工作。
- 优先使用并列的动作模块而非隐藏的神级钩子。
- 如果回调是纯副作用，使用简洁的 void 形式：`onState={st => void setGatewayState(st)}`。
- 异步 UI 处理程序应使意图明确：`onClick={() => void save()}`。
- 公共 props 和共享对象形状优先使用接口。避免使用 `type X = { ... }` 定义对象 props。
- 扩展 React 原语以定义 props：`React.ComponentProps<'button'>`、`React.ComponentProps<typeof Dialog>`、`Omit<...>`、`Pick<...>`。
- 在映射 id、路由或视图时，表格驱动优于条件阶梯。
- `src/app` 拥有路由、页面和特定页面的组件。
- `src/store` 拥有共享原子。
- `src/lib` 拥有共享纯工具函数。

## 文件依赖链

```
tools/registry.py  （无依赖 — 由所有工具文件导入）
       ↑
tools/*.py  （每个在导入时调用 registry.register()）
       ↑
model_tools.py  （导入 tools/registry + 触发工具发现）
       ↑
run_agent.py、cli.py、batch_runner.py、environments/
```

---

## AIAgent 类（run_agent.py）

真正的 `AIAgent.__init__` 接受约 60 个参数（凭据、路由、回调、会话上下文、预算、凭据池等）。下面的签名是你通常会接触到的最小子集——完整列表请阅读 `run_agent.py`。

```python
class AIAgent:
    def __init__(self,
        base_url: str = None,
        api_key: str = None,
        provider: str = None,
        api_mode: str = None,              # "chat_completions" | "codex_responses" | ...
        model: str = "",                   # 空 → 稍后从 config/provider 解析
        max_iterations: int = 90,          # 工具调用轮数（与子代理共享）
        enabled_toolsets: list = None,
        disabled_toolsets: list = None,
        quiet_mode: bool = False,
        save_trajectories: bool = False,
        platform: str = None,              # "cli"、"telegram" 等
        session_id: str = None,
        skip_context_files: bool = False,
        skip_memory: bool = False,
        credential_pool=None,
        # ... 加上回调、线程/用户/聊天 ID、iteration_budget、fallback_model、
        # checkpoints 配置、prefill_messages、service_tier、reasoning_config 等
    ): ...

    def chat(self, message: str) -> str:
        """简单接口 — 返回最终响应字符串。"""

    def run_conversation(self, user_message: str, system_message: str = None,
                         conversation_history: list = None, task_id: str = None) -> dict:
        """完整接口 — 返回包含 final_response + messages 的 dict。"""
```

### 代理循环

核心循环位于 `run_conversation()` 内部——完全同步，带有中断检查、预算跟踪和一轮宽限调用：

```python
while (api_call_count < self.max_iterations and self.iteration_budget.remaining > 0) \
        or self._budget_grace_call:
    if self._interrupt_requested: break
    response = client.chat.completions.create(model=model, messages=messages, tools=tool_schemas)
    if response.tool_calls:
        for tool_call in response.tool_calls:
            result = handle_function_call(tool_call.name, tool_call.args, task_id)
            messages.append(tool_result_message(result))
        api_call_count += 1
    else:
        return response.content
```

消息遵循 OpenAI 格式：`{"role": "system/user/assistant/tool", ...}`。
推理内容存储在 `assistant_msg["reasoning"]` 中。

---

## CLI 架构（cli.py）

- **Rich** 用于横幅/面板，**prompt_toolkit** 用于带自动补全的输入
- **KawaiiSpinner**（`agent/display.py`）— API 调用期间的动画表情，`┊` 工具结果的活动反馈
- `load_cli_config()` 在 cli.py 中合并硬编码默认值 + 用户配置 YAML
- **皮肤引擎**（`hermes_cli/skin_engine.py`）— 数据驱动的 CLI 主题；在启动时从 `display.skin` 配置键初始化；皮肤可自定义横幅颜色、旋转器表情/动词/翅膀、工具前缀、响应框、品牌文本
- `process_command()` 是 `HermesCLI` 上的一个方法——通过 `resolve_command()` 从中央注册表解析的规范命令名进行分发
- 技能斜杠命令：`agent/skill_commands.py` 扫描 `~/.hermes/skills/`，作为**用户消息**（而非系统提示）注入以保持提示缓存

### 斜杠命令注册表（`hermes_cli/commands.py`）

所有斜杠命令在中央 `COMMAND_REGISTRY` 列表中以 `CommandDef` 对象定义。每个下游使用者都自动从此注册表派生：

- **CLI** — `process_command()` 通过 `resolve_command()` 解析别名，按规范名称分发
- **网关** — `GATEWAY_KNOWN_COMMANDS` frozenset 用于钩子发射，`resolve_command()` 用于分发
- **网关帮助** — `gateway_help_lines()` 生成 `/help` 输出
- **Telegram** — `telegram_bot_commands()` 生成 BotCommand 菜单
- **Slack** — `slack_subcommand_map()` 生成 `/hermes` 子命令路由
- **自动补全** — `COMMANDS` 平铺字典提供给 `SlashCommandCompleter`
- **CLI 帮助** — `COMMANDS_BY_CATEGORY` 字典提供给 `show_help()`

### 添加斜杠命令

1. 在 `hermes_cli/commands.py` 的 `COMMAND_REGISTRY` 中添加 `CommandDef` 条目：
```python
CommandDef("mycommand", "功能描述", "Session",
           aliases=("mc",), args_hint="[arg]"),
```
2. 在 `cli.py` 的 `HermesCLI.process_command()` 中添加处理程序：
```python
elif canonical == "mycommand":
    self._handle_mycommand(cmd_original)
```
3. 如果该命令在网关中可用，在 `gateway/run.py` 中添加处理程序：
```python
if canonical == "mycommand":
    return await self._handle_mycommand(event)
```
4. 对于持久设置，使用 `cli.py` 中的 `save_config_value()`

**CommandDef 字段：**
- `name` — 无斜杠的规范名称（如 `"background"`）
- `description` — 人类可读的描述
- `category` — 以下之一：`"Session"`、`"Configuration"`、`"Tools & Skills"`、`"Info"`、`"Exit"`
- `aliases` — 备选名称元组（如 `("bg",)`）
- `args_hint` — 帮助中显示的参数占位符（如 `"<prompt>"`、`"[name]"`）
- `cli_only` — 仅在交互式 CLI 中可用
- `gateway_only` — 仅在消息平台中可用
- `gateway_config_gate` — 配置点路径（如 `"display.tool_progress_command"`）；当在 `cli_only` 命令上设置且配置值为真值时，该命令在网关中也变为可用。`GATEWAY_KNOWN_COMMANDS` 总是包含配置门控命令以便网关可以分发它们；帮助/菜单仅在门打开时显示。

**添加别名**只需要在现有 `CommandDef` 的 `aliases` 元组中添加。无需其他文件更改——分发、帮助文本、Telegram 菜单、Slack 映射和自动补全都会自动更新。

---

## TUI 架构（ui-tui + tui_gateway）

TUI 是经典（prompt_toolkit）CLI 的完全替代品，通过 `hermes --tui` 或 `HERMES_TUI=1` 激活。

### 进程模型

```
hermes --tui
  └─ Node (Ink)  ──stdio JSON-RPC──  Python (tui_gateway)
       │                                  └─ AIAgent + tools + sessions
       └─ 渲染文本记录、编辑器、提示、活动
```

TypeScript 拥有屏幕。Python 拥有会话、工具、模型调用和斜杠命令逻辑。

### 传输

基于 stdio 的换行分隔 JSON-RPC。Ink 发送请求，Python 发送事件。参见 `tui_gateway/server.py` 获取完整的方法/事件目录。

### 关键界面

| 界面 | Ink 组件 | 网关方法 |
|---------|---------------|----------------|
| 聊天流式传输 | `app.tsx` + `messageLine.tsx` | `prompt.submit` → `message.delta/complete` |
| 工具活动 | `thinking.tsx` | `tool.start/progress/complete` |
| 审批 | `prompts.tsx` | `approval.respond` ← `approval.request` |
| 澄清/sudo/密钥 | `prompts.tsx`、`maskedPrompt.tsx` | `clarify/sudo/secret.respond` |
| 会话选择器 | `sessionPicker.tsx` | `session.list/resume` |
| 斜杠命令 | 本地处理程序 + 回退 | `slash.exec` → `_SlashWorker`、`command.dispatch` |
| 补全 | `useCompletion` 钩子 | `complete.slash`、`complete.path` |
| 主题 | `theme.ts` + `branding.tsx` | `gateway.ready` 带皮肤数据 |

### 斜杠命令流程

1. 内置客户端命令（`/help`、`/quit`、`/clear`、`/resume`、`/copy`、`/paste` 等）在 `app.tsx` 本地处理
2. 其他所有内容 → `slash.exec`（在持久 `_SlashWorker` 子进程中运行）→ `command.dispatch` 回退

### 开发命令

```bash
cd ui-tui
npm install       # 首次
npm run dev       # 监听模式（重新构建 hermes-ink + tsx --watch）
npm start         # 生产
npm run build     # 完整构建（hermes-ink + tsc）
npm run typecheck # 仅类型检查（tsc --noEmit）
npm run lint      # eslint
npm run fmt       # prettier
npm test          # vitest
```

### 仪表板中的 TUI（`hermes dashboard` → `/chat`）

仪表板嵌入了真正的 `hermes --tui`——**不是**重写。参见 `hermes_cli/pty_bridge.py` + `hermes_cli/web_server.py` 中的 `@app.websocket("/api/pty")` 端点。

- 浏览器加载 `web/src/pages/ChatPage.tsx`，它在 xterm.js 的 `Terminal` 上挂载 WebGL 渲染器、`@xterm/addon-fit` 用于容器驱动的尺寸调整，以及 `@xterm/addon-unicode11` 用于现代宽字符宽度。
- `/api/pty?token=…` 升级为 WebSocket；认证使用与 REST 相同的临时 `_SESSION_TOKEN`，通过查询参数（浏览器无法在 WS 升级上设置 `Authorization`）。
- 服务器通过 `ptyprocess`（POSIX PTY——WSL 可行，原生 Windows 不可行）生成 `hermes --tui` 会生成的任何东西。
- 帧：每个方向的原始 PTY 字节；调整大小通过 `\x1b[RESIZE:<cols>;<rows>]`，在服务器端拦截并使用 `TIOCSWINSZ` 应用。

**不要在 React 中重新实现主要的聊天体验。** 主要的文本记录、编辑器/输入流（包括斜杠命令行为）以及 PTY 支持的终端属于嵌入的 `hermes --tui`——你在 Ink 中添加的任何新内容都会自动显示在仪表板中。如果你发现自己在为仪表板重建文本记录或编辑器，请停下来，改为扩展 Ink。

**TUI 周围的结构化 React UI 在不作为第二个聊天界面时是允许的。** 侧边栏小部件、检查器、摘要、状态面板和类似的支撑视图（如 `ChatSidebar`、`ModelPickerDialog`、`ToolCall`）是没问题的，只要它们补充嵌入的 TUI 而不是替换文本记录/编辑器/终端。保持它们的状态独立于 PTY 子进程的会话，并以非破坏性方式暴露它们的故障，使终端面板不受影响地继续工作。

### Electron 桌面聊天应用（`apps/desktop/`）

一个**与经典 CLI 和仪表板嵌入式 TUI 均不同**的聊天界面。它是一个 Electron + React + nanostore 渲染器（`@assistant-ui/react`），通过 JSON-RPC（`requestGateway(method, params)`）与 `tui_gateway` 后端通信。WebSocket/JSON-RPC 传输位于框架无关的 `apps/shared` 包中（`@hermes/shared` — `JsonRpcGatewayClient` + WS URL 帮助函数），Web 仪表板（`web/`）也使用它；**桌面版对仪表板前端没有构建/运行时依赖**——它生成一个无头 `hermes serve` 后端服务器（`dashboard` 服务的同一个网关，完全去掉浏览器 UI：`serve` 设置 `headless_backend=True`，所以 `cmd_dashboard` 跳过 `_build_web_ui` 并导出 `HERMES_SERVE_HEADLESS=1`，`mount_spa()` 即使存在零散的 `web_dist/` 也会禁用 SPA——只有 JSON-RPC/WS/API 暴露面可达）。`dashboard` 和 `serve` 共享 `cmd_dashboard`/`start_server` 但它们是独立的暴露面——任何一个都不会启动另一个。唯一的例外是一个向后兼容的*回退*：`serve` 较新，因此桌面生成（`electron/backend-command.cjs` + `main.cjs` 中的 `backendSupportsServe()`）检测已解析的运行时是否注册了 `serve`，仅当没有时（较旧的托管安装/应用尚未更新的 PATH `hermes`），才将 argv 重写为旧版 `dashboard --no-open`。没有这个，新应用对未经升级的运行时会在未知子命令上崩溃，使每个中等升级的用户都无法使用。它**不**嵌入 `hermes --tui`——它有自己的编辑器、文本记录和斜杠命令管道。将桌面 Bug 路由到 `hermes-desktop-app-work` 技能，而不是 `hermes-dashboard-work`。

**桌面应用中的斜杠命令在客户端进行策划，然后分发到后端。** 管道如下：

- **后端已经提供了一切。** `tui_gateway/server.py` 的 `commands.catalog`（空查询列表）和 `complete.slash`（已输入查询的补全）都包括内置命令、用户 `quick_commands` 和技能派生命令（`scan_skill_commands()` / `get_skill_commands()`）。桌面应用不需要新的 RPC 来看到技能。
- **渲染器通过 `apps/desktop/src/lib/desktop-slash-commands.ts` 进行策划。** 这是关键的承重文件。它包含 `DESKTOP_COMMANDS`（调色板中显示的约 19 个内置命令）加上阻止列表，用于不应在桌面弹出窗口中出现的仅终端/仅消息/选择器拥有/设置拥有/高级命令。
  - `isDesktopSlashCommand(name)` — 控制**执行**。对内置命令和任何非内置命令（技能/快速命令）返回 true，因此输入的命令可以运行。
  - `isDesktopSlashSuggestion(name)` — 控制**发现/补全**。由 `app/chat/composer/hooks/use-slash-completions.ts` 中的两个补全路径使用（空查询目录过滤 + 已输入查询 `complete.slash` 过滤）和 `filterDesktopCommandsCatalog` 使用。
  - `isDesktopSlashExtensionCommand(name)` — 当命令不是已知的 Hermes 内置命令时返回 true（即技能或用户快速命令）。建议和目录过滤路径都允许扩展通过，因此技能命令会出现在调色板中。（在修复"桌面斜杠调色板中缺少技能命令"时添加——策划白名单悄悄地从补全中删除了每个技能/快速命令，即使它们在输入时可以正常执行。）
- **分发**位于 `app/session/hooks/use-prompt-actions.ts`（`runSlash`）：桌面拥有的内置命令（`/skin`、`/help`、`/new` 等）在本地或通过 `commands.catalog` 处理；其他所有内容转到 `slash.exec`，回退到 `command.dispatch`（网关将其解析为技能/别名/exec 指令）。技能命令解析为 `{type: "skill", message}` 并作为普通提示提交。

**规则：** 桌面斜杠调色板的策划是为了隐藏噪音（仅终端/仅消息的内置命令），而不是隐藏用户激活的扩展。技能命令和 `quick_commands` 是后端暴露的扩展——它们应该出现在补全中。如果你收紧 `desktop-slash-commands.ts`，请保持 `isDesktopSlashExtensionCommand` 流入建议和目录过滤两个路径。测试：`apps/desktop/src/lib/desktop-slash-commands.test.ts`（通过仓库根 `vitest` 运行，因为 `apps/desktop` 从根工作区安装解析依赖）。

---

## 添加新工具

在添加任何工具之前，先解决占用问题（参见贡献准则中的"占用梯度"）：大多数能力不应是核心工具。对于自定义或仅限本地的工具，**不要**编辑 Hermes 核心。改用插件路由：创建 `~/.hermes/plugins/<name>/plugin.yaml` 和 `~/.hermes/plugins/<name>/__init__.py`，然后使用 `ctx.register_tool(...)` 注册工具。插件工具集会被自动发现，可以在不触及 `tools/` 或 `toolsets.py` 的情况下启用或禁用。

仅在用户明确贡献应该包含在基础系统中的新核心 Hermes 工具时，才使用下面的内置路由。

内置/核心工具需要在 **2 个文件**中进行更改：

**1. 创建 `tools/your_tool.py`：**
```python
import json, os
from tools.registry import registry

def check_requirements() -> bool:
    return bool(os.getenv("EXAMPLE_API_KEY"))

def example_tool(param: str, task_id: str = None) -> str:
    return json.dumps({"success": True, "data": "..."})

registry.register(
    name="example_tool",
    toolset="example",
    schema={"name": "example_tool", "description": "...", "parameters": {...}},
    handler=lambda args, **kw: example_tool(param=args.get("param", ""), task_id=kw.get("task_id")),
    check_fn=check_requirements,
    requires_env=["EXAMPLE_API_KEY"],
)
```

**2. 添加到 `toolsets.py`** — 添加到 `_HERMES_CORE_TOOLS`（所有平台）或新工具集。**此步骤是必需的：** 自动发现会导入工具并注册其模式，但工具仅在出现在工具集中时才会*暴露给代理*。`_HERMES_CORE_TOOLS` 不是死代码——它是每个平台的基础工具集继承自的默认捆绑包。

自动发现：任何带有顶级 `registry.register()` 调用的 `tools/*.py` 文件都会被自动导入——无需维护手动导入列表。接入工具集仍然是一个有意的、手动的步骤。

注册表处理模式收集、分发、可用性检查和错误包装。所有处理程序必须返回一个 JSON 字符串。

**工具模式中的路径引用**：如果模式描述提到文件路径（如默认输出目录），使用 `display_hermes_home()` 使其支持配置文件感知。模式在导入时生成，这是在 `_apply_profile_override()` 设置 `HERMES_HOME` 之后。

**状态文件**：如果工具存储持久状态（缓存、日志、检查点），使用 `get_hermes_home()` 作为基础目录——永远不要用 `Path.home() / ".hermes"`。这确保每个配置文件获得自己的状态。

**代理级工具**（todo、memory）：在 `handle_function_call()` 之前由 `run_agent.py` 拦截。参见 `tools/todo_tool.py` 的模式。

---

## 依赖固定策略

所有依赖必须有上限以限制供应链攻击面。此策略是在 litellm 妥协事件（PR #2796、#2810）后建立的，并在 Mini Shai-Hulud 蠕虫活动（2026 年 5 月）后得到加强。

| 源类型 | 处理方式 | 示例 |
|---|---|---|
| PyPI 包 | `>=floor,<next_major` | `"httpx>=0.28.1,<1"` |
| Git URL | Commit SHA | `git+https://...@<40-char-sha>` |
| GitHub Actions | Commit SHA + 注释 | `uses: actions/checkout@<sha> # v4` |
| 仅 CI 的 pip | `==exact` | `pyyaml==6.0.2` |

**向 `pyproject.toml` 添加新依赖时：**
1. 对 1.0 后的包固定为 `>=current_version,<next_major`（如 `>=1.5.0,<2`）。
2. 对 1.0 前的包，使用 `<0.(current_minor + 2)`（如 `>=0.29,<0.32`）。
3. 绝不要提交没有上限的裸 `>=X.Y.Z` — CI 和审查者会拒绝它。
4. 运行 `uv lock` 以带哈希重新生成 `uv.lock`。

参考：#2810（范围传递）、#9801（SHA 固定 + 审计 CI）。

---

## 添加配置

### config.yaml 选项：
1. 添加到 `hermes_cli/config.py` 中的 `DEFAULT_CONFIG`
2. 仅在需要主动迁移/转换现有用户配置（重命名键、更改结构）时，才提升 `_config_version`（检查 `DEFAULT_CONFIG` 顶部的当前值）。向现有部分添加新键由深度合并自动处理，不需要提升版本。

### 顶级 `config.yaml` 部分（非详尽）：

`model`、`agent`、`terminal`、`compression`、`display`、`stt`、`tts`、`memory`、`security`、`delegation`、`smart_model_routing`、`checkpoints`、`auxiliary`、`curator`、`skills`、`gateway`、`logging`、`cron`、`profiles`、`plugins`、`honcho`。

`auxiliary` 保存辅助 LLM 工作的每个任务覆盖（curator、vision、embedding、标题生成、session_search 等）——每个任务可以固定自己的 provider/model/base_url/max_tokens/reasoning_effort。参见 `agent/auxiliary_client.py::_resolve_auto` 的解析顺序。

`curator` 保存后台技能维护配置——`enabled`、`interval_hours`、`min_idle_hours`、`stale_after_days`、`archive_after_days`、`backup`（嵌套）。

### .env 变量（仅密钥 — API 密钥、令牌、密码）：
1. 添加到 `hermes_cli/config.py` 中的 `OPTIONAL_ENV_VARS`，附带元数据：
```python
"NEW_API_KEY": {
    "description": "其用途",
    "prompt": "显示名称",
    "url": "https://...",
    "password": True,
    "category": "tool",  # provider、tool、messaging、setting
},
```

非密钥设置（超时、阈值、功能标志、路径、显示偏好）属于 `config.yaml`，而非 `.env`。如果内部代码需要环境变量镜像以实现向后兼容，在代码中从 `config.yaml` 桥接到环境变量（参见 `gateway_timeout`、`terminal.cwd` → `TERMINAL_CWD`）。

### 配置加载器（三种路径 — 知道你在哪种路径中）：

| 加载器 | 使用者 | 位置 |
|--------|---------|----------|
| `load_cli_config()` | CLI 模式 | `cli.py` — 合并 CLI 特定默认值 + 用户 YAML |
| `load_config()` | `hermes tools`、`hermes setup`、大多数 CLI 子命令 | `hermes_cli/config.py` — 合并 `DEFAULT_CONFIG` + 用户 YAML |
| 直接 YAML 加载 | 网关运行时 | `gateway/run.py` + `gateway/config.py` — 读取用户 YAML 原始内容 |

如果你添加了新键，CLI 能看到但网关看不到（或反之），你在错误的加载器上。检查 `DEFAULT_CONFIG` 覆盖。

### 工作目录：
- **CLI** — 使用进程的当前目录（`os.getcwd()`）。
- **消息** — 使用 `config.yaml` 中的 `terminal.cwd`。网关将此桥接到 `TERMINAL_CWD` 环境变量供子工具使用。**`MESSAGING_CWD` 已被移除** — 如果在 `.env` 中设置，配置加载器会打印弃用警告。`.env` 中的 `TERMINAL_CWD` 同理；规范设置在 `config.yaml` 中的 `terminal.cwd`。

---

## 皮肤/主题系统

皮肤引擎（`hermes_cli/skin_engine.py`）提供数据驱动的 CLI 视觉自定义。皮肤是**纯数据** — 无需代码更改即可添加新皮肤。

### 架构

```
hermes_cli/skin_engine.py    # SkinConfig 数据类、内置皮肤、YAML 加载器
~/.hermes/skins/*.yaml       # 用户安装的自定义皮肤（拖放即用）
```

- `init_skin_from_config()` — 在 CLI 启动时调用，从配置中读取 `display.skin`
- `get_active_skin()` — 返回当前皮肤的缓存 `SkinConfig`
- `set_active_skin(name)` — 在运行时切换皮肤（由 `/skin` 命令使用）
- `load_skin(name)` — 首先从用户皮肤加载，然后从内置皮肤加载，最后回退到默认
- 缺失的皮肤值自动从 `default` 皮肤继承

### 皮肤可定制的元素

| 元素 | 皮肤键 | 使用者 |
|---------|----------|---------|
| 横幅面板边框 | `colors.banner_border` | `banner.py` |
| 横幅面板标题 | `colors.banner_title` | `banner.py` |
| 横幅部分标题 | `colors.banner_accent` | `banner.py` |
| 横幅暗色文本 | `colors.banner_dim` | `banner.py` |
| 横幅正文文本 | `colors.banner_text` | `banner.py` |
| 响应框边框 | `colors.response_border` | `cli.py` |
| 旋转器表情（等待） | `spinner.waiting_faces` | `display.py` |
| 旋转器表情（思考） | `spinner.thinking_faces` | `display.py` |
| 旋转器动词 | `spinner.thinking_verbs` | `display.py` |
| 旋转器翅膀（可选） | `spinner.wings` | `display.py` |
| 工具输出前缀 | `tool_prefix` | `display.py` |
| 每个工具的表情 | `tool_emojis` | `display.py` → `get_tool_emoji()` |
| 代理名称 | `branding.agent_name` | `banner.py`、`cli.py` |
| 欢迎消息 | `branding.welcome` | `cli.py` |
| 响应框标签 | `branding.response_label` | `cli.py` |
| 提示符号 | `branding.prompt_symbol` | `cli.py` |

### 内置皮肤

- `default` — 经典 Hermes 金色/kawaii（当前外观）
- `ares` — 深红/青铜战神主题，带自定义旋转器翅膀
- `mono` — 干净的灰度单色
- `slate` — 冷蓝色开发者主题

### 添加内置皮肤

添加到 `hermes_cli/skin_engine.py` 中的 `_BUILTIN_SKINS` 字典：

```python
"mytheme": {
    "name": "mytheme",
    "description": "简短描述",
    "colors": { ... },
    "spinner": { ... },
    "branding": { ... },
    "tool_prefix": "┊",
},
```

### 用户皮肤（YAML）

用户创建 `~/.hermes/skins/<name>.yaml`：

```yaml
name: cyberpunk
description: 霓虹风格的终端主题

colors:
  banner_border: "#FF00FF"
  banner_title: "#00FFFF"
  banner_accent: "#FF1493"

spinner:
  thinking_verbs: ["接入中", "解密中", "上传中"]
  wings:
    - ["⟨⚡", "⚡⟩"]

branding:
  agent_name: "Cyber Agent"
  response_label: " ⚡ Cyber "

tool_prefix: "▏"
```

使用 `/skin cyberpunk` 或在 config.yaml 中设置 `display.skin: cyberpunk` 激活。

---

## 插件

Hermes 有两个插件暴露面。两者都位于仓库中的 `plugins/` 下，以便仓库附带的插件可以与用户安装在 `~/.hermes/plugins/` 中的插件以及 pip 安装的入口点一起被发现。

### 通用插件（`hermes_cli/plugins.py` + `plugins/<name>/`）

`PluginManager` 从 `~/.hermes/plugins/`、`./.hermes/plugins/` 和 pip 入口点发现插件。每个插件暴露一个 `register(ctx)` 函数，可以：

- 注册 Python 回调生命周期钩子：
  `pre_tool_call`、`post_tool_call`、`pre_llm_call`、`post_llm_call`、`on_session_start`、`on_session_end`
- 通过 `ctx.register_tool(...)` 注册新工具
- 通过 `ctx.register_cli_command(...)` 注册 CLI 子命令——插件的 argparse 树在启动时接入 `hermes`，因此 `hermes <pluginname> <subcmd>` 无需更改 `main.py` 即可工作

钩子从 `model_tools.py`（pre/post tool）和 `run_agent.py`（生命周期）调用。**发现时机陷阱：** `discover_plugins()` 仅作为导入 `model_tools.py` 的副作用运行。在不导入 `model_tools.py` 的情况下读取插件状态的代码路径必须显式调用 `discover_plugins()`（它是幂等的）。

### 记忆提供者插件（`plugins/memory/<name>/`）

用于可插拔记忆后端的单独发现系统。当前内置提供者包括 **honcho、mem0、supermemory、byterover、hindsight、holographic、openviking、retaindb**。

每个提供者实现 `MemoryProvider` ABC（参见 `agent/memory_provider.py`），并由 `agent/memory_manager.py` 编排。生命周期钩子包括 `sync_turn(turn_messages)`、`prefetch(query)`、`shutdown()`，以及可选的 `post_setup(hermes_home, config)` 用于设置向导集成。

**通过 `plugins/memory/<name>/cli.py` 的 CLI 命令：** 如果记忆插件定义了 `register_cli(subparser)`，`discover_plugin_cli_commands()` 会在 argparse 设置时找到它并将其接入 `hermes <plugin>`。该框架仅为**当前激活的**记忆提供者暴露 CLI 命令（从 config.yaml 中的 `memory.provider` 读取），因此禁用的提供者不会杂乱 `hermes --help`。

**规则（Teknium，2026 年 5 月）：** 插件禁止修改核心文件（`run_agent.py`、`cli.py`、`gateway/run.py`、`hermes_cli/main.py` 等）。如果插件需要框架不暴露的能力，扩展通用插件接口（新钩子、新 ctx 方法）——永远不要将插件特定的逻辑硬编码到核心。PR #5295 正是因此从 `main.py` 中移除了 95 行硬编码的 honcho argparse。

**不再接受新的内建记忆提供者（政策，2026 年 5 月）：** `plugins/memory/` 下的内置记忆提供者集合已关闭。新的记忆后端必须作为**独立插件仓库**发布，用户安装到 `~/.hermes/plugins/`（或通过 pip 入口点）——它们实现相同的 `MemoryProvider` ABC，通过相同的发现路径注册，并通过 `hermes memory setup` / `post_setup()` 集成，而不进入此树。向 `plugins/memory/` 添加新目录的 PR 将被关闭，并附上发布为独立仓库的指引。现有的内建提供者保留；对它们的 Bug 修复是欢迎的。

**不再接受新的内建第三方产品插件（政策，2026 年 6 月）：** 同样的规则适用于记忆提供者之外。集成他人产品或项目的插件——可观测性/指标后端、供应商 SaaS 连接器、分析仪表板、付费服务关联——必须作为**独立插件仓库**发布，用户安装到 `~/.hermes/plugins/`（或通过 pip 入口点）。它们通过现有的插件发现路径注册，并使用我们暴露的 ABC/钩子/ctx 接口；核心中不需要任何特殊的东西。原因是维护负担：我们吸收到树中的每个产品都成为我们的负担，要在一个快速迭代的核心上保持其运行，而这后端不是我们的。在 Nous Research Discord（`#plugins-skills-and-skins`）中推广独立插件。向 `plugins/` 添加此类目录的 PR 将被关闭，并附上发布为独立仓库的指引——这是耦合决策，不是质量判断。（树中已有的 `observability/`、`kanban/`、`disk-cleanup/` 等目录是已有先例，而非添加更多第三方产品插件的邀请。）

### 模型提供者插件（`plugins/model-providers/<name>/`）

每个推理后端（openrouter、anthropic、gmi、deepseek、nvidia 等）都作为插件发布在此。每个插件的 `__init__.py` 在模块加载时调用 `providers.register_provider(ProviderProfile(...))`。`providers/__init__.py._discover_providers()` 是一个**惰性的、独立的发现系统**——在首次 `get_provider_profile()` 或 `list_providers()` 调用时扫描，而非由通用 PluginManager 扫描。

扫描顺序：
1. 捆绑：`<repo>/plugins/model-providers/<name>/`
2. 用户：`$HERMES_HOME/plugins/model-providers/<name>/`
3. 旧版：`<repo>/providers/<name>.py`（向后兼容）

同名的用户插件覆盖捆绑的插件——`register_provider()` 是最后写入者胜出。这允许第三方在不修改仓库补丁的情况下替换任何内置配置文件。

通用 PluginManager 记录 `kind: model-provider` 清单但不导入它们（否则会双重实例化 `ProviderProfile`）。没有显式 `kind:` 的插件通过源码文本启发式（`__init__.py` 中的 `register_provider` + `ProviderProfile`）自动推断。

完整编写指南：`website/docs/developer-guide/model-provider-plugin.md`。

### 仪表板 / 上下文引擎 / 图像生成插件目录

`plugins/context_engine/`、`plugins/image_gen/` 等遵循相同模式（ABC + 编排器 + 每个插件的目录）。上下文引擎接入 `agent/context_engine.py`；图像生成提供者接入 `agent/image_gen_provider.py`。参考/文档配套插件（`example-dashboard`、`strike-freedom-cockpit`、`plugin-llm-example`、`plugin-llm-async-example`）位于 [`hermes-example-plugins`](https://github.com/NousResearch/hermes-example-plugins) 配套仓库中，不在此树中。

---

## 技能

两个平行的暴露面：

- **`skills/`** — 附带的内置技能，默认可加载。按类别目录组织（如 `skills/github/`、`skills/mlops/`）。
- **`optional-skills/`** — 附带在仓库中但默认不激活的重量级或利基技能。通过 `hermes skills install official/<category>/<skill>` 显式安装。适配器位于 `tools/skills_hub.py`（`OptionalSkillSource`）。类别包括 `autonomous-ai-agents`、`blockchain`、`communication`、`creative`、`devops`、`email`、`health`、`mcp`、`migration`、`mlops`、`productivity`、`research`、`security`、`web-development`。

审查技能 PR 时，检查它们的目标目录——重度依赖或利基技能属于 `optional-skills/`。

### SKILL.md 前置元数据

标准字段：`name`、`description`、`version`、`author`、`license`、`platforms`（操作系统门控列表：`[macos]`、`[linux, macos]` 等）、`metadata.hermes.tags`、`metadata.hermes.category`、`metadata.hermes.related_skills`、`metadata.hermes.config`（技能需要的 config.yaml 设置——存储在 `skills.config.<key>` 下，在设置时提示，在加载时注入）。

顶级 `tags:` 和 `category:` 也被接受，并由加载器从 `metadata.hermes.*` 镜像。

### 技能编写标准（硬性规定）

每个新的或现代化的技能——捆绑的、可选的或贡献的——必须在合并前满足这些标准。审查者拒绝违反这些标准的 PR。

1. **`description` ≤ 60 个字符，一句话，以句号结束。** 长描述会膨胀技能列表，并在加载多个技能时稀释模型的注意力。陈述能力，而非实现。不要用营销词汇（"强大的"、"全面的"、"无缝的"、"先进的"）。不要重复技能名称。

2. **SKILL.md 正文中引用的工具必须是原生 Hermes 工具或技能明确期望的 MCP 服务器。** 当技能需要某个能力时，用反引号（`` `terminal` ``、`` `web_extract` ``、`` `read_file` ``、`` `patch` ``、`` `search_files` ``、`` `vision_analyze` ``、`` `browser_navigate` ``、`` `delegate_task` `` 等）指向适当的工具。不要命名代理已经有包装的 shell 工具——`grep` → `search_files`，`cat`/`head`/`tail` → `read_file`，`sed`/`awk` → `patch`，`find`/`ls` → `search_files target='files'`。如果技能依赖 MCP 服务器，命名该 MCP 服务器并在 `## Prerequisites` 中记录预期的设置。其他内容（第三方 CLI、shell 管道等）在脚本文件中可以使用，但不应该是正文中的主要交互界面。

3. **`platforms:` 门控要与实际脚本导入进行审计。** 使用仅限 POSIX 原语的技能必须声明它们支持的平台。默认姿态：首先尝试使其跨平台——`tempfile.gettempdir`、`pathlib.Path`、`psutil.pid_exists`、Python 级别的过滤而非 `grep`。仅在依赖真正受平台限制时才限制为更窄的集合。

4. **`author` 首先归功于人类贡献者。** 对于外部贡献，贡献者的真实姓名 + GitHub 句柄放在首位；"Hermes Agent" 是次要协作者。如果贡献者的提交显示 "Hermes Agent" 为作者（因为他们使用 Hermes 起草了技能），替换为他们的实际姓名——归功于人类，而非工具。

5. **SKILL.md 正文使用现代章节顺序。** `# <Skill> Skill` 标题，2-3 句介绍说明其功能和局限性，`## When to Use`、`## Prerequisites`、`## How to Run`、`## Quick Reference`、`## Procedure`、`## Pitfalls`、`## Verification`。复杂技能目标约 200 行，简单技能约 100 行。删减冗余介绍、营销文字以及已在 `## Prerequisites` 中的环境变量重新解释。

6. **脚本放在 `scripts/` 中，参考资料放在 `references/` 中，模板放在 `templates/` 中。** 不要期望模型每次调用都内联编写解析器、XML 遍历器或非平凡逻辑——附带一个辅助脚本。在 SKILL.md 中用相对于技能目录的路径引用它。

7. **测试位于 `tests/skills/test_<skill>_skill.py`**，仅使用 stdlib + pytest + `unittest.mock`。不允许实时网络调用。通过 `scripts/run_tests.sh tests/skills/test_<skill>_skill.py -q` 运行。

8. **`.env.example` 的添加隔离到清晰划定的块中。** 不要触及周围文件——贡献者提供的 `.env.example` 版本通常已过时，技能自有块之外的编辑在抢救时必须丢弃。

外部技能 PR 的完整抢救/现代化检查清单位于 `hermes-agent-dev` 技能的 `references/new-skill-pr-salvage.md` 中——在润色贡献者技能 PR 之前加载它。

---

## 工具集

所有工具集在 `toolsets.py` 中定义为单个 `TOOLSETS` 字典。每个平台的适配器选择一个基础工具集（如 Telegram 使用 `"messaging"`）；`_HERMES_CORE_TOOLS` 是大多数平台继承自的默认捆绑包。

当前工具集键：`browser`、`clarify`、`code_execution`、`cronjob`、`debugging`、`delegation`、`discord`、`discord_admin`、`feishu_doc`、`feishu_drive`、`file`、`homeassistant`、`image_gen`、`kanban`、`memory`、`messaging`、`moa`、`rl`、`safe`、`search`、`session_search`、`skills`、`spotify`、`terminal`、`todo`、`tts`、`video`、`vision`、`web`、`yuanbao`。

通过 `hermes tools`（curses UI）或 `config.yaml` 中的 `tools.<platform>.enabled` / `tools.<platform>.disabled` 列表按平台启用/禁用。

---

## 委派（`delegate_task`）

`tools/delegate_tool.py` 生成一个拥有隔离上下文 + 终端会话的子代理。默认情况下，父代理在继续自己的循环之前等待子代理的摘要。使用 `background=true` 时，Hermes 立即返回委派 ID，结果随后通过异步委派完成队列重新进入对话。

两种形式：

- **单个：** 传递 `goal`（+ 可选的 `context`、`toolsets`）。
- **批量（并行）：** 传递 `tasks: [...]` — 每个获得自己的子代理并发运行。并发由 `delegation.max_concurrent_children`（默认 3）限制。

角色：

- `role="leaf"`（默认）— 专注的工作器。不能调用 `delegate_task`、`clarify`、`memory`、`send_message`、`execute_code`。
- `role="orchestrator"` — 保留 `delegate_task` 以便其可以生成自己的工作器。由 `delegation.orchestrator_enabled`（默认 true）门控，并由 `delegation.max_spawn_depth`（默认 2）限制。

关键配置项（在 `config.yaml` 中的 `delegation:` 下）：`max_concurrent_children`、`max_spawn_depth`、`child_timeout_seconds`、`orchestrator_enabled`、`subagent_auto_approve`、`inherit_mcp_toolsets`、`max_iterations`。

持久性规则：后台 `delegate_task` 从当前轮次分离，但仍限于进程本地。对于必须在进程重启后存活的工作，改用 `cronjob` 或 `terminal(background=True, notify_on_complete=True)`。

---

## Curator（技能生命周期）

后台技能维护系统，跟踪代理创建的技能上的使用情况，并自动归档过时技能。用户永远不会丢失技能；存档进入 `~/.hermes/skills/.archive/` 并且可恢复。

- **核心：** `agent/curator.py`（审查循环、自动过渡、LLM 审查提示）+ `agent/curator_backup.py`（运行前 tar.gz 快照）。
- **CLI：** `hermes_cli/curator.py` 接入 `hermes curator <verb>`，其中动词有：`status`、`run`、`pause`、`resume`、`pin`、`unpin`、`archive`、`restore`、`prune`、`backup`、`rollback`。
- **遥测：** `tools/skill_usage.py` 拥有辅助文件 `~/.hermes/skills/.usage.json` — 每个技能的 `use_count`、`view_count`、`patch_count`、`last_activity_at`、`state`（active / stale / archived）、`pinned`。

不变量：
- Curator 仅触及具有 `created_by: "agent"` 来源的技能——捆绑和 hub 安装的技能不可触及。
- 永不删除；最大的破坏性操作是归档。
- 固定的技能免受每次自动过渡和 LLM 审查。
- `skill_manage(action="delete")` 拒绝固定技能；patch/edit/write_file/remove_file 通过，以便代理可以继续改进固定的技能。

配置部分（`config.yaml` 中的 `curator:`）：`enabled`、`interval_hours`、`min_idle_hours`、`stale_after_days`、`archive_after_days`、`backup.*`。

完整面向用户文档：`website/docs/user-guide/features/curator.md`。

---

## Cron（定时任务）

`cron/jobs.py`（任务存储）+ `cron/scheduler.py`（滴答循环）。代理通过 `cronjob` 工具安排任务；用户通过 `hermes cron <verb>`（`list`、`add`、`edit`、`pause`、`resume`、`run`、`remove`）或 `/cron` 斜杠命令操作。

支持的调度格式：
- 持续时间：`"30m"`、`"2h"`、`"1d"`
- "every" 短语：`"every 2h"`、`"every monday 9am"`
- 5 字段 cron 表达式：`"0 9 * * *"`
- ISO 时间戳（一次性）：`"2026-06-01T09:00:00Z"`

每个任务字段包括 `skills`（加载特定技能）、`model` / `provider` 覆盖、`script`（运行前数据收集脚本，其 stdout 注入到提示中；`no_agent=True` 将脚本变成整个任务）、`context_from`（将任务 A 的最后输出链入任务 B 的提示）、`workdir`（在特定目录中运行，加载其 `AGENTS.md`/`CLAUDE.md`），以及多平台投递。

加固不变量：
- **3 分钟硬中断** cron 会话——失控的代理循环不能独占调度器。
- 追赶窗口：任务周期的一半，限制在 120 秒到 2 小时之间。
- 宽限窗口：对错过触发时间的一次性任务为 120 秒。
- `~/.hermes/cron/.tick.lock` 处的文件锁防止跨进程的重复滴答。
- Cron 会话默认传递 `skip_memory=True`；记忆提供者有意识地在 cron 期间不运行。

Cron 投递**不**镜像到目标网关会话中——它们以自己的 cron 会话落地，带有页眉/页脚框架，以便主对话的消息角色交替保持完整。

---

## Kanban（多代理工作队列）

持久 SQLite 支持的面板，允许多个配置文件/工作器在共享任务上协作。用户通过 `hermes kanban <verb>` 驱动它；由调度器生成的工作器通过专用的 `kanban_*` 工具集驱动它，因此当它们不在 kanban 任务内部时，模式占用为零。

- **CLI：** `hermes_cli/kanban.py` 接入 `hermes kanban`，动词有 `init`、`create`、`list`（别名 `ls`）、`show`、`assign`、`link`、`unlink`、`comment`、`complete`、`block`、`unblock`、`archive`、`tail`，以及较少使用的 `watch`、`stats`、`runs`、`log`、`assignees`、`heartbeat`、`notify-*`、`dispatch`、`daemon`、`gc`。
- **工作器/编排器工具集：** `tools/kanban_tools.py` 暴露 `kanban_show`、`kanban_complete`、`kanban_block`、`kanban_heartbeat`、`kanban_comment`、`kanban_create`、`kanban_link`；在调度器生成的任务之外显式启用 `kanban` 工具集的配置文件也获得 `kanban_list` 和 `kanban_unblock` 用于面板路由。
- **调度器：** 长期运行的循环（默认每 60 秒）回收过时占用、提升就绪任务、原子占用并生成分配的配置文件。默认通过 `kanban.dispatch_in_gateway: true` 在**网关内部**运行。
- **插件资产：** `plugins/kanban/dashboard/`（Web UI）+ `plugins/kanban/systemd/`（适用于独立调度器部署的 `hermes-kanban-dispatcher.service`）。

隔离模型：
- **面板**是硬边界——工作器在生成时绑定 `HERMES_KANBAN_BOARD` 环境变量，因此看不到其他面板。
- **租户**是面板*内*的软命名空间——一个专家集群可以通过工作区路径 + 记忆键隔离服务多个业务。
- 在同一任务上连续 `kanban.failure_limit` 次非成功尝试后（默认：2），调度器自动阻止它以防止自旋循环。

完整面向用户文档：`website/docs/user-guide/features/kanban.md`。

---

## 重要策略

### 提示缓存不能被破坏

Hermes-Agent 确保缓存在整个对话期间保持有效。**不要实现会以下操作的更改：**
- 在对话中途修改历史上下文
- 在对话中途更改工具集
- 在对话中途重新加载记忆或重建系统提示

破坏缓存会迫使用户承担更高的成本。我们唯一更改上下文的时机是在上下文压缩期间。

改变系统提示状态的斜杠命令（技能、工具、记忆等）必须**感知缓存**：默认延迟失效（更改在下一会话生效），带有 opt-in 的 `--now` 标志用于立即失效。参见 `/skills install --now` 的规范模式。

### 后台进程通知（网关）

当使用 `terminal(background=true, notify_on_complete=true)` 时，网关运行一个监视器，检测进程完成并触发新的代理轮次。通过 config.yaml 中的 `display.background_process_notifications`（或 `HERMES_BACKGROUND_NOTIFICATIONS` 环境变量）控制后台进程消息的详细程度：

- `all` — 运行中输出更新 + 最终消息（默认）
- `result` — 仅最终完成消息
- `error` — 仅在退出码 != 0 时的最终消息
- `off` — 完全不显示监视器消息

---

## 配置文件：多实例支持

Hermes 支持**配置文件** — 多个完全隔离的实例，每个拥有自己的 `HERMES_HOME` 目录（配置、API 密钥、记忆、会话、技能、网关等）。

核心机制：`hermes_cli/main.py` 中的 `_apply_profile_override()` 在任何模块导入之前设置 `HERMES_HOME`。所有 `get_hermes_home()` 引用自动作用域到活动配置文件。

### 配置文件安全代码规则

1. **对所有 HERMES_HOME 路径使用 `get_hermes_home()`。** 从 `hermes_constants` 导入。永远不要在读取/写入状态的代码中硬编码 `~/.hermes` 或 `Path.home() / ".hermes"`。

2. **对面向用户的消息使用 `display_hermes_home()`。** 从 `hermes_constants` 导入。对于默认配置文件返回 `~/.hermes`，对于命名配置文件返回 `~/.hermes/profiles/<name>`。

3. **模块级常量没问题** — 它们在导入时缓存 `get_hermes_home()`，这是在 `_apply_profile_override()` 设置环境变量之后。只需使用 `get_hermes_home()`，不要用 `Path.home() / ".hermes"`。

4. **模拟 `Path.home()` 的测试也必须设置 `HERMES_HOME`** — 因为代码现在使用 `get_hermes_home()`（读取环境变量），而不是 `Path.home() / ".hermes"`。

5. **网关平台适配器应使用令牌锁** — 如果适配器使用唯一凭据（机器人令牌、API 密钥）连接，在 `connect()`/`start()` 方法中从 `gateway.status` 调用 `acquire_scoped_lock()`，在 `disconnect()`/`stop()` 中调用 `release_scoped_lock()`。这防止两个配置文件使用相同的凭据。参见 `plugins/platforms/irc/adapter.py` 的规范模式。

6. **配置文件操作以 HOME 为锚点，而非 HERMES_HOME** — `_get_profiles_root()` 返回 `Path.home() / ".hermes" / "profiles"`，而不是 `get_hermes_home() / "profiles"`。这是有意的——它允许 `hermes -p coder profile list` 看到所有配置文件，无论当前激活哪个。

## 已知陷阱

### 不要硬编码 `~/.hermes` 路径
对代码路径使用 `hermes_constants` 中的 `get_hermes_home()`。对面向用户的打印/日志消息使用 `display_hermes_home()`。硬编码 `~/.hermes` 会破坏配置文件——每个配置文件有自己的 `HERMES_HOME` 目录。这是在 PR #3575 中修复的 5 个 Bug 的来源。

### 不要引入新的 `simple_term_menu` 使用
`hermes_cli/main.py` 中的现有调用点仅保留用于旧版回退；首选 UI 是 curses（stdlib），因为 `simple_term_menu` 在 tmux/iTerm2 中使用箭头键时有幽灵复制的渲染 Bug。新的交互式菜单必须使用 `hermes_cli/curses_ui.py`——参见 `hermes_cli/tools_config.py` 的规范模式。

### 不要在 spinner/display 代码中使用 `\033[K`（ANSI 擦除到行尾）
在 `prompt_toolkit` 的 `patch_stdout` 下会泄露为字面量 `?[K` 文本。使用空格填充：`f"\r{line}{' ' * pad}"`。

### `_last_resolved_tool_names` 是 `model_tools.py` 中的进程全局变量
`delegate_tool.py` 中的 `_run_single_child()` 在子代理执行期间保存和恢复此全局变量。如果你添加新代码读取此全局变量，请注意在子代理运行期间它可能暂时过时。

### 不要在模式描述中硬编码跨工具引用
工具模式描述不能按名称提及来自其他工具集的工具（如 `browser_navigate` 说"优先使用 web_search"）。这些工具可能不可用（缺少 API 密钥、禁用的工具集），导致模型幻觉调用不存在的工具。如果需要交叉引用，在 `model_tools.py` 的 `get_tool_definitions()` 中动态添加——参见 `browser_navigate` / `execute_code` 后处理块的模式。

### 网关有两个消息守卫——两者都必须绕过审批/控制命令
当代理运行时，消息通过两个顺序守卫：
(1) **基础适配器**（`gateway/platforms/base.py`）当 `session_key in self._active_sessions` 时将消息加入 `_pending_messages` 队列，以及
(2) **网关运行器**（`gateway/run.py`）在消息到达 `running_agent.interrupt()` 之前拦截 `/stop`、`/new`、`/queue`、`/status`、`/approve`、`/deny`。
任何在代理阻塞时必须到达运行器的新命令（如审批提示）必须绕过两个守卫并内联分发，而不是通过 `_process_message_background()`（后者与会话生命周期竞态）。

### 来自过时分支的 squash 合并会静默回滚最近的修复
在 squash 合并 PR 之前，确保分支与 `main` 保持同步（在工作树中 `git fetch origin main && git reset --hard origin/main`，然后重新应用 PR 的提交）。过时分支中不相关文件的版本在 squash 时会静默覆盖 main 上的最近修复。合并后用 `git diff HEAD~1..HEAD` 验证——意外的删除是红旗信号。

### 不要在没有 E2E 验证的情况下接入死代码
从未发布的未使用代码是有原因的。在将未使用的模块接入实时代码路径之前，使用真实导入（非模拟）对临时 `HERMES_HOME` 进行 E2E 测试。

### 测试不能写入 `~/.hermes/`
`tests/conftest.py` 中的 `_isolate_hermes_home` autouse fixture 将 `HERMES_HOME` 重定向到临时目录。永远不要在测试中硬编码 `~/.hermes/` 路径。

**配置文件测试**：在测试配置文件功能时，还需模拟 `Path.home()` 以便 `_get_profiles_root()` 和 `_get_default_hermes_home()` 在临时目录中解析。使用 `tests/hermes_cli/test_profiles.py` 中的模式。

---

## 测试

**始终使用 `scripts/run_tests.sh`** — 不要直接调用 `pytest`。该脚本强制执行与 CI 相同的封闭环境（取消凭据变量、TZ=UTC、LANG=C.UTF-8、`-n auto` xdist 工作器、内建子进程隔离插件）。在拥有 API 密钥的 16+ 核开发者机器上直接运行 `pytest` 会以多种方式偏离 CI，这已导致多起"本地正常，CI 失败"的事件（以及反向情况）。

```bash
scripts/run_tests.sh                                  # 完整套件，CI 并行
scripts/run_tests.sh tests/gateway/                   # 单个目录
scripts/run_tests.sh tests/agent/test_foo.py::test_x  # 单个测试
scripts/run_tests.sh -v --tb=long                     # 透传 pytest 标志
```

### 每个测试文件的子进程隔离

每个测试文件通过 `run_tests_parallel.py` 在全新生成的 Python 子进程中运行。这意味着一个测试文件的模块级 dict/set 和 ContextVars 不能泄漏到下一个测试文件。

### 为什么需要包装器

|                     | 无包装器                                   | 有包装器                                  |
| ------------------- | ------------------------------------------- | ----------------------------------------- |
| 提供商 API 密钥     | 你环境中的任意值（自动检测池）               | 除特定几个外所有环境变量取消设置           |
| HOME / `~/.hermes/` | 你的真实 config+auth.json                    | 每个测试临时目录                           |
| 时区                | 本地 TZ（PDT 等）                            | UTC                                       |
| 区域设置            | 任意设置                                     | C.UTF-8                                   |

### 不要写变更检测测试

当一个测试在**预期会变化**的数据更新时失败——模型目录、配置版本号、枚举计数、提供者模型的硬编码列表——它就是**变更检测器**。这些测试不增加行为覆盖；它们只是保证常规源码更新会破坏 CI 并花费工程时间去"修复"。

**不要写：**
```python
# 目录快照 — 每个模型发布都会破坏
assert "gemini-2.5-pro" in _PROVIDER_MODELS["gemini"]
assert "MiniMax-M2.7" in models

# 配置版本字面量 — 每次模式提升都会破坏
assert DEFAULT_CONFIG["_config_version"] == 21

# 枚举计数 — 每次添加技能/提供者都会破坏
assert len(_PROVIDER_MODELS["huggingface"]) == 8
```

**应该写：**
```python
# 行为：目录管道是否能正常工作？
assert "gemini" in _PROVIDER_MODELS
assert len(_PROVIDER_MODELS["gemini"]) >= 1

# 行为：迁移是否将用户版本提升到当前最新？
assert raw["_config_version"] == DEFAULT_CONFIG["_config_version"]

# 不变量：没有仅计划模型泄漏到旧列表
assert not (set(moonshot_models) & coding_plan_only_models)

# 不变量：目录中的每个模型都有上下文长度条目
for m in _PROVIDER_MODELS["huggingface"]:
    assert m.lower() in DEFAULT_CONTEXT_LENGTHS_LOWER
```

规则：如果测试读起来像当前数据的快照，删除它。如果它读起来像关于两段数据必须如何关联的契约，保留它。当 PR 添加新的提供者/模型并需要测试时，让测试断言关系（如"目录条目都有上下文长度"），而不是具体名称。

审查者应拒绝新的变更检测测试；作者应在重新请求审查前将其转换为不变量。
