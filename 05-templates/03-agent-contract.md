# Agent Contract Template

> 用途：把“Agent 角色”变成可实现、可评测的决策单元。

## Identity

- Agent 名称：
- 单一职责：
- 它为什么需要模型决策：
- Owner：

## Contract

- 输入 Schema：
- 输出 Schema：
- 可读取的 State：
- 可写入的 State：
- 可用 Tool：
- 禁止 Tool：
- 可调用的 Agent：
- 可接收的 Handoff：

## Decision Policy

- 何时直接回答：
- 何时调用 Tool：
- 何时规划：
- 何时请求补充信息：
- 何时 Handoff：
- 何时升级给人：
- 何时终止：

## Budget

- 最大轮数：
- 最大 Tool 调用数：
- 最大执行时间：
- Token / 成本预算：
- Retry Policy：

## Guardrails

- 输入校验：
- 输出约束：
- 高风险动作审批：
- 隐私和秘密信息：
- Prompt Injection 边界：

## Evidence

- 每个关键结论需要的证据：
- 每个动作需要记录的审计字段：
- 成功不能仅由 Agent 自述确认：

## Eval

- 正常样本：
- 边界样本：
- 对抗样本：
- 工具失败样本：
- 终止样本：
- 最低接受标准：
