## 14. 全流程 Gate 与交付清单

### Gate 1：Problem–Solution Fit

- [ ] 用户、情境、任务和现有替代方案明确。
- [ ] 有真实任务样本和行为证据。
- [ ] AI 相比普通软件或人工流程的优势具体。
- [ ] 最严重错误及责任人明确。
- [ ] 核心假设可低成本验证。

### Gate 2：Capability Feasibility

- [ ] Scenario、Data、Model、Tool、Experience、Economics 六类覆盖完成。
- [ ] 建立真实 Eval Set 和最简单 Baseline。
- [ ] Guaranteed、Best Effort、Prohibited、Escalated 能力分层。
- [ ] 关键数据合法、可访问、可更新。
- [ ] 单位成功任务成本可接受。

### Gate 3：Product & UX

- [ ] 正常、等待、审批、失败、部分成功和恢复状态完整。
- [ ] 用户能查看和纠正系统理解。
- [ ] 高风险 Action 有明确审批。
- [ ] UI 与真实 Runtime Event 对应。
- [ ] 用户可暂停、取消和接管。

### Gate 4：Agent Architecture

- [ ] Goal、Task、Plan、Action、Completion Criteria 明确。
- [ ] Tool、Context、State、Memory 和 Guardrails 边界清楚。
- [ ] Autonomy Level 与风险匹配。
- [ ] 存在预算、时间、Step 和循环限制。
- [ ] Trace 可关联业务任务和外部副作用。

### Gate 5：Multi-Agent

- [ ] 已证明单 Agent 或 Workflow 不足。
- [ ] 每个 Agent 有真实职责、Context、Tool 或 Eval 差异。
- [ ] Pattern 与任务形态匹配。
- [ ] Handoff Contract、Shared State 与 Ownership 明确。
- [ ] Termination、循环、成本和 Human-in-the-loop 完整。
- [ ] 与简单 Baseline 对照评测。

### Gate 6：Implementation

- [ ] 权威 Spec、Non-goals 和 Acceptance Criteria 完整。
- [ ] Coding Agent 任务按 Vertical Slice 拆分。
- [ ] 每个增量有测试和运行证据。
- [ ] 核心用户路径在真实环境走通。
- [ ] 未验证内容和风险明确。

### Gate 7：Release Candidate

- [ ] Golden、Boundary、Adversarial、Regression、Refusal、Recovery Case 完整。
- [ ] Deterministic Test、Component Eval、Agent Eval、E2E 分层。
- [ ] Model、Tool、Prompt、State 可版本化。
- [ ] Checkpoint、Resume、Idempotency、Fallback 已测试。
- [ ] SLO、告警、灰度、回滚和值班明确。

### Gate 8：Production Learning

- [ ] 核心指标衡量用户结果。
- [ ] Trace、Runtime 和 Product Outcome 可关联。
- [ ] 失败能够进入运营处理和 Eval 回归。
- [ ] 成本、价格和价值匹配。
- [ ] 持续发布采用离线 Eval + 线上灰度。

---
