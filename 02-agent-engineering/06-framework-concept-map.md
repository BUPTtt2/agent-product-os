# Agent 抽象到 Framework 的概念映射

> 本表用于理解承载关系，不代替当前版本官方文档。框架变化前应重新核验。

| 抽象 | LangGraph | OpenAI Agents SDK | AutoGen AgentChat | CrewAI | Custom Runtime |
|---|---|---|---|---|---|
| Agent | Node / Runnable 内的模型决策单元 | `Agent` | Agent 类型 | Agent | 自定义决策组件 |
| Run Loop | Graph execution | Runner | Team / Runtime execution | Crew / Flow execution | 自定义 Loop |
| State | Graph State | Run context / session / application state | Message 与 Team state | Crew / Flow state | 数据库、状态机 |
| Tool | Tool node / callable | Function tool / hosted tool / MCP | Tool / Workbench | Tool | API、CLI、MCP adapter |
| Router | Conditional edge / routing node | Triage agent / agent-as-tool | Selector / custom routing | Manager / Flow routing | Policy / classifier |
| Handoff | Command / edge / state transition | Handoff primitive | Agent transfer / team interaction | Delegation / task routing | Handoff Contract |
| Fan-out | Send / parallel branches | Manager 调多个 agent-as-tool | Team / parallel orchestration | Tasks / crews / flows | Queue / DAG |
| Human-in-loop | Interrupt / resume | Application integration around run | Runtime events / application layer | Flow intervention | State transition / approval service |
| Checkpoint | Checkpointer | Session + application persistence | Runtime / team state persistence | Flow persistence | Event store / checkpoint DB |
| Termination | Conditional edge / terminal node | Final output, max turns, guardrail, application rule | Termination Condition | Task / Flow completion | Explicit state machine |
| Trace | LangSmith 或自建观测 | Built-in tracing | Logging / observability integration | Tracing / integrations | OpenTelemetry / custom event log |
| Guardrail | Node / edge / middleware | Input/output guardrail and application policy | Middleware / tool / agent policy | Guardrails / validation | Policy engine / authorization |

## 选择框架前先写的中立合同

- Agent Contract；
- Tool Contract；
- State Schema；
- Handoff Contract；
- Termination Conditions；
- Retry / Idempotency Policy；
- Human Approval Policy；
- Trace Event Schema；
- Eval Claim。

这些合同成立后，框架选择才是“用什么原语承载”，而不是让框架示例替你定义产品。

## 典型匹配

### LangGraph

当任务需要显式状态图、长任务暂停恢复、人工节点、复杂分支、并行和 Checkpoint 时更自然。代价是需要认真设计 State 和 Graph，而不是把任意对话都画成图。

### OpenAI Agents SDK

当主要模式是 Agent、Tool、Manager-as-Tools、Handoff、Guardrail 和 Trace，并希望保持较薄的 Orchestration 层时更直接。复杂业务状态仍需应用层负责。

### AutoGen AgentChat

适合探索多 Agent 对话、团队和可定制交互机制。生产使用时仍需补足明确的 State、权限、终止和业务审计。

### CrewAI

对角色、Task、Crew 和 Flow 的表达较直接，适合快速组织专业分工。需要避免把岗位角色直接等同于必要 Agent。

### Custom Runtime

当组织已有可靠 Workflow、事件、权限、队列和观测基础，或对性能、合规、状态语义有强控制要求时合理。必须评估自建 Checkpoint、Retry、Trace、Tool Registry 和升级成本。

## 迁移原则

- 领域 State 不使用框架专有对象作为唯一存储；
- Tool 输入输出保持独立 Schema；
- Trace 中保存业务事件，不只保存框架消息；
- Eval 从用户任务和外部结果出发；
- Framework Adapter 可替换，Capability Boundary 不随框架变化；
- 迁移前对相同 Eval Set、预算、模型和 Tool 做对照。
