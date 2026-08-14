## 5. Tool、Context、State、Memory 与 Guardrails

## 5.1 Tool 不是“插件列表”，而是能力与风险的边界

一个生产级 Tool Contract 至少包含：

```text
Name
Description
Input Schema
Output Schema
Required Permissions
Side Effects
Timeout
Retry Policy
Idempotency Key
Error Codes
Evidence / Source Metadata
Approval Policy
```

### 5.1.1 Tool Description 决定模型能否正确选择

描述要明确：

- Tool 解决什么问题。
- 什么情况下不应该使用。
- 输入字段的单位、格式和约束。
- 返回结果中哪些字段是事实、状态或错误。
- 调用是否产生外部副作用。

不要把多个含义不同的动作塞进一个万能 Tool，也不要暴露大量当前任务无关的 Tool。Tool 太多会增加选择错误和 Prompt Injection 的攻击面。

### 5.1.2 Read Tool 与 Write Tool 必须分层

- `Read Tool`：查询、搜索、读取文档、获取状态。
- `Draft Tool`：生成待提交内容，不产生业务写入。
- `Write Tool`：创建、修改、发送、删除或触发外部动作。
- `Irreversible Tool`：付款、发布、设备升级、删除关键数据等难以撤销的动作。

不同层级对应不同审批、审计和重试策略。Write Tool 不应因为网络超时而盲目重试；必须先使用 Idempotency Key 或查询确认上一次调用是否已成功。

### 5.1.3 Tool 返回值应支持 Agent 判断

不要只返回 `success: true`。更合理的结果包含：

```json
{
  "status": "partial_success",
  "result": {},
  "evidence": [],
  "warnings": [],
  "retryable": false,
  "external_effect_id": "effect_20260814_001",
  "error_code": null
}
```

这样 Runtime 才能区分成功、部分成功、可重试失败、不可重试失败和已产生外部影响。

### 5.1.4 Tool、MCP、CLI、API、Skill 的区别

| 概念 | 解决的问题 |
|---|---|
| `API` | 系统之间按照协议交换数据和执行操作 |
| `CLI` | 通过命令行调用本地或远程能力 |
| `MCP` | 以标准协议向模型客户端暴露 Tool、Resource 与 Prompt |
| `Tool` | Agent Runtime 中可被选择和调用的原子能力 |
| `Skill` | 针对某类任务的可复用方法、资料、脚本和验收规则 |

一个 Skill 可以指导 Agent 何时以及如何组合多个 Tool；MCP 可以把外部系统能力接入为 Tool；CLI 可以是 Tool 的底层执行方式。

## 5.2 Context Engineering：决定当前这一步该看到什么

`Context` 不是“把所有资料塞进窗口”，而是为当前决策构造最小充分信息。

Context 常见来源：

- System Instructions
- 当前 Goal 与 Task
- 用户消息
- 当前 State
- 检索结果
- Tool Observation
- 历史摘要
- 用户偏好与长期 Memory
- Policy 与权限
- 上游 Agent 的 Handoff Package

### 5.2.1 Context 的四个常见问题

1. **缺失**：关键事实没传入，模型只能猜测。
2. **膨胀**：大量无关历史占用注意力和成本。
3. **污染**：未经验证的模型输出被当成事实继续传播。
4. **越权**：下游 Agent 获得不应访问的数据或 Tool。

### 5.2.2 Context Policy

为每个 Agent 定义：

- 必须看到的字段
- 可以按需检索的资料
- 明确禁止传入的数据
- 消息历史保留范围
- 上游输出的可信级别
- 超出 Token Budget 时的裁剪顺序

Context 压缩不能只做摘要。摘要会丢失数字、证据位置和否定条件；应保留结构化 State、关键证据和未解决冲突，再压缩叙述性历史。

## 5.3 State：业务事实与执行进度的来源

`State` 应独立于聊天消息，典型结构包括：

```text
session_id
user_id / tenant_id
goal
stage
tasks[]
facts[]
unknowns[]
hypotheses[]
evidence[]
tool_runs[]
approvals[]
agent_contributions[]
conflicts[]
artifacts[]
budget
version
updated_at
```

State 更新应具备：

- Schema Validation
- Version
- Ownership
- Optimistic Lock 或其它并发控制
- Idempotency
- Event Log
- Checkpoint
- Migration Strategy

在复杂产品中，消息只是事件的一种表现，业务 State 才是恢复和审计的依据。

## 5.4 Memory：不是存得越多越好

### 短期 Memory

用于当前 Session 或任务，例如最近对话、当前 Plan 和未完成 Task。它通常属于 Runtime State。

### 长期 Memory

跨 Session 保存稳定信息，例如用户偏好、历史决策和经过确认的事实。长期 Memory 必须定义：

- Write Policy：什么信息允许写入。
- Verification：是否需要用户确认。
- Provenance：来源是什么。
- TTL：多久过期。
- Retrieval Policy：什么情况下取出。
- Edit/Delete：用户如何更正或删除。

### Episodic / Semantic / Procedural Memory

- `Episodic Memory`：过去发生过什么。
- `Semantic Memory`：稳定事实和知识。
- `Procedural Memory`：某类任务如何执行，可由 Skill、Workflow 或规则承载。

不要把模型对用户的一次推测直接写成长期事实。Memory 错误会跨 Session 放大，并影响后续所有决策。

## 5.5 Guardrails：覆盖输入、过程、输出和动作

Guardrails 至少分四层：

1. **Input Guardrails**：内容安全、Prompt Injection、数据格式和权限。
2. **Planning Guardrails**：Plan 是否超出 Goal、Policy、预算和允许范围。
3. **Tool Guardrails**：参数、资源归属、审批、速率和副作用。
4. **Output Guardrails**：结构、证据、敏感信息、承诺和结果完整性。

Guardrail 不能只靠另一个模型说“安全”。高风险规则应由确定性代码、权限系统和人工审批保证。OpenAI Agents SDK 官方文档将 Guardrails 与 Human Review 放在同一能力面，强调在高风险继续执行前阻断或暂停流程。[OpenAI：Guardrails and Human Review](https://developers.openai.com/api/docs/guides/agents/guardrails-approvals)

### 阶段 Gate：基础组件是否达到生产设计要求

- Tool 有 Schema、权限、副作用、错误码和审批策略。
- Context Policy 能说明每个 Agent 看什么、不看什么。
- State 不依赖聊天历史，支持版本、并发与恢复。
- Memory 有写入、验证、过期和删除策略。
- Guardrails 覆盖动作，而不只审查文本。

---
