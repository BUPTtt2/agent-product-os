# Experience State Map Template

> 用途：把 Agent Runtime 的真实状态转化为用户可理解、可纠正、可接管的产品体验。

## 核心任务

- 目标用户与场景：
- 用户要完成的 Job：
- 外部完成判据：
- 最严重错误：
- 需要用户承担的决策：

## 状态地图

| Runtime State | 用户看到什么 | 用户可以做什么 | 系统必须保留什么证据 | 超时或失败后去哪 |
|---|---|---|---|---|
| Ready | | | | |
| Understanding | | | | |
| Planning | | | | |
| Acting | | | | |
| Waiting | | | | |
| Approval Required | | | | |
| Partial Success | | | | |
| Failed | | | | |
| Recovering | | | | |
| Completed | | | | |
| Cancelled / Taken Over | | | | |

## 理解与纠正

- 系统如何展示它对目标、约束和对象的理解：
- 用户可以在哪些节点纠正：
- 纠正后哪些 State 失效、哪些可以复用：
- 如何解释不确定性而不伪造确定性：

## Action 与审批

| Action | 风险等级 | 默认行为 | 审批人 | 审批证据 | 撤销 / 补偿 |
|---|---|---|---|---|---|
| | | | | | |

## 恢复与接管

- Pause / Resume：
- Cancel：
- Retry 与幂等：
- Checkpoint：
- Human Takeover：
- Partial Failure：

## Gate 决策

- 状态：PASS / CONDITIONAL / BLOCKED / NOT ASSESSED
- 当前证据：
- 未覆盖状态：
- 明确禁止进入的下一步：
- 下一条最短验证路径：
