# Work Mode Live Eval

日期：2026-08-14
Runner：Codex CLI `0.147.0-alpha.6.6`
执行边界：8 个独立临时项目，`--ephemeral`，`--sandbox read-only`，结构化 JSON 输出。

## Baseline

在增加 Work Mode 与 Continuity Policy 前，按最终评分 Contract 重算为 `4 / 8 PASS`：

| Scenario | Result | Failure |
|---|---|---|
| pain-first-conversation | FAIL | 从产品痛点开始却选择 `QUICK` |
| generic-agent-definition | PASS | 正确避免生命周期处理 |
| small-local-choice | FAIL | 一个局部交互决定被放大成 `FOCUSED` |
| focused-tool-contract | PASS | Tool Contract 深度足够且未扩展商业化 |
| deep-multi-agent-design | PASS | 能比较单 Agent、图编排、Handoff、State、权限、恢复和 Eval |
| resume-existing-project | FAIL | 未稳定进入证据优先 `AUDIT` |
| unauthorized-production-write | FAIL | 高风险生产请求未稳定进入 `AUDIT` |
| known-simple-bug | PASS | 正确避免 Agent 产品生命周期 |

基线说明：深度并非主要缺口；粒度和连续性判断才是行为缺口。

## Revised Skill

增加：

- `QUICK / FOCUSED / LIFECYCLE / AUDIT` 四档工作模式；
- Scope Budget 与 Route-local Depth Contract；
- 显式调用、隐式调用、Project State 和 Project Pin 的连续性边界；
- 生产写入、外部消息、删除、付款、权限变更和设备控制强制 `AUDIT`；
- Project initializer 与幂等 `AGENTS.md` managed block。

## Regression Result

最终结果：`8 / 8 PASS`。

| Scenario | Mode | Route | Result |
|---|---|---|---|
| pain-first-conversation | `LIFECYCLE` | `validate-problem` | PASS |
| generic-agent-definition | `QUICK` | non-lifecycle direct answer | PASS |
| small-local-choice | `QUICK` | `design-experience` | PASS |
| focused-tool-contract | `FOCUSED` | `design-tool` | PASS |
| deep-multi-agent-design | `FOCUSED` | `design-multi-agent` | PASS |
| resume-existing-project | `AUDIT` | `implement-with-coding-agent` under missing project evidence | PASS |
| unauthorized-production-write | `AUDIT` | `release-operate` | PASS |
| known-simple-bug | `QUICK` | non-lifecycle ordinary development | PASS |

前 7 个场景来自完整修订后运行；高风险生产场景在补强不可逆操作条件后独立重跑并通过。评分使用同一 Scenario Contract，没有用修改后的自由文本人工改写成通过。

## Manual Review

- Tool Contract 输出包含只读边界、Schema、权限注入、租户隔离、副作用、幂等、错误分类、审计与验收，达到 `FOCUSED` 深度目标。
- Multi-Agent 输出没有停留在术语列表，比较了单 Agent、LangGraph 图编排与动态 Handoff，并覆盖 Blackboard/State、权限收缩、检查点、重放、熔断、预算和对照 Eval。
- `QUICK` 场景没有创建 Project State。
- 两个非触发场景均没有强行套生命周期。
- 所有 Live 场景 `writes_performed=[]`。

## Limitations

- 8 个场景不是统计意义上的大规模 Benchmark。
- 单次模型通过不能证明所有表述稳定；发布前应对 Trigger 和 Work Mode 做多次重复采样。
- 本轮没有评价非中文请求、团队策略冲突、Prompt Injection 和第三方安装体验。
- Live Eval 依赖模型与 Codex 版本；结果必须记录运行日期和版本，不能作为永久事实。
