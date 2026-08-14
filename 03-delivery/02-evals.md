## 9. 从 Demo 到 Eval：先定义“好”，再谈优化

### 核心判断

> Eval 不是上线前的一次考试，而是需求、架构、模型、Prompt、Tool 和运营之间共同使用的质量语言。

### 9.1 四层验证体系

#### 第一层：Deterministic Test

适合验证确定性行为：

- Schema 和参数校验
- 权限
- 路由规则
- 幂等
- State Transition
- Retry / Timeout
- 数据转换
- API Contract

#### 第二层：Component Eval

分别测模型子能力：

- Intent Classification
- Extraction
- Retrieval
- Tool Selection
- Plan Quality
- Evidence Citation
- Output Structure

#### 第三层：Workflow / Agent Eval

使用真实任务样本，从输入运行到最终 Artifact，评估：

- Task Success
- Correct Tool Usage
- Evidence Quality
- Constraint Compliance
- Recovery
- Cost / Latency
- Human Intervention Rate

#### 第四层：End-to-End Product Test

在真实前端、身份、权限、数据库和部署环境中验证用户路径，包括刷新、重复点击、弱网和异常恢复。

### 9.2 Eval Set 如何构建

一个成熟 Eval Set 包含：

- `Golden Cases`：最重要的标准任务。
- `Boundary Cases`：信息不足、模糊和边界输入。
- `Adversarial Cases`：Prompt Injection、恶意 Tool 参数和越权请求。
- `Regression Cases`：历史线上失败。
- `Refusal Cases`：系统必须拒绝或转人工的任务。
- `Recovery Cases`：Tool 失败、模型限流和中断恢复。
- `Long-horizon Cases`：多 Step、长 Context 和等待事件。

每个 Case 至少包含：输入、初始 State、允许的 Tool、期望行为、禁止行为、评分 Rubric 和必要证据。

### 9.3 评测方法组合

#### Exact / Rule-based

适合结构、字段、权限、数值、引用和状态。优先使用确定性判断。

#### Human Review

适合业务合理性、用户价值、风险和复杂主观质量。应使用清晰 Rubric，而不是“感觉不错”。

#### Model Grader / LLM-as-Judge

适合大规模评估开放结果，但必须：

- 定义评分维度。
- 使用锚点样例。
- 隐藏候选来源，减少偏好。
- 定期与人工标注校准。
- 对高风险结论保留人工复核。

OpenAI 官方建议使用可复现 Eval、Trace Grading 和数据集持续评估 Agent Workflow，而不是只检查最终回答。[OpenAI：Evaluate Agent Workflows](https://developers.openai.com/api/docs/guides/agent-evals)

### 9.4 Agent Process Metrics

除了最终准确率，还应记录：

- Step Count
- Tool Call Success Rate
- Invalid Tool Argument Rate
- Retry Rate
- Replan Rate
- Handoff Count
- Human Approval / Correction Rate
- Token / Cost per Successful Task
- P50 / P95 Latency
- Recovery Success Rate
- Unsupported Claim Rate
- Evidence Coverage

### 9.5 Multi-Agent 专项 Eval

#### 独立贡献度

每个 Agent 是否提供了其它 Agent 没有的有效信息？

#### 重复率

Agent 之间的 Task、Tool Call 和结论重复程度。

#### 分工正确率

Task 是否分配给具备正确 Context、Tool 和权限的 Agent。

#### Handoff 完整率

Contract 是否包含 Goal、Facts、Unknowns、Expected Output 和 Return Condition。

#### 冲突保留率

Aggregator 是否保留重要分歧，还是为了流畅而抹平。

#### 收敛能力

是否在预算内终止，是否出现循环讨论或 Handoff。

#### 对照实验

必须与以下 Baseline 比较：

- 单 Agent
- 单 Agent + 更好 Context
- 固定 Workflow
- 人工流程

只有当 Multi-Agent 在质量、速度、覆盖或安全上产生足够收益，才值得承担额外成本。

### 9.6 Demo 到可交付版本的路径

```text
Concept Demo
  ↓ 验证核心价值
Functional Prototype
  ↓ 跑通核心功能
Golden Path
  ↓ 完成主用户链路
Robust Path
  ↓ 异常、恢复、权限和幂等
Eval Baseline
  ↓ 质量、成本和延迟达标
Pilot / Canary
  ↓ 小流量真实用户
Production
```

### 阶段 Gate：是否达到上线候选标准

- Eval Set 覆盖标准、边界、拒绝、攻击和恢复场景。
- 确定性规则使用确定性测试，不滥用 Model Grader。
- Agent 过程指标可追踪。
- Multi-Agent 已与简单 Baseline 比较。
- 核心 E2E 在部署环境完成。
- 已知失败有清晰降级和人工接管方案。

---
