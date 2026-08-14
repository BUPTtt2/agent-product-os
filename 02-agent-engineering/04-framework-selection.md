## 7. Agent Framework 选型：先选 Pattern，再选框架

### 7.1 选型问题

不要先问“LangGraph 还是 CrewAI”，先回答：

1. 执行路径是确定性为主，还是模型动态决定？
2. 是否需要持久 State、Checkpoint 和 Resume？
3. 是否存在复杂分支、循环、并发和 Join？
4. 是 Manager、Handoff、Group Chat 还是自定义 Graph？
5. UI 是否需要订阅细粒度 Event？
6. 是否需要跨小时或跨天运行？
7. 权限、审批、审计和幂等由谁保证？
8. 团队愿意承担多少框架抽象和运维成本？

### 7.2 Native SDK / 自定义 Loop

直接使用模型 SDK、Tool Calling 和业务代码实现 Agent Loop。

适合：

- 单 Agent 或简单 Manager。
- 流程短、State 简单。
- 团队希望完全控制抽象。
- 现有业务框架已经承担队列、状态和权限。

优点是透明、依赖少；缺点是 Trace、Checkpoint、Resume、Handoff 和 Eval 集成需要自己建设。

### 7.3 OpenAI Agents SDK

官方当前将其定位为代码优先的 Agent SDK，覆盖 Agent Loop、Tool、Orchestration、Handoff、Guardrails、State、Observability 和 Eval，并支持 Python 与 TypeScript。[OpenAI Agents SDK](https://developers.openai.com/api/docs/guides/agents)

适合：

- 希望使用较少抽象快速实现 Agent。
- 主要采用 Manager / Agents as Tools 或 Handoff。
- 需要 Guardrails、Tracing 和可恢复运行结果。
- 服务端自行拥有 Tool、存储、审批和产品逻辑。

不应误解为完整产品 Runtime：Session 数据模型、业务状态机、权限、事件存储、幂等和前端协议仍需应用层负责。

### 7.4 LangGraph

LangGraph 适合显式 StateGraph、条件路由、循环、并发、Subgraph、Checkpoint 和 Human-in-the-loop。它的优势不是“自动生成更多 Agent”，而是把 Agent 与确定性节点组织成可检查的有状态图。

适合：

- 复杂、长时间、可恢复流程。
- UI 需要映射真实 Node 与 State 事件。
- 需要自定义 Supervisor、Handoff 和 Shared State。
- 需要把 Agent 节点嵌入业务 Workflow。

代价：

- 需要认真设计 State Schema、Reducer、Node Contract 和恢复语义。
- Graph 复杂后仍要控制可理解性。
- 框架不会替你解决业务幂等、权限和错误产品设计。

LangChain 当前的 Multi-Agent 指南主要呈现 Subagents、Handoffs、Skills 与 Router 等协作方式，并建议用 LangGraph 构建自定义确定性与 Agentic 混合流程。[LangGraph：Multi-Agent](https://langchain-ai.github.io/langgraph/tutorials/multi_agent/multi-agent-collaboration/)

### 7.5 AutoGen AgentChat

AutoGen 更擅长以 Agent Message 和 Team 为中心的协作。当前官方 Team 包括：

- `RoundRobinGroupChat`
- `SelectorGroupChat`
- `Swarm`
- `GraphFlow`（官方标记为实验能力）

GraphFlow 支持 Sequential、Parallel Fan-out、Conditional Branch、Join 和带退出条件的 Loop。[AutoGen：Teams](https://microsoft.github.io/autogen/stable/reference/python/autogen_agentchat.teams.html)

适合：

- Group Chat、Debate、动态 Speaker Selection。
- 研究型和实验型 Multi-Agent。
- 需要快速比较不同 Team Pattern。
- Human Proxy 与消息驱动协作。

重点风险：Context 增长、Speaker Selection、Termination、State Persistence 和对话产生了很多文本但没有稳定 Artifact。

### 7.6 CrewAI

CrewAI 将 `Crew` 与 `Flow` 分开：Crew 偏角色、Task 和自主协作；Flow 偏事件驱动、路由、State、持久化和恢复。官方当前文档列出 Sequential、Hierarchical 和 Hybrid Process，并提供 Guardrails、Callbacks 与 Human-in-the-loop。[CrewAI Documentation](https://docs.crewai.com/)

适合：

- 角色和 Task 明确的业务自动化。
- 快速搭建研究、内容、分析等 Agent Team。
- 希望用 Flow 约束 Crew 的执行阶段。

当产品需要非常细粒度的 Event、复杂 State Migration、前端实时映射或自定义恢复协议时，仍需评估额外 Runtime。

### 7.7 Custom Runtime

当产品要求超过框架默认抽象，应让 Framework 只负责 Agent Execution，外层由 Custom Runtime 管理：

- Session 与 Business State Machine
- Event Store 与 Replay
- Queue、Scheduler 与 Worker
- Permission 与 Tenant Isolation
- Approval 与 Human Task
- Idempotency 与 Ownership
- Model Router 与 Cost Budget
- Trace、Metrics 与 Audit
- SSE / WebSocket 与前端协议
- Rollback、Recovery 与 Dead Letter Queue

### 7.8 选型矩阵

| 需求 | Native SDK | OpenAI Agents SDK | LangGraph | AutoGen | CrewAI | Custom Runtime |
|---|---:|---:|---:|---:|---:|---:|
| 简单 Tool Agent | 高 | 高 | 中 | 中 | 中 | 低 |
| Manager / Handoff | 中 | 高 | 高 | 高 | 高 | 高 |
| 复杂 StateGraph | 低 | 中 | 高 | 中 | 中 | 高 |
| Group Chat / Debate | 低 | 中 | 中 | 高 | 高 | 中 |
| Checkpoint / Resume | 自建 | 中 | 高 | 中 | 中 | 高 |
| UI 细粒度事件映射 | 自建 | 中 | 高 | 中 | 中 | 高 |
| 快速角色化原型 | 中 | 高 | 中 | 高 | 高 | 低 |
| 业务权限与幂等 | 自建 | 自建 | 自建 | 自建 | 自建 | 高 |
| 学习和调试成本 | 低 | 低–中 | 中–高 | 中 | 低–中 | 高 |

### 7.9 推荐决策顺序

```text
普通代码能完成？ → 用普通代码
固定路径占多数？ → Workflow
单 Agent + Tool 能完成？ → 保持单 Agent
需要专业分工？ → 选择 Multi-Agent Pattern
需要有状态图与恢复？ → LangGraph 或 Custom Runtime
需要 Team Conversation？ → AutoGen / CrewAI
需要轻量 Manager / Handoff？ → Agents SDK
业务要求特殊？ → Framework + Custom Runtime
```

### 阶段 Gate：框架选型是否合理

- 已先确定 Pattern、State 和恢复要求。
- 有一个不使用复杂框架的基线方案。
- 选型比较了控制、持久化、观测、成本和团队能力。
- 清楚哪些责任属于框架，哪些必须由产品 Runtime 承担。
- 已用一个代表性流程验证暂停、恢复、错误和 UI Event。

---
