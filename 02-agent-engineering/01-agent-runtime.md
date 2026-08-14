## 4. Agent 工程基础：把 Agent 看成 Runtime 中的决策单元

### 4.1 一个 Agent 的完整构成

| 组件 | 作用 | 常见风险 |
|---|---|---|
| `Goal` | 说明最终要达成什么 | 目标模糊或多个目标冲突 |
| `Instructions` | 角色、原则、边界和决策策略 | 过长、矛盾、无法验证 |
| `Model` | 理解、推理、规划和生成 | 能力、延迟、成本和漂移 |
| `Context` | 当前推理能看到的信息 | 过多、缺失、污染、越权 |
| `State` | 跨步骤保存任务事实和进度 | 与消息历史混淆、并发覆盖 |
| `Memory` | 跨 Session 保存可复用信息 | 写入错误、过期、隐私风险 |
| `Tool` | 查询或改变外部环境 | 参数错误、权限、重复副作用 |
| `Guardrails` | 输入、输出、Tool 与权限检查 | 只做文本审查，忽略动作风险 |
| `Runtime` | 运行 Agent Loop、调度和恢复 | 无停止条件、不可重放 |
| `Trace` | 记录每一步决策和事件 | 敏感信息泄漏、无法关联业务结果 |
| `Eval` | 判断系统是否完成任务 | 只评最终文本，忽略过程和副作用 |

OpenAI 官方将 Agent 描述为能够规划、调用 Tool、跨 Specialist 协作并保留足够 State 以完成多步骤工作的应用；其 SDK 文档也把 Agent Loop、Orchestration、Guardrails、State、Observability 和 Eval 分成不同能力面。[OpenAI Agents SDK](https://developers.openai.com/api/docs/guides/agents)

### 4.2 Agent Loop

一个简化循环是：

```text
Goal
  ↓
Observe current State and environment
  ↓
Decide next Action
  ↓
Call Tool / Ask user / Delegate / Finish
  ↓
Record Observation and update State
  ↓
Check completion, risk and stopping conditions
```

可靠 Agent Loop 必须回答：

- 当前 Goal 是什么？
- 哪些事实已经确认？
- 下一步 Action 为什么合理？
- Action 是否在权限和预算内？
- Observation 是否可信？
- State 更新是否幂等？
- 如何判断完成、阻塞或失败？

### 4.3 Goal、Task、Plan 与 Action

- `Goal`：最终期望状态，例如“形成可审计的供应商风险报告”。
- `Task`：可分配、可验收的工作单元，例如“核对三家供应商的交付记录”。
- `Plan`：Task 的顺序、依赖、负责人和停止条件。
- `Action`：一次具体 Tool 调用、Handoff、提问或状态更新。

常见错误是把 Plan 写成自然语言愿望清单，没有 Task ID、Dependency、Expected Output 和 Completion Criteria。

### 4.4 常见单 Agent 形式

#### Reactive / ReAct Agent

模型循环执行 Reason–Act–Observe。适合步骤无法预先枚举、每次 Tool 结果都会改变下一步判断的任务。风险是重复调用、目标漂移和无限循环，因此必须设置 Step、Token、时间和费用上限。

#### Router Agent

负责识别意图、风险和复杂度，并路由到普通回答、固定 Workflow、单 Agent、Multi-Agent 或人工服务。Router 是成本与体验控制层，不应承担复杂业务推理。

#### Planner–Executor Agent

Planner 生成结构化 Plan，Executor 按任务执行；当 Observation 与假设不一致时触发 Replan。适合长任务，但必须防止错误 Plan 被机械执行。

#### Critic / Reviewer Agent

根据 Rubric 检查证据、约束、格式和遗漏。Reviewer 应尽量使用独立 Context 和确定性检查，避免与生成 Agent 共享同一种偏差。

#### Stateful Long-running Agent

拥有 Session、Checkpoint、外部持久化和恢复机制，适合等待审批、外部任务或长时间执行。关键不在“记住聊天”，而在精确恢复业务状态。

#### Background Agent

由 Job、Queue 或 Event 触发，不要求用户一直保持在线。必须提供 Progress、Cancellation、Timeout、Retry、Partial Result 和通知机制。

### 4.5 自主程度不是开关

可以划分五级：

| 等级 | Agent 权限 | 典型产品形态 |
|---|---|---|
| L0 | 只生成内容 | 草稿、总结、建议 |
| L1 | 只读 Tool | 检索、分析、报告 |
| L2 | 生成 Plan，人工选择 | Copilot、决策支持 |
| L3 | 低风险写操作自动执行，高风险审批 | 业务 Agent |
| L4 | 在预算和 Policy 内长期自主运行 | Background / Operations Agent |

自主程度应由错误成本、可逆性、可观测性和用户信任决定，而不是模型能力决定。Anthropic 的相关研究也强调，Autonomy 是模型行为、用户监督和产品设计共同形成的部署属性，而不是模型的固定标签。[Anthropic：Measuring Agent Autonomy](https://www.anthropic.com/research/measuring-agent-autonomy)

### 阶段 Gate：一个 Agent 是否被定义清楚

- Goal、Task、Plan、Action 和 Completion Criteria 已分开。
- Context、State 与 Memory 的边界明确。
- 每个 Tool 的权限、错误和副作用清楚。
- 自主等级与风险相匹配。
- 存在 Step、时间、Token、费用和循环停止条件。
- Trace 能将一次业务任务关联到模型、Tool 和状态变化。

---
