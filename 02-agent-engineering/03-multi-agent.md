## 6. Multi-Agent：先证明需要，再设计协作

### 核心判断

> Multi-Agent 的价值不来自“角色数量”，而来自职责、Context、Tool、评价标准或权限的真实差异，以及这些差异带来的质量、速度或可控性提升。

## 6.1 什么时候需要 Multi-Agent

满足以下一项仍不足以立即拆分，但可以作为信号：

- 单个 Agent 的 Instructions 和 Tool 集合过大，职责冲突。
- 任务能够拆成相对独立且可并行的子任务。
- 不同阶段需要完全不同的 Context 或安全 Policy。
- 需要独立 Reviewer 对执行 Agent 形成制衡。
- 不同 Specialist 需要不同模型、Tool、知识或成本配置。
- 用户需要在流程中与不同责任主体直接交互。
- 任务需要保留多种观点，而不是过早合并成一个答案。

不应该使用 Multi-Agent 的情况：

- 只是想让多个角色轮流说话。
- 一个 Agent 加几个 Tool 已经可以稳定完成。
- Task 无法独立验收，拆分后只增加沟通。
- 所有 Agent 使用相同 Context、Model、Instructions 和 Rubric。
- 系统没有 Trace、Termination 和成本控制。
- 真实瓶颈是数据或 Tool，而不是推理分工。

## 6.2 拆分 Agent 的五个依据

每个候选 Agent 都应至少在一个维度上有真实差异：

1. **Responsibility**：负责的结果不同。
2. **Context**：需要看到的信息不同。
3. **Tool / Permission**：能够调用的能力和权限不同。
4. **Model Strategy**：所需能力、延迟或成本不同。
5. **Evaluation**：完成质量的 Rubric 不同。

如果只换名字、人格和语气，通常不是工程意义上的 Multi-Agent。

## 6.3 Multi-Agent 常见角色

- `Triage / Router Agent`：分类、风险判断和入口路由。
- `Planner Agent`：Task Decomposition 与 Dependency。
- `Orchestrator / Supervisor`：分配、监控、Replan 和终止。
- `Specialist / Worker Agent`：完成某类专业任务。
- `Research Agent`：检索、查证和证据整理。
- `Tool Agent`：在受限权限下完成外部操作。
- `Critic / Reviewer Agent`：按 Rubric 检查结果。
- `Judge Agent`：比较多个候选并作出结构化选择。
- `Aggregator / Synthesizer`：合并结果、保留冲突并形成交付物。
- `Human Proxy`：将流程暂停并把控制权交回用户或运营人员。

角色不是越全越好。每增加一个 Agent，都增加一次 Context 设计、失败处理、成本、Trace 和 Eval 责任。

## 6.4 八种协作 Pattern

### Pattern A：Manager / Agents as Tools

中央 Manager 保持用户对话和最终答案所有权，把 Specialist 当作受限能力调用。

```text
User → Manager ─┬→ Research Agent
                ├→ Data Agent
                └→ Review Agent
              → Final Answer
```

适合：统一输出、统一 Guardrails、Specialist 任务边界清楚。

风险：Manager 成为瓶颈；汇总时丢失证据；Manager 的偏差传播到所有子任务。

OpenAI 官方把 `Agents as Tools` 与 `Handoffs` 作为两种核心 Orchestration 选择：前者由 Manager 保持最终回复所有权，后者把控制权交给 Specialist。[OpenAI：Orchestration and Handoffs](https://developers.openai.com/api/docs/guides/agents/orchestration)

### Pattern B：Handoff

当前 Agent 把对话或任务控制权转交给下一个 Agent。

```text
Triage Agent → Billing Agent → Human Review
```

适合：不同 Specialist 需要直接与用户交互，或流程存在清晰状态转移。

风险：对话历史膨胀；职责来回踢皮球；Handoff 后无人负责最终完成。

### Pattern C：Supervisor–Worker

Supervisor 负责分解、分配、监控、Replan 和 Termination；Worker 独立执行 Task。

适合：复杂任务、并发 Worker、任务依赖和集中调度。

风险：Supervisor 过度推理；Worker 状态不一致；任务颗粒度不合理。

### Pattern D：Router + Fan-out / Fan-in

Router 识别需要并行的工作，多个 Agent 独立执行，Aggregator 统一比较。

```text
Router → A ─┐
       → B ─┼→ Aggregator
       → C ─┘
```

适合：多来源研究、多市场比较、多候选方案、并行数据处理。

风险：重复工作、峰值成本、结果不可比较、Aggregator 抹平分歧。

### Pattern E：Peer Handoff / Swarm

没有固定中央 Manager，Agent 根据当前任务把控制权交给更合适的 Peer。

适合：职责边界清晰、路由动态、每个 Agent 可直接完成用户分支。

风险：循环 Handoff、全局 Goal 丢失、难以统一 Policy 和成本。

### Pattern F：Group Chat

多个 Agent 共享消息空间，由 Round Robin、Selector、规则或模型决定下一位发言者。

适合：协作本身需要互相读取观点、动态响应和讨论。

风险：Context 快速增长、观点趋同、重复发言、无法结束、对话热闹但没有 Artifact。

### Pattern G：Debate–Critic–Judge

多个 Agent 独立形成主张和证据，Critic 质疑，Judge 按 Rubric 比较。

适合：多方案评审、风险分析、保留分歧的决策支持。

风险：同模型同 Context 导致伪多样性；Judge 只偏好表达而非证据；Debate 成本超过收益。

### Pattern H：Blackboard / Shared State

Agent 不共享全部聊天，而是读写结构化工作区：

```text
Goal / Tasks / Facts / Unknowns / Evidence
Hypotheses / Conflicts / Artifacts / Decisions
```

适合：复杂 Artifact、多个 Specialist、需要恢复、审计和 UI 映射。

风险：State Schema 设计困难；并发冲突；低质量信息进入共享事实层。

## 6.5 Handoff Contract

高质量 Handoff 不应该只传一句“交给你了”，至少包含：

```text
handoff_id
from_agent
to_agent
reason
goal
task
known_facts
unknowns
assumptions
evidence_refs
allowed_tools
forbidden_actions
expected_output_schema
completion_criteria
budget
deadline
return_to
```

Handoff 需要同时定义失败路径：目标 Agent 不可用、拒绝任务、超时、权限不足或输出不合格时返回哪里。

## 6.6 Multi-Agent Context Engineering

三种常见策略：

1. **Full History**：实现简单，但成本和污染风险最高。
2. **Last Message / Summary**：成本低，但容易丢失证据和约束。
3. **Structured Handoff Package**：只传 Task、State、Evidence 和 Contract，最适合生产系统。

必须决定：

- Specialist 是否看到用户全部原话。
- 是否看到其他 Agent 的结论，还是先独立分析。
- 上游输出被标记为事实、假设还是候选意见。
- Tool Result 是否原样传递，还是只传证据引用。
- 敏感字段是否需要脱敏。

LangChain 官方在 Multi-Agent Handoff 文档中强调，Subgraph 之间必须显式控制 Message History；Context 传错会导致历史格式错误或无关信息膨胀。[LangChain：Handoffs](https://docs.langchain.com/oss/python/langchain/multi-agent/handoffs)

## 6.7 Termination：Multi-Agent 必须知道什么时候停

至少设置以下停止条件的组合：

- Goal 达成且通过 Reviewer。
- 所有 Required Task 完成。
- 最大 Agent Turn。
- 最大 Tool Call。
- Token / Cost Budget。
- Timeout。
- 连续 N 次没有新证据或 State 变化。
- 检测到循环 Handoff。
- 需要 Human Input。
- 外部取消。

AutoGen 当前提供按消息数、文本、Token、时间、Handoff、特定 Agent 和外部信号等多种 Termination Condition，说明“停止”本身就是 Team Runtime 的一等能力。[AutoGen：Termination](https://microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/tutorial/termination.html)

## 6.8 冲突、共识与汇总

不要要求所有 Agent 必须达成一致。Aggregator 应输出：

- 共识是什么。
- 分歧是什么。
- 分歧来自事实、价值、假设还是风险偏好。
- 每个观点的证据和置信基础。
- 哪个新信息可以消除分歧。
- 哪些决策必须交给用户。

## 6.9 Multi-Agent 专项风险

- `Role Collapse`：多个角色输出趋同。
- `Context Contamination`：错误在 Agent 间传播。
- `Responsibility Diffusion`：没有 Agent 对最终结果负责。
- `Conversation Loop`：反复 Handoff 或讨论。
- `Premature Consensus`：过早合并，丢失独立判断。
- `Tool Duplication`：多个 Agent 重复调用相同 Tool。
- `State Race`：并发写入覆盖或产生矛盾。
- `Cost Explosion`：并行、重试和长 Context 叠加。
- `Invisible Failure`：UI 只显示动画，不反映真实 Runtime。
- `Unverifiable Synthesis`：最终结果无法追溯到贡献和证据。

### 阶段 Gate：Multi-Agent 设计是否成立

- 能说明为什么单 Agent 或 Workflow 不够。
- 每个 Agent 至少在职责、Context、Tool、Model 或 Eval 上有真实差异。
- 协作拓扑与任务形态匹配。
- Handoff Contract、Shared State 和 Ownership 明确。
- 存在循环、成本、超时、审批和外部取消条件。
- 能通过对照实验验证 Multi-Agent 相比单 Agent 的收益。

---
