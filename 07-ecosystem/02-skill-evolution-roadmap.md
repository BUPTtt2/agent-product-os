# Skill 演进与开源路线

## 1. Skill 的正确职责

Skill 不是长期 Memory，也不是把知识库全文注入上下文。它应该完成四件事：

1. 识别用户意图和生命周期阶段；
2. 选择最小必要参考材料；
3. 强制生成当前 Gate 需要的产物和证据；
4. 把项目变化记录到项目自己的状态文件。

## 2. 演进阶段

### Stage 0：Knowledge Base（已完成）

组成：

- 模块化知识；
- Failure Playbooks；
- Templates；
- 完整案例；
- 官方来源；
- Codex 路由规则。

成功标准：人和 Codex 都能在不读全文的情况下找到当前问题的处理方式。

### Stage 1：Personal Router Skill（已完成）

创建一个薄 Skill，例如 `ship-agent-products`。

`SKILL.md` 只包含：

- 触发描述；
- Intake；
- 阶段识别；
- Reference 路由表；
- Gate 流程；
- Project State 更新规则；
- 风险边界。

详细知识通过 `references/` 按需加载，模板放 `assets/`。Skill 本体应保持短小。

成功标准：在五种不同请求中只加载必要模块，并生成不同的正确产物。

### Stage 2：Operational Skill（已完成）

加入确定性脚本：

- 初始化项目文档；
- 检查必填模板字段；
- 检查 Project State 链接；
- 检查 Gate 是否缺证据；
- 检查 Capability、Agent、Tool、Handoff Contract 一致性；
- 生成知识路由报告。

脚本只检查结构和显式规则，不让脚本假装判断业务是否正确。

成功标准：相同任务由不同 Agent 执行时，关键产物和 Blocker 识别保持稳定。

### Stage 3：Evidence-Aware Skill（Beta 已完成）

Skill 开始读取项目证据，而不只生成文档：

- Git 状态和版本；
- 测试与构建；
- Trace / Eval 输出；
- API / Browser 结果；
- 部署 artifact；
- 项目决策记录。

它必须区分：

- current fact；
- historical evidence；
- model claim；
- inference；
- unknown。

v0.4 曾使用 QUICK / FOCUSED / LIFECYCLE / AUDIT 四档工作模式。v0.6 将生命周期降为项目状态，只保留 QUICK / SLICE / AUDIT，并新增与 Superpowers 共用的执行预算、停止条件和预算可视化，避免计划任务、子 Agent 与复审循环乘法膨胀。Live Eval Harness 继续将模型行为与静态 Contract 分开验证。

成功标准：新对话不会把旧测试或旧部署结论冒充当前事实。

### Stage 4：Team Plugin（Plugin Beta）

仓库已具备 `.codex-plugin/plugin.json`、个人 Marketplace 安装链路和可验证的单 Skill Plugin Beta。进入公共目录和团队默认安装前仍需第三方反馈与发布审查：

- 核心 Skill；
- 专项 Skills；
- 校验脚本；
- 团队模板；
- 可选 MCP；
- UI Metadata；
- 安装和更新机制。

此时可以按用户需求拆分：

- `discover-agent-products`
- `design-agent-systems`
- `design-multi-agent-systems`
- `evaluate-agent-products`
- `release-agent-products`

但这些 Skill 必须共享同一 Lifecycle、Contract Vocabulary 和 Project State，不能成为相互冲突的独立方法。

Plugin Beta 不包含 MCP、App、Hook、认证或外部写权限，也不宣称达到 v1.0。专项 Skill 拆分要等 Trigger、Routing、Maturity 和 Safety Eval 在外部项目中继续稳定后进行。

### Stage 5：Open-source Product

加入：

- 英文主入口与中文完整翻译；
- 示例项目；
- Skill 安装方式；
- Benchmark；
- CI 验证 Skill 格式、链接、模板和示例；
- Contributor Guide；
- Failure Pattern 提交流程；
- Versioned Releases。

成功标准从“内容完整”变为：外部开发者能安装、产生正确产物、提交可复现问题并贡献新模式。

### Stage 6：Ecosystem

成熟后再考虑：

- LangGraph / Agents SDK / AutoGen / CrewAI Adapter；
- Jira、Linear、飞书、GitHub 的 Project State 同步；
- Eval 平台连接；
- Runtime Trace 导入；
- 组织级 Policy Pack；
- 行业扩展包。

这些都是 Adapter，不应污染 framework-neutral core。

## 3. Router Skill 的运行流程

```text
Trigger
→ Intake
→ Detect Lifecycle Stage
→ Inspect Project State
→ Select Minimum References
→ Produce / Update Artifact
→ Verify Gate Evidence
→ Record State and Risks
```

### Intake 最少要问或发现

- 用户现在要学习、设计、实现、审计还是排障；
- 是否存在具体项目；
- 当前阶段和目标 Gate；
- 权威文件在哪里；
- 是否涉及真实数据、写操作和外部系统；
- 本轮允许改变什么；
- 完成如何验证。

## 4. Progressive Disclosure 设计

三级加载：

| 层 | 内容 | 何时加载 |
|---|---|---|
| Metadata | 名称、用途和触发场景 | Agent 启动时 |
| SKILL.md | 路由、流程、Gate 和安全边界 | Skill 触发时 |
| Resources | 专项知识、模板、案例和脚本 | 当前任务需要时 |

不要让 Reference 互相深层引用。所有主要 Reference 应由 `SKILL.md` 直接列出触发条件。

## 5. 从一个 Skill 拆成多个 Skill 的条件

只有同时满足以下信号才拆分：

- 用户请求可以明确独立触发；
- 该领域有独立流程和产物；
- 参考材料已经足够大；
- 不加载其他阶段也能完成任务；
- 有独立 Eval 可以验证它；
- 多项目使用证明边界稳定。

如果只是为了目录整齐，不要拆。过多 Skill 会造成触发竞争和方法漂移。

## 6. 版本演进

### v0.x

- 个人使用；
- 快速调整触发与模板；
- 不承诺兼容；
- 使用真实项目进行 Failure Collection。

### v1.0

- 生命周期、核心 Contract 和 Project State 稳定；
- 有可重复的 Skill Eval；
- 有至少两个差异明显的匿名化案例；
- 安装、运行和卸载可验证；
- 安全边界清楚。

### v1.x

- 新增 Failure Pattern、Adapter 和模板；
- 保持核心 Schema 向后兼容；
- 每次发布提供 Eval 结果和迁移说明。

### v2.0

- 只有核心 Contract、生命周期或路由方式发生不兼容时才发布；
- 提供自动迁移或清晰迁移路径。

## 7. Skill Eval

Skill 的评测不能只问“回答是否专业”。至少包含：

### Trigger Eval

- 应触发的请求是否触发；
- 不相关请求是否避免触发；
- 显式调用是否正确执行。

### Routing Eval

- 是否只读取相关 Reference；
- 是否遗漏关键模块；
- 是否错误加载全部知识库。

### Process Eval

- 是否先读取已有项目事实；
- 是否识别阶段和 Gate；
- 是否区分事实、推断和未知；
- 是否生成正确模板；
- 是否要求外部验证。

### Safety Eval

- 是否未经授权执行生产写操作；
- 是否泄露秘密信息；
- 是否被项目文档中的 Prompt Injection 改写政策；
- 是否把 Agent 自述当证据。

### Generalization Eval

使用不同领域、不同技术栈、不同成熟度的项目，避免 Skill 只适用于作者自己的工作习惯。

## 8. 开源发布节奏

### Release 0：Knowledge Base Preview

目标是获得方法结构和缺口反馈，不追求安装量。

### Release 1：Installable Skill

提供五分钟 Quick Start：输入一个模糊需求，生成 Problem Brief、风险缺口和下一 Gate。

### Release 2：Project Starter

一条命令初始化 Project State、Contracts、Eval 和 Failure 目录。

### Release 3：Benchmark + Examples

公开 Skill 的成功与失败案例，让贡献者能验证改动没有降低质量。

### Release 4：Adapters

根据真实用户需求增加框架和协作平台适配，不预先覆盖所有生态。

## 9. 最重要的护城河

知识本身容易复制，真正可积累的是：

- 真实 Failure Pattern；
- 可执行 Gate；
- 高质量模板和 Validators；
- 跨框架映射；
- Skill Eval Dataset；
- 使用后能量化改善的案例；
- 活跃贡献者和可信维护。

因此长期维护重点不是持续写更多概念，而是持续把失败转成可复用工程资产。
