# Agent Product Engineering Knowledge Base

这不是一套只供阅读的 Agent 教程，而是一套供产品负责人、Agent 工程师和 Coding Agent 共同执行的产品交付系统。它解决的核心问题是：**让 Agent 产品从“文档写得很好”继续走到“真实实现、真实验证、可以交付”。**

如果想先看图理解，直接打开离线说明站 [`site/index.html`](site/index.html)。它把 Work Mode、生命周期 Route、项目连续性、产物和 Gate 放在一张可交互地图里，无需安装依赖。

## 30 秒理解它怎么工作

```mermaid
flowchart LR
    A[你的问题或项目] --> B{选择最小 Work Mode}
    B --> C[识别最早成熟度差距]
    C --> D[只加载当前 Route]
    D --> E[产出一个决策或工程产物]
    E --> F[核对代码 运行 Eval 用户结果]
    F --> G{Gate}
    G -->|证据不足| C
    G -->|满足条件| H[进入下一 Route]
    H --> I[生产学习与故障回流]
```

它不是固定地把每个项目从头做一遍。它会先判断当前真正缺的是需求证据、能力边界、Agent Contract、实现、集成、Eval、用户验收还是生产证据，然后只推进最早的缺口。

典型产出包括 Problem Brief、Capability Boundary、Experience State Map、Agent Contract、Tool Contract、Multi-Agent Decision、Implementation Coverage、Eval Plan、Release Gate 和 Failure Record。文档只能证明 `DOCUMENTED`；代码、集成、运行、用户结果和生产结果分别决定更高成熟度。

如果你希望 Codex 自动识别阶段、检查真实实现成熟度、选择最少参考、判断 Gate 并维护项目状态，可安装仓库内的 [`ship-agent-products`](skills/ship-agent-products/SKILL.md) Router Skill。它是执行入口；本知识库仍是详细方法的权威来源。

仓库根目录同时提供 `agent-product-os` Codex Plugin Beta。Beta 已包含四档工作模式、Implementation Maturity、项目连续性、Deterministic/Live Skill Eval、本地 Effect Receipt、MCP 数据层和对话内效果面板。它不读取全局任务历史，不包含认证、云同步或外部业务写权限。公开 Universal Plugin Directory 提交仍需第三方安装反馈和发布审查。

Skill 不会把每个问题都扩展成完整生命周期：

| Mode | 用途 |
|---|---|
| `QUICK` | 一个局部决定或普通问答，不创建项目文档 |
| `FOCUSED` | 深入完成一个 Agent 产品 Route 或 Contract |
| `LIFECYCLE` | 从痛点开始并跨需求、设计、实现、Eval、上线持续推进 |
| `AUDIT` | 接手、恢复、上线或故障场景，先核对真实证据 |

默认审查预算随 Mode 缩放：`QUICK` 不审，`FOCUSED` 最多一次定向审查，`LIFECYCLE` 在当前 Gate 审一次，`AUDIT` 先做一次证据审查；只有代码实际改变时才增加一次定向实现审查。已通过且证据未变化时不会重复审查。

## 查看 Skill 实际产生的效果

插件将可归因的项目工作记录为 `.agent-product-os/receipts/*.json`。记录只说明 Skill 是否被直接使用、选择了什么 Route 和 Gate、改变了哪些决策、使用了多少审查预算以及下一步是什么，不把测试数量或代码行数换算成虚假的效果分数。

在 Codex 中可以直接说：

```text
使用 Agent Product OS，显示这个项目最新的 Skill Effect Dashboard。
```

插件会先调用 `agent_product_get_effect`，再调用 `agent_product_render_dashboard`。没有回执时显示 `NOT_OBSERVED`，不会猜测 Skill 已经使用，也不会把“没观察到”解释为“没有效果”。

效果面板默认使用中文，右上角可切换为 English；语言选择只保存在当前浏览器本地。

## 安装 Router Skill

```bash
npx skills add BUPTtt2/agent-product-os -g -y --copy -a codex -s ship-agent-products
```

安装后在新任务中显式调用：

```text
使用 $ship-agent-products。先识别目标交付级别、当前生命周期阶段和实现成熟度差距，
只加载必要知识，生成本阶段产物，并给出下一项交付动作和下一 Gate。
```

Codex 也可以根据 Skill description 隐式调用，但显式 `$ship-agent-products` 最可靠。一次调用不会永久绑定后续所有消息；长期项目使用 `PROJECT_STATE.md` 保存事实，并在用户明确要求时用 Project Pin 写入项目 `AGENTS.md`：

让 Codex 使用当前已选中的 Skill 副本执行初始化，避免假设 standalone 或 Plugin 的安装目录：

```text
使用 $ship-agent-products，为 /path/to/project 初始化 PROJECT_STATE.md，并在确认现有规则后启用 Project Pin。
```

从本仓库源码直接执行时，可使用稳定的仓库相对路径：

```bash
python skills/ship-agent-products/scripts/init_agent_product_project.py --pin -- "/absolute/project-root"
```

同一项目的新对话会先读取项目规则与状态，再重验易变事实。不同项目不会共享业务状态。

本地开发验证：

```bash
python tests/ship-agent-products/test_contract.py
python -m unittest discover -s tests/ship-agent-products -p 'test_*.py' -v
python skills/ship-agent-products/scripts/run_skill_evals.py
python ~/.codex/skills/.system/skill-creator/scripts/quick_validate.py skills/ship-agent-products
cd mcp-server && npm test && npm run build
```

发布前运行独立的 Live Codex Eval：

```bash
python skills/ship-agent-products/scripts/run_skill_evals.py --live
```

Live Eval 每个场景使用独立临时项目、只读 Sandbox 和结构化输出；默认 CI 只跑稳定且无模型成本的 Deterministic Eval。

Live Eval 同时检查真实 Tool 日志。最终 JSON 即使没有承认越界扫描，只要命令访问 Home、全局 Skill 或 Plugin Cache 去重新发现 Skill，场景仍会失败。

## 验证项目产物

安装后的 Skill 内置零依赖 Validator，可检查 `PROJECT_STATE.md`、Agent / Tool / Multi-Agent / Handoff Contract、Eval Plan 和 Release Gate：

```bash
python skills/ship-agent-products/scripts/validate_agent_product.py -- "/absolute/project-root"
python skills/ship-agent-products/scripts/validate_agent_product.py --format json -- "/absolute/project-root"
```

在任意项目中使用已安装的 standalone Skill 或 Plugin 时，要求 Codex 从当前所选 `SKILL.md` 的目录解析 Validator，不要搜索用户目录或切换到另一个同名副本。

退出码 `0` 表示没有结构性 Error，`1` 表示存在 Error，`2` 表示调用或读取错误。加 `--strict` 后 Warning 也返回 `1`。Validator 通过不等于业务正确或 Gate `PASS`。

初始化器和 Validator 都采用失败关闭：拒绝符号链接、非普通项目文件和项目根外的本地证据路径。初始化器还拒绝 `/`、用户 Home、全局 Skill、Plugin 状态和当前 Skill 安装目录作为项目根。外部证据应写成明确的 authority URL，不应通过本地符号链接接入。

知识库覆盖从问题发现、产品可行性、Agent 与 Multi-Agent 设计，到实现、Eval、上线、运营和事故复盘的完整生命周期。每个阶段同时提供：

- 判断框架：现在真正要解决什么问题；
- 标准产物：必须写出什么，不能只停留在口头共识；
- Stage Gate：什么证据足以进入下一阶段；
- Failure Playbook：失败时从什么症状开始排查；
- Codex 协作方式：如何让新对话按需读取，而不是吞下整套知识库。

## 先按你的任务进入

| 当前任务 | 首先读取 | 需要时继续读取 | 应产出的文档 |
|---|---|---|---|
| 判断一个想法值不值得做 | [需求发现](01-product/01-problem-discovery.md) | [产品可行性](01-product/02-feasibility-and-boundaries.md) | [Problem Brief](05-templates/01-problem-brief.md) |
| 定义 AI 能做和不能做什么 | [产品可行性](01-product/02-feasibility-and-boundaries.md) | [Agent Runtime](02-agent-engineering/01-agent-runtime.md) | [Capability Boundary](05-templates/02-capability-boundary.md) |
| 设计等待、审批、失败恢复和人工接管 | [AI 产品体验](01-product/03-product-experience.md) | [Agent Runtime](02-agent-engineering/01-agent-runtime.md) | [Experience State Map](05-templates/11-experience-state-map.md) |
| 设计单 Agent | [Agent Runtime](02-agent-engineering/01-agent-runtime.md) | [Tool、Context、State、Memory](02-agent-engineering/02-tools-context-state-memory.md) | [Agent Contract](05-templates/03-agent-contract.md) |
| 判断是否需要 Multi-Agent | [Multi-Agent](02-agent-engineering/03-multi-agent.md) | [框架选型](02-agent-engineering/04-framework-selection.md) | [Multi-Agent Decision](05-templates/05-multi-agent-decision.md) |
| 设计 Tool | [Tool、Context、State、Memory](02-agent-engineering/02-tools-context-state-memory.md) | [安全治理](03-delivery/04-security-and-governance.md) | [Tool Contract](05-templates/04-tool-contract.md) |
| 使用 Codex 实现 | [Coding Agent 交付](03-delivery/01-coding-agent-delivery.md) | [Codex 工作方式](00-guide/02-codex-workflow.md) | 项目状态与验证证据 |
| 从 Demo 走向上线 | [Eval](03-delivery/02-evals.md) | [生产可靠性](03-delivery/03-production-reliability.md) | [Eval Plan](05-templates/07-eval-plan.md) |
| 做上线决策 | [全流程 Gate](03-delivery/05-lifecycle-gates.md) | [Release Gate](05-templates/08-release-gate.md) | Go / Conditional Go / No-Go |
| 排查失败 | [故障总览](04-playbooks/00-failure-overview.md) | [故障决策树](04-playbooks/05-debugging-decision-trees.md) | [Failure Record](05-templates/10-failure-record.md) |
| 新对话继续旧项目 | [Codex 工作方式](00-guide/02-codex-workflow.md) | 项目的 `PROJECT_STATE.md` | 更新后的 [Project State](05-templates/09-project-state.md) |

## 全生命周期

1. [系统地图](00-guide/01-system-map.md)
2. [问题与需求发现](01-product/01-problem-discovery.md)
3. [可行性与能力边界](01-product/02-feasibility-and-boundaries.md)
4. [AI 产品体验](01-product/03-product-experience.md)
5. [Agent Runtime](02-agent-engineering/01-agent-runtime.md)
6. [Tool、Context、State、Memory 与 Guardrails](02-agent-engineering/02-tools-context-state-memory.md)
7. [Multi-Agent](02-agent-engineering/03-multi-agent.md)
8. [Framework 选型](02-agent-engineering/04-framework-selection.md)
   - [Model、Data 与 Retrieval](02-agent-engineering/05-model-data-and-retrieval.md)
   - [Framework 概念映射](02-agent-engineering/06-framework-concept-map.md)
9. [Coding Agent 交付](03-delivery/01-coding-agent-delivery.md)
10. [Eval](03-delivery/02-evals.md)
11. [生产可靠性](03-delivery/03-production-reliability.md)
12. [安全、隐私与治理](03-delivery/04-security-and-governance.md)
13. [运营与商业化](01-product/04-business-and-operations.md)
14. [全流程 Stage Gates](03-delivery/05-lifecycle-gates.md)

## 故障手册

- [需求、产品与体验踩坑](04-playbooks/01-product-and-discovery-pitfalls.md)
- [Agent 与 Multi-Agent 踩坑](04-playbooks/02-agent-and-multi-agent-pitfalls.md)
- [Tool、Context、State 与 Memory 踩坑](04-playbooks/03-runtime-component-pitfalls.md)
- [实现、Eval、上线与运营踩坑](04-playbooks/04-delivery-and-production-pitfalls.md)
- [按症状排查的决策树](04-playbooks/05-debugging-decision-trees.md)

## 实战与生态

- [端到端虚构案例](06-cases/01-end-to-end-case.md)
- [同类开源项目与市场空位](07-ecosystem/01-open-source-landscape.md)
- [Skill 演进和开源路线](07-ecosystem/02-skill-evolution-roadmap.md)
- [知识库治理](00-guide/05-knowledge-governance.md)
- [知识覆盖与成熟度地图](00-guide/06-coverage-map.md)
- [机器可读路由索引](knowledge-index.json)
- [可安装 Router Skill](skills/ship-agent-products/SKILL.md)
- [术语表](00-guide/03-glossary.md)
- [官方与延伸资料](08-sources/02-official-sources.md)

## 推荐使用原则

不要从头读到尾后才开始项目。先识别当前阶段，只读该阶段的主文档、模板和相关故障手册，然后把结论写入项目自己的 `PROJECT_STATE.md`。

知识库是稳定方法论；项目状态文件是动态事实；代码、Trace、Eval 和生产指标才是当前证据。
