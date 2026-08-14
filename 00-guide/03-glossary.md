## 15. 术语表

| 术语 | 含义 |
|---|---|
| Agent | 根据目标和环境反馈动态决定行动、使用 Tool 并持续执行的系统 |
| Agent Loop | Observe、Decide、Act、Update、Check 的循环 |
| Workflow | 由代码预定义执行路径的流程 |
| Model | 完成理解、推理、规划和生成的基础模型 |
| Instructions | Agent 的目标、角色、边界和行为规则 |
| Prompt | 一次模型调用的输入组织，不等同于完整 Agent |
| Tool | Agent 可调用的查询或执行能力 |
| Tool Calling | 模型选择 Tool 并生成结构化参数的机制 |
| MCP | Model Context Protocol，连接 Tool、Resource 与模型客户端的标准协议 |
| Context | 当前一步推理允许看到的信息 |
| Context Engineering | 选择、组织、裁剪和隔离 Context 的工程 |
| State | 跨步骤保存的任务事实、进度和业务状态 |
| Memory | 跨步骤或跨 Session 可复用的信息 |
| RAG | Retrieval-Augmented Generation，检索增强生成 |
| Guardrails | 输入、计划、Tool、输出和权限的检查与阻断机制 |
| Runtime | 执行 Agent Loop、调度、持久化和恢复的运行环境 |
| Session | 一次可持续和恢复的用户任务实例 |
| Checkpoint | 可安全恢复的 State 快照 |
| Event | 导致或描述状态变化的运行事件 |
| Trace | 对模型、Tool、Handoff 和状态变化的完整记录 |
| Eval | 对 Agent 能力、过程和结果的系统性评测 |
| Rubric | 明确的评分维度和标准 |
| Ground Truth | 可作为判断依据的真实结果或权威事实 |
| Hallucination | 模型生成无依据或错误内容 |
| ReAct | Reason–Act–Observe 循环模式 |
| Planner–Executor | 规划与执行分离的 Agent Pattern |
| Router | 负责分类、复杂度判断和路径选择的 Agent 或规则节点 |
| Orchestrator | 负责协调 Agent、Task、依赖和执行流程的组件 |
| Supervisor | 负责分解、分配、监控、Replan 和终止的 Agent |
| Worker / Specialist | 完成特定专业 Task 的 Agent |
| Handoff | 将控制权或任务所有权转交给另一个 Agent |
| Agents as Tools | Manager 将 Specialist 作为受限 Tool 调用的模式 |
| Group Chat | 多个 Agent 在共享消息空间协作的模式 |
| Swarm | Peer Agent 通过动态 Handoff 协作的拓扑 |
| Blackboard | 多 Agent 通过共享结构化 State 协作的模式 |
| Fan-out / Fan-in | 并行拆分任务后再聚合结果 |
| Human-in-the-loop | 人在关键节点补充、纠错、审批、选择或接管 |
| Idempotency | 同一操作重复执行不会产生重复副作用 |
| Circuit Breaker | 连续失败后临时停止调用，避免故障扩大 |
| Fallback | 主模型或 Tool 不可用时使用降级方案 |
| SLO | Service Level Objective，服务质量目标 |
| Golden Path | 最重要、最典型的完整用户成功路径 |
| Canary | 对小比例真实流量进行灰度发布 |
| Skill | 一类任务的可复用方法、资料、脚本和验收标准 |

---
