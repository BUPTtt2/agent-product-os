## 10. 上线可靠性：Agent Runtime 必须面对真实失败

### 10.1 生产架构的基本分层

```text
Client / UI
    ↓
API & Auth
    ↓
Session / Business Runtime
    ↓
Agent Orchestrator
    ├── Model Gateway
    ├── Tool Gateway
    ├── Retrieval / Memory
    ├── Guardrails / Approval
    └── Trace / Eval
    ↓
Databases / Queues / External Systems
```

将 Agent Framework 直接当作整个后端，会把业务身份、权限、幂等和可靠性责任混在模型循环里。

### 10.2 Model Gateway

统一管理：

- Model Routing
- Timeout
- Retry
- Rate Limit
- Circuit Breaker
- Fallback
- Token Budget
- Prompt Version
- Provider Error Mapping
- Usage Accounting

低成本模型适合分类、抽取和简单结构化；复杂推理按需升级。Fallback 不应假装与主模型质量相同，应在 Trace 和必要的 UI 中标记降级。

### 10.3 Retry、Idempotency 与 Side Effect

重试前区分：

- 请求未发送。
- 外部系统已执行，但响应丢失。
- 部分资源成功。
- 结果可安全覆盖。
- 结果不可逆。

写 Tool 使用 Idempotency Key；Runtime 保存 External Effect ID；恢复时先查询真实外部状态，再决定是否重试。

### 10.4 Checkpoint 与 Event Sourcing

Checkpoint 保存某一安全恢复点的完整 State；Event Log 记录导致 State 变化的事件。两者结合可以支持：

- 页面刷新恢复
- Worker 重启恢复
- 人工审批后继续
- 失败定位
- Replay
- Audit

不要在 Agent 正在并发修改 State 时随意快照。AutoGen 官方也提醒，Team 运行过程中保存 State 可能不一致，建议在停止或稳定边界保存。[AutoGen：Managing State](https://microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/tutorial/state.html)

### 10.5 可观测性三层

#### Infrastructure Metrics

- CPU、Memory、Queue、DB、网络、错误率。

#### Agent Runtime Metrics

- Model Call、Tool Call、Step、Token、Handoff、Retry、Timeout、Budget。

#### Product Outcome Metrics

- Task Success、用户纠错、审批、放弃、复用、留存和真实业务结果。

Trace 必须通过 `trace_id / session_id / task_id / user_id / agent_id / tool_run_id` 关联各层，否则只能看到模型很忙，却不知道产品是否成功。

### 10.6 SLO 与错误预算

为 Agent 产品定义：

- Availability
- Task Completion Rate
- P95 First Response
- P95 Task Completion Time
- Recovery Success Rate
- Maximum Duplicate Side Effect
- Maximum Unsupported Claim Rate
- Cost per Successful Task

SLO 应以成功任务为中心，而不只是 API 200 比例。

### 10.7 灰度与回滚

- Internal Dogfood
- Feature Flag
- Shadow Mode
- Small Cohort
- Canary
- Progressive Rollout
- Full Release

模型、Prompt、Tool Schema、RAG Index 和 Runtime 都需要版本。回滚不仅是回滚代码，还要考虑正在运行的 Session 与 State Schema 是否兼容。

### 阶段 Gate：系统是否可上线

- Model、Tool、State 和 Prompt 均可版本化追踪。
- 写操作支持幂等、审批和审计。
- 关键阶段有 Checkpoint，恢复流程已测试。
- 有针对模型与外部系统的 Timeout、Retry、Circuit Breaker 和 Fallback。
- SLO、告警、值班和回滚责任明确。
- 灰度能限制影响范围。

---
