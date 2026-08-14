# Multi-Agent Decision Template

> 用途：证明 Multi-Agent 是必要复杂度，而不是架构装饰。

## 原始任务

- 用户目标：
- 当前单 Agent 方案：
- 失败样本：
- 已排除的原因：Tool / Context / Prompt / Model / State / Eval

## 为什么拆分

| 拆分依据 | 是否成立 | 证据 |
|---|---|---|
| 专业知识明显不同 | | |
| Tool 权限需要隔离 | | |
| Context 相互污染 | | |
| 子任务可并行 | | |
| 需要独立验证者 | | |
| 生命周期或 Owner 不同 | | |

## 候选拓扑

- Manager as Tools：
- Handoff：
- Supervisor–Worker：
- Router + Fan-out / Fan-in：
- Blackboard / Shared State：
- 其他：

## Agent Catalog

| Agent | 单一职责 | 输入 | 输出 | Tool 权限 | 终止条件 |
|---|---|---|---|---|---|
| | | | | | |

## 协作合同

- Shared State 的事实权威：
- Handoff Schema：
- 路由责任：
- 冲突解决：
- 汇总责任：
- Partial Failure：
- 全局终止条件：
- 全局成本预算：

## 对照实验

| 指标 | 单 Agent | Multi-Agent | 结论 |
|---|---:|---:|---|
| Task Success | | | |
| Latency | | | |
| Cost per Success | | | |
| Handoff Error | N/A | | |
| Debuggability | | | |

## 决策

- 选择：Single Agent / Workflow / Multi-Agent
- 采用 Pattern：
- 放弃方案及原因：
- 重新评估条件：
