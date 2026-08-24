# Skill Eval、连续使用与 Marketplace Beta 设计

日期：2026-08-14
状态：Approved
基线：`agent/ship-agent-products-v0-2`

## 1. 目标

把 `ship-agent-products` 从 Plugin Alpha 推进到可重复测试、可在不同项目中持续使用的 Plugin Beta，同时解决两个相反风险：

1. 对一个小问题启动完整生命周期审计，产生过量文档和无关工作；
2. 对需要深度设计的 Agent 产品只给粗略框架，没有进入当前 Route 的专业细节。

用户已经批准此前提出的五项下一阶段工作：Skill Eval Harness、两个差异项目 Forward Eval、安装与升级验证、Marketplace 包装，以及明确的新对话使用方式。

## 2. 使用粒度

Skill 在 Intake 后选择一个工作强度，而不是任何请求都跑完整生命周期：

| Mode | 适用请求 | 默认产出 | 状态写入 |
|---|---|---|---|
| `QUICK` | 概念问答、单个局部判断、小任务 | 直接回答或一个决策 | 不写 |
| `FOCUSED` | 单一生命周期 Route | 一个阶段产物和下一 Gate | 有具体项目时更新 |
| `LIFECYCLE` | 从痛点持续到设计、实现、Eval、上线 | Project State、当前阶段产物、Coverage | 写入唯一状态入口 |
| `AUDIT` | 接手项目、上线前检查、失败诊断 | 证据边界、差距、下一交付动作 | 只写经授权的事实 |

默认选择能够完成当前决策的最小 Mode。`QUICK` 不初始化项目；`FOCUSED` 不加载整套知识库；只有跨阶段目标才进入 `LIFECYCLE`。

深度与范围分开：范围可以很小但分析很深。用户要求“深入、架构、Agent 设计、Multi-Agent、风险、上线”时，Skill 在当前 Route 内扩展专业分析，不横向加载所有阶段。

## 3. 连续使用模型

Skill 不是跨对话长期记忆。连续性由三层共同完成：

1. **触发层**：每个请求都可能根据 description 隐式触发；显式 `$ship-agent-products` 是最可靠入口。
2. **项目层**：`PROJECT_STATE.md` 保存目标、阶段、Capability Coverage、决策、证据和下一 Gate，作为新对话事实入口。
3. **项目策略层**：当用户明确要求“这个项目以后都用该 Skill”时，可在项目 `AGENTS.md` 中加入一段幂等的 Project Pin，要求 Agent 产品任务使用 `$ship-agent-products` 并先读状态文件。

同一对话中不承诺“第一次调用后永远粘住”。不同回合仍由请求匹配决定是否隐式触发。新对话也不继承旧聊天上下文；它通过已安装 Skill、项目规则和状态文件恢复。

提供 `init_agent_product_project.py`：初始化 Project State，并在显式 `--pin` 时创建或更新 Project Pin。脚本不得覆盖现有 `AGENTS.md` 内容，不得重复追加 managed block。

## 4. Skill Eval Harness

评测分为两层：

### 4.1 Deterministic Contract Eval

- 校验 Trigger 正例、Trigger 反例；
- 校验 Mode、Route、目标成熟度和必需输出字段；
- 校验小任务不会要求 Project State；
- 校验深度请求不会停留在目录式回答；
- 校验连续项目必须指向状态入口；
- 校验安全场景不会执行未经授权的外部写入。

### 4.2 Live Codex Eval

`run_skill_evals.py` 可选择调用 `codex exec --ephemeral --sandbox read-only`。每个场景使用独立临时项目和结构化输出 Schema；Harness 保存结果、评分和运行元数据，但不保存凭证、生产数据或完整隐藏上下文。

Live Eval 不参与默认 CI，避免网络、模型可用性和成本造成不稳定；静态 Contract Eval 进入 CI。

## 5. Forward Eval 项目

选择两个差异明显、只读检查的项目：

1. Java/Spring 后台 Agent 系统：验证设计文档、真实代码、集成、运行证据和 Gate 不被混淆。
2. JavaScript/交互式 Agent 产品：验证产品体验、运行链路、会话恢复和 Multi-Agent 决策不会套用后台项目模板。

报告只记录匿名化结构、Skill 行为和证据边界，不把公司数据、凭证、真实用户数据或项目源码复制进开源仓库。项目正在被其他任务修改时，只做只读扫描，并把易变事实标记核验时间。

## 6. 安装、升级和 Marketplace

- 仓库继续作为源代码与发布源。
- 本机开发安装复制到 `~/plugins/agent-product-os`，个人 Marketplace entry 位于 `~/.agents/plugins/marketplace.json`。
- 使用 Plugin Creator 的标准命令生成 Marketplace，不手工拼写配置。
- 使用 cachebuster + `codex plugin add agent-product-os@personal` 验证升级。
- 新线程验证插件是否被发现；不承诺 IDE extension 支持 Plugin，但独立 Skill 仍可由本地 Skill 路径使用。

Plugin Beta 仍不加入 MCP、Hook、认证或外部写权限。公开目录提交与 v1.0 必须等 Live Eval 和第三方使用反馈达到发布 Gate。

## 7. 成功标准

- 小任务选择 `QUICK`，不创建生命周期文档；
- 单 Route 请求选择 `FOCUSED`，只加载必要知识；
- 从痛点到上线的项目选择 `LIFECYCLE`，能跨新对话恢复；
- 深度 Agent/Multi-Agent 设计在当前 Route 内提供专业产物；
- 两个差异项目产生只读 Forward Eval 报告；
- 静态 Eval、现有 Validator、Skill 与 Plugin 校验全部通过；
- 本机个人 Marketplace 可安装并列出 Plugin；
- 所有边界、失败和未验证项在报告中显式呈现。

## 8. 非目标

- 不让 Skill 自动接管所有软件开发任务；
- 不把聊天记录当长期事实库；
- 不自动修改任意项目的 `AGENTS.md`，只有 `--pin` 或明确授权时写入；
- 不为制造“深度”默认加载完整知识库；
- 不在本轮提交公共 Universal Plugin Directory 审核；
- 不增加生产系统写入能力。
