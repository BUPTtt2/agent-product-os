# `ship-agent-products` v0.2 Operational Validator Design

## 目标

为 Router Skill 增加一个零第三方依赖、可在本地和 CI 中重复运行的 Validator。它负责发现 Agent 产品工程产物，检查结构完整性、显式证据字段和跨 Contract 引用一致性，输出可操作的诊断；它不判断需求是否真实、架构是否优秀或产品是否应该上线。

## 方案比较

### 方案 A：单文件 Python CLI + 内置规则注册表（采用）

- 优点：零安装成本；可随 Skill 分发；规则、诊断和退出码可测试；适合 Codex 直接执行。
- 代价：Markdown 解析只覆盖本项目模板约定，不试图实现完整 Markdown AST。

### 方案 B：只用正则和 Shell 检查

- 优点：实现很小。
- 缺点：难以提供稳定错误码、JSON 输出、表格空行判断和跨文件引用检查；后续演进成本高。

### 方案 C：Schema 驱动的通用 Policy Engine

- 优点：扩展性最大。
- 缺点：v0.2 需要先设计 DSL、Schema 版本和插件机制，明显超出当前验证需求。

采用方案 A。规则定义保持数据化，但不提前抽象成公开 DSL。

## 用户入口

脚本位置：

```text
skills/ship-agent-products/scripts/validate_agent_product.py
```

命令：

```bash
python skills/ship-agent-products/scripts/validate_agent_product.py <project-or-artifact-path>
python skills/ship-agent-products/scripts/validate_agent_product.py <path> --format json
python skills/ship-agent-products/scripts/validate_agent_product.py <path> --strict
```

默认扫描目标目录中的已知产物；传入单个 Markdown 文件时只验证该文件。默认忽略 `.git`、构建目录、依赖目录和隐藏缓存。

## 输出契约

每条诊断包含：

- `code`：稳定的机器可读错误码；
- `severity`：`error`、`warning` 或 `info`；
- `artifact`：产物类型；
- `path`：文件路径；
- `location`：Heading、字段或表格名称；
- `message`：问题是什么；
- `remediation`：最小修正动作。

文本输出面向人阅读；JSON 输出包含 `schema_version`、扫描摘要和完整诊断数组。

退出码：

- `0`：没有 Error；
- `1`：存在 Error；
- `2`：调用错误、路径不存在或文件无法读取。

`--strict` 将 Warning 计入失败退出码，但不改变诊断自身的 Severity。

## 产物发现

优先使用文件名识别：

- `PROJECT_STATE.md`
- `problem-brief.md`
- `capability-boundary.md`
- `experience-state-map.md`
- `agent-contract*.md`
- `tool-contract*.md`
- `multi-agent-decision.md`
- `handoff-contract*.md`
- `eval-plan.md`
- `release-gate.md`
- `failure-record*.md`

文件名不匹配时，用一级标题识别仓库模板派生文件。无法识别的 Markdown 不报错、不纳入分母。

## 验证层级

### 1. 通用结构

所有已识别产物检查：

- 必需 Heading 存在且不重复；
- 必需字段存在；
- 必填字段不是空白、模板占位符或仅有冒号；
- 必需表格至少有一条非空数据行；
- 状态枚举合法；
- 路径和链接只检查本地目标是否存在，不访问网络。

### 2. `PROJECT_STATE.md`

Error：

- 缺少当前阶段、当前 Gate、更新时间或权威材料入口；
- `Current Fact` 行没有证据或核验时间；
- Open Risk 没有严重度、处理动作或阻塞 Gate；
- 没有下一条最短验证路径。

Warning：

- 只有 Historical Evidence，却把 Gate 标记为 `PASS`；
- 新对话提示没有要求重新核验易变事实；
- Current Evidence 字段只写“已完成”“通过”等不可定位陈述。

### 3. Contract 结构

- Agent Contract：Identity、输入输出、Tool 权限、State 权限、预算、终止、Guardrails、Evidence、Eval。
- Tool Contract：Schema、前置权限、Side Effect、幂等、失败语义、审批、回滚、审计、Contract Test。
- Multi-Agent Decision：单 Agent / Workflow 基线、失败证据、拆分依据、Agent Catalog、协作合同、终止、预算、对照实验、最终选择。
- Handoff Contract：Envelope、Payload、Acceptance、Completion，以及任务、事实来源、Unknown、权限、预算、完成判据和最终责任。
- Eval Plan：能力 Claim、系统版本、Baseline、Dataset、Metrics、Grading、Release Policy。
- Release Gate：版本、环境、回滚版本、Evidence Checklist、灰度、Kill Switch、告警、On-call、人工接管、风险接受和决策。

### 4. 跨 Contract 一致性

只有相关文件同时存在时才检查：

- Agent Contract 中声明的 Tool 名称，应能匹配一个 Tool Contract；未匹配为 Warning，因为 Tool 可能来自外部平台。
- Agent Contract 声明可调用 Agent 或可接收 Handoff 时，应存在 Handoff Contract；缺失为 Error。
- Multi-Agent Decision 选择 `Multi-Agent` 时，应存在 Agent Catalog 的非空行和 Handoff Contract；缺失为 Error。
- Multi-Agent Decision 选择 `Single Agent` 或 `Workflow` 时，不强制 Handoff Contract。
- Release Gate 引用 Agent、Multi-Agent 或 Eval 证据时，只检查对应文档路径可定位，不判断证据质量。

## 明确不做

- 不用 LLM 给文档内容打分。
- 不根据关键词推断项目“应该”采用 Multi-Agent。
- 不把字段填满等同于 Gate 通过。
- 不读取凭证、生产数据或外部系统。
- 不自动修改用户文档。
- 不实现通用 Markdown Linter 或可配置 Policy DSL。

## Skill 行为变化

`SKILL.md` 增加一个短小的验证步骤：在产生或更新阶段产物后运行 Validator；根据退出码读取诊断，修正文档结构或把未解决项写入 `PROJECT_STATE.md`。Skill 必须继续独立判断业务证据边界，不能把 Validator 的成功描述为 Gate `PASS`。

## 测试设计

使用标准库 `unittest` 和临时目录，不使用 Mock 替代文件行为。

测试夹具覆盖：

1. 完整 `PROJECT_STATE.md` 返回 `0`；
2. 缺证据和核验时间返回稳定错误码；
3. 只有 Historical Evidence 且 Gate 为 `PASS` 产生 Warning；
4. Multi-Agent 选择成立但缺 Handoff 返回 Error；
5. Single Agent 决策不要求 Handoff；
6. Agent 引用不存在 Tool Contract 产生 Warning；
7. 空模板表格不会被当作有效数据；
8. JSON 输出满足固定 Schema；
9. `--strict` 对 Warning 返回 `1`；
10. 路径不存在返回 `2`；
11. 未识别 Markdown 被安全忽略；
12. 仓库现有模板和 Skill assets 自身可被扫描而不崩溃。

TDD 顺序为：先为一个行为写失败测试并确认失败原因，再写最小实现；每个行为完成后运行全套测试。

## 交付与版本关系

v0.2 从 `agent/ship-agent-products-v0-1` 分支创建，Draft PR 以 v0.1 分支为 Base，形成可独立审阅的 stacked PR。v0.1 合并后再把 v0.2 的 Base 改为 `main`；本轮不合并任何 PR。
