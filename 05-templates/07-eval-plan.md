# Eval Plan Template

> 用途：把“效果不错”变成可重复、可解释、可回归的质量判断。

## Evaluation Claim

- 要证明的能力：
- 目标用户与任务分布：
- 不包含的能力：
- 系统版本：Model / Prompt / Skill / Tool / Runtime / Data

## Baselines

- 人工基线：
- 现有产品或流程基线：
- 最简单 Workflow 基线：
- 单 Agent / Multi-Agent 对照：

## Dataset

| Slice | 来源 | 数量 | 风险 | 是否独立测试集 |
|---|---|---:|---|---|
| 正常任务 | | | | |
| 长尾任务 | | | | |
| 边界输入 | | | | |
| 对抗输入 | | | | |
| Tool 故障 | | | | |
| 权限不足 | | | | |
| Multi-Agent 协作 | | | | |

## Metrics

- Task Success Rate：
- Evidence Coverage：
- Critical Error Rate：
- Tool Selection Accuracy：
- Handoff Completeness：
- Duplicate Side-effect Rate：
- Latency：
- Cost per Successful Task：
- Human Escalation Precision / Recall：

每个指标写清分子、分母、排除项、数据来源和置信区间或样本限制。

## Grading

- 确定性断言：
- 规则评分：
- 结果状态验证：
- LLM-as-Judge：
- 人工复核：
- Judge 校准方法：

## Process Evaluation

- Trace 是否完整：
- Tool 序列是否合理：
- 是否出现无效循环：
- 是否超出权限或预算：
- 是否由正确证据支持结论：

## Release Policy

- 必须通过指标：
- 可接受退化：
- Blocker：
- 灰度范围：
- 回滚条件：
