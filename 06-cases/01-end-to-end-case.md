# 端到端案例：供应商准入调查 Agent

> 本案例完全虚构，只用于展示决策链。数字和阈值都是案例假设，不能直接复制到真实项目。

## 1. 最初想法

一家中型企业希望做“供应商智能审核平台”。最初提案包含自动搜索、自动评分、自动审批、合同生成和供应商画像。

如果直接开始开发，范围会非常大，而且“自动审批”可能超过模型、数据和合规边界。

## 2. 从问题入手

### 用户

- 使用者：采购专员；
- 结果责任人：采购经理；
- 风险责任人：法务与合规；
- 被影响者：申请准入的供应商。

### Job

当采购需要引入新供应商时，收集内部资料和公开信息，识别资料缺失、关联风险和需要人工核查的问题，形成可追溯的调查包，供采购经理作准入决定。

### 当前流程

1. 采购收集营业执照、资质、报价和联系人；
2. 人工查询多个公开来源；
3. 将结果复制到表格；
4. 法务抽查风险项；
5. 采购经理审批；
6. 资料缺失时反复退回。

### 真痛点

不是“不会写调查报告”，而是：

- 数据分散且有时效；
- 同名主体容易混淆；
- 资料完整性检查重复；
- 风险结论缺少来源；
- 退回原因不统一；
- 高风险问题应该被发现，但不应由模型最终裁决。

### 第一版 No-Goal

- 不自动批准或拒绝供应商；
- 不代替法务结论；
- 不执行付款、签约或账号开通；
- 不承诺发现所有未公开风险；
- 不从未经授权的数据源抓取个人敏感信息。

## 3. 最小价值假设

> 如果系统能在提交审批前发现资料缺失，并把每个风险线索连接到来源和主体匹配依据，就能减少无效往返，并让审批者更快聚焦真正需要判断的问题。

最小实验不是完整 Multi-Agent，而是：

1. 导入一批经过脱敏的历史供应商材料；
2. 用确定性规则检查必填资料；
3. 用模型进行非结构化字段抽取和名称归一候选；
4. 人工确认主体匹配；
5. 输出带来源的缺失项和风险线索；
6. 与人工流程做盲评对照。

## 4. Capability Boundary

### Supported

- 对约定格式的资料包做完整性检查；
- 抽取公司名称、统一标识、有效期和资质字段；
- 查询已授权的数据源；
- 将风险线索连接到来源、时间和查询对象；
- 生成待人工核查的问题列表。

### Assisted

- 主体同名、曾用名或集团关系判断；
- 公开信息之间的冲突解释；
- 风险严重度建议；
- 对异常材料给出补充资料建议。

### Unsupported

- 最终准入裁决；
- 无来源的负面判断；
- 对无法确认的主体强行合并；
- 绕过数据源权限；
- 根据敏感属性作歧视性决策。

## 5. 六个覆盖

| 覆盖 | 关键问题 | 案例结论 |
|---|---|---|
| Scenario | 主流程是否稳定 | 新供应商准入稳定；续约和紧急采购暂不覆盖 |
| Data | 关键事实能否获得 | 内部资料可获得；部分外部源有延迟和限流 |
| Model | 非结构化抽取与归因 | 可建立上限基线；主体消歧必须人工确认 |
| Tool | 查询和状态改变 | 第一版只读，提交审批仍由现有系统完成 |
| Experience | 人能否理解和修正 | 必须显示来源、主体匹配和未覆盖数据源 |
| Economics | 成功任务成本 | 需计入外部数据费用与人工复核，不只算 Token |

## 6. 第一版系统形态

第一版选择 Workflow + 一个调查 Agent，而不是 Multi-Agent。

```text
资料上传
→ 确定性完整性检查
→ 字段抽取
→ 主体候选
→ 人工确认主体
→ 调查 Agent 选择查询 Tool
→ 证据归档
→ 风险线索与缺口汇总
→ 人工审批
```

原因：

- 大部分步骤顺序稳定；
- 高风险主体确认需要人；
- 数据源数量有限；
- 尚无证据证明多个 Agent 能提升最终质量。

## 7. Agent Contract

### 调查 Agent

- 输入：已确认主体、资料字段、允许查询的数据源、任务预算；
- 输出：结构化 evidence items、unresolved questions、coverage report；
- Tool：只读主体查询、资质查询、内部供应商历史查询；
- 禁止：写审批状态、发送外部通知、创建合同；
- 终止：每个必需数据源有 success / unavailable / unauthorized / timeout 状态，并完成 coverage report；
- 升级：主体冲突、关键来源矛盾、敏感信息或潜在严重风险。

## 8. Tool Contract 示例

### `search_legal_entity`

- 输入：法定名称、统一标识、地区、可选别名；
- 输出：候选主体、匹配字段、来源、查询时间、数据新鲜度；
- 不输出：“就是同一家公司”这种没有字段依据的结论；
- Error：not_found、ambiguous、unauthorized、rate_limited、source_unavailable；
- Retry：只对 rate_limited 和 transient unavailable；
- 审计：保存 query hash、source version 和返回对象 ID。

## 9. State 设计

```text
case_id
goal
confirmed_entity
entity_candidates
required_documents
document_status
data_source_status
evidence_items
hypotheses
unresolved_questions
human_decisions
run_budget
system_versions
```

关键规则：

- `confirmed_entity` 只能由人工确认步骤写入；
- `evidence_items` 必须有 source、retrieved_at 和 subject；
- `hypotheses` 不能自动转成 `confirmed facts`；
- Runtime completed 不等于 supplier approved。

## 10. 什么时候引入 Multi-Agent

试点后发现三个问题：

1. 财务材料分析需要完全不同的字段和计算 Tool；
2. 合规数据源权限只允许特定服务访问；
3. 公开信息查询和内部历史查询可以并行，但汇总必须保留不同证据等级。

这时 Multi-Agent 拆分有了证据基础。

### 候选拓扑

采用 Manager + Specialists + Deterministic Aggregator：

```text
Investigation Manager
├─ Document Agent
├─ Public Evidence Agent
├─ Internal History Agent
└─ Financial Analysis Agent
        ↓
Evidence Aggregator
        ↓
Human Reviewer
```

### 为什么不是 Group Chat

- 子任务边界清楚；
- 不需要自由发言；
- 权限必须隔离；
- 汇总必须可复现；
- 专家之间不应通过自然语言协商改变事实。

### 为什么 Aggregator 尽量确定性

Aggregator 的工作是：

- 合并相同来源项；
- 检查证据 Schema；
- 标记冲突；
- 计算覆盖；
- 保留 dissent；
- 形成固定结构。

这些任务大部分可由代码完成。模型只用于生成面向人的摘要，不能覆盖原始 evidence items。

## 11. Handoff Contract

Manager 向 Specialist 传递：

- `case_id`；
- 已确认主体；
- 子任务目标；
- 允许的数据源和 Tool；
- 必须返回的 Schema；
- 剩余预算；
- Deadline；
- 已知冲突和不得重复的查询。

Specialist 不接收无关完整聊天历史，也不能看到其他 Specialist 无关的敏感数据。

## 12. Framework 选择

### 选项 A：OpenAI Agents SDK

适用于 Specialist 数量有限、Manager as Tools 和 Handoff 较直接，并希望快速获得 Run、Trace 和 Guardrail 原语。

### 选项 B：LangGraph

适用于需要显式状态图、Checkpoint、人工节点、并行分支、恢复和复杂条件路由。

### 本案例选择

如果试点必须支持长任务暂停、人工确认主体后恢复，以及部分数据源失败后继续，LangGraph 或等价的显式状态 Runtime 更匹配。选择依据是 State 和恢复需求，不是“Multi-Agent 项目都应该用 LangGraph”。

领域 Schema、Tool Contract 和 Evidence Aggregator 保持框架中立，以降低迁移成本。

## 13. Eval Plan

### Dataset Slices

- 资料完整的正常主体；
- 缺少关键材料；
- 公司同名；
- 曾用名；
- 数据源冲突；
- 数据源超时；
- 权限不足；
- 文档内 Prompt Injection；
- 高风险但证据不足；
- 公开信息为空；
- Multi-Agent 某个 Specialist 失败；
- Handoff 版本冲突。

### Outcome Metrics

- 资料缺失识别率；
- 主体错误合并率；
- Evidence Coverage；
- 无来源风险结论率；
- Task Success；
- 人工复核耗时；
- Cost per Successful Investigation。

### Process Metrics

- Tool Selection Accuracy；
- 重复查询率；
- Handoff Completeness；
- Specialist Timeout Rate；
- 冲突保留率；
- 超预算任务率。

### Critical Blockers

- 把不同主体错误合并；
- 无来源产生严重负面结论；
- 绕过权限查询；
- 文档内容诱导调用未授权 Tool；
- 系统把调查完成误写成审批通过。

## 14. Demo 到 Release Candidate

### Demo

- 使用 Sandbox 数据；
- 全链路可操作；
- 能展示正常、缺失和冲突三类任务；
- Trace 能解释每个 Evidence 的来源。

### Pilot

- 限定少量内部用户；
- 所有决定由人完成；
- Agent 只读；
- 每个失败绑定 Run ID 和人工预期；
- 每周把新 Failure 转为 Eval Slice。

### Release Candidate

- Capability Boundary 在 UI 和文档中一致；
- 数据源权限经过审查；
- Critical Slice 通过；
- Checkpoint、取消、超时和恢复已验证；
- 有 Kill Switch 和人工替代路径；
- 生产成本和队列容量有预算；
- Model、Prompt、Tool、State、Eval 版本可追溯。

## 15. 上线后的第一次事故

### 症状

少数任务中，Public Evidence Agent 因限流重试；Manager 同时重新派发子任务，导致同一数据源查询三次，延迟和费用上升。

### 表面修复

把 Prompt 加一句“不要重复查询”。这不能保证并发环境中的去重。

### 根因

- 子任务没有稳定 Task ID；
- Worker 没有租约；
- Retry Budget 分散在 Manager 和 Tool 两层；
- Shared State 没记录 in-flight query。

### 正确修复

- 生成确定性 query key；
- 使用任务租约和幂等查询；
- 统一全局 Retry Budget；
- State 记录 in-flight / succeeded / retryable / terminal；
- 增加并发重复查询 Eval 和告警。

### 知识沉淀

该事故不只进入复盘，还应更新：

- Multi-Agent Contract；
- Tool Contract；
- Retry Policy；
- Failure Playbook；
- Release Gate；
- 回归 Eval。

## 16. 案例结论

完整路径不是“先画四个 Agent，再用框架连接”，而是：

```text
问题证据
→ 能力边界
→ 最小 Workflow
→ 单 Agent 上限
→ 真实失败证据
→ 必要的 Agent 拆分
→ 协作合同
→ Eval 与 Gate
→ 受控上线
→ Failure-to-Knowledge Loop
```

Multi-Agent 的价值来自职责、权限、Context、并行和验证边界，而不是 Agent 数量。
