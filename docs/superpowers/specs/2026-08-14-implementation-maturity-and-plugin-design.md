# Implementation Maturity 与 Plugin Alpha 设计

日期：2026-08-14
状态：Approved
范围：`ship-agent-products` v0.x 与仓库级 Codex Plugin Alpha

## 1. 问题

当前 Skill 已能覆盖 Agent 产品从问题发现到生产运营的生命周期，也能校验文档结构和显式证据字段，但仍存在两个会直接误导交付的缺口：

1. 路由主要判断生命周期产物是否存在，没有强制判断该产物对应的能力是否已经实现、接入、运行和被用户验证。一份完整设计文档可能让任务错误跳过 Implementation。
2. 最终输出可能只列“最短验证方式”和 Blocker，没有给出下一项可由 Codex 继续完成的交付动作、需要用户或外部负责人完成的动作及下一 Gate。

仓库目前仍是 Knowledge Base + Operational Skill，没有形成可被 Codex Plugin 系统识别的仓库级插件。

## 2. 设计原则

- 保留完整生命周期路由，不把 Skill 收窄成验证器或 Eval Skill。
- 把“生命周期阶段”和“实现成熟度”作为两个正交维度。
- 文档只证明 `DOCUMENTED`，不能证明实现、运行或用户结果。
- 路由选择当前目标下最早未达到目标成熟度的能力，而不是最早缺少的文档。
- Validator 只判断结构、显式关系和证据定位，不假装理解任意代码或业务正确性。
- Plugin Alpha 只包装已验证的核心 Skill 和资源，不提前拆分多个相互竞争的专项 Skill，也不增加 MCP、Hook 或外部写权限。

## 3. 成熟度模型

每个关键 Capability 使用以下有序状态：

| Level | 含义 | 最低证据 |
|---|---|---|
| `ABSENT` | 未找到设计或实现 | 明确缺口 |
| `DOCUMENTED` | 只有需求、设计或 Contract | 权威文档链接 |
| `IMPLEMENTED` | 找到对应源代码 | 代码路径或提交 |
| `INTEGRATED` | 已接入真实上下游或真实业务路径 | 接口、数据或集成证据 |
| `RUNTIME_VERIFIED` | 当前运行时执行过 | 当前 API、Trace、Browser、Eval 或 E2E 证据 |
| `USER_VERIFIED` | 目标用户完成并判断业务结果 | 用户验收记录或授权人工 Grader |
| `PRODUCTION_PROVEN` | 生产持续产生可观察结果 | 生产 Outcome、SLO 和运营证据 |

`BLOCKED`、`PARTIAL` 和 `READY` 是差距状态，不是成熟度等级。

## 4. Implementation Coverage

`PROJECT_STATE.md` 增加一张强制矩阵：

| Capability | 目标成熟度 | 当前成熟度 | 设计依据 | 实现证据 | 集成证据 | 运行证据 | 用户/生产结果 | 状态 | 下一差距 |
|---|---|---|---|---|---|---|---|---|---|

约束：

- 当前成熟度达到 `IMPLEMENTED` 时必须给出实现证据。
- 达到 `INTEGRATED` 时必须给出集成或真实数据证据。
- 达到 `RUNTIME_VERIFIED` 时必须给出本轮可定位的运行证据和核验时间。
- 达到 `USER_VERIFIED` 时必须给出目标用户或授权 Grader 的结果。
- 达到 `PRODUCTION_PROVEN` 时必须给出生产 Outcome 或 SLO 证据。
- 当前成熟度低于目标成熟度时必须标记 `PARTIAL` 或 `BLOCKED`，并给出下一差距。
- 设计文档存在但没有实现证据时，最高只能标记 `DOCUMENTED`。

## 5. 路由变化

路由算法改为：

1. 确认本轮目标是学习、设计、Prototype、内部试用、Release Candidate 还是生产运营。
2. 识别实现该目标所需的关键 Capability。
3. 从项目事实中建立 Implementation Coverage。
4. 找到最早未达到目标成熟度的 Capability。
5. 将差距映射回生命周期 Route：设计缺口回到相应 Design Route；代码或集成缺口进入 `implement-with-coding-agent`；已实现但当前行为失败进入 `debug-failure`；运行闭环成立但质量证据不足进入 `evaluate-agent`。

不能因为 PRD、Agent Contract、Tool Contract 或 Multi-Agent Design 存在而跳过真实实现检查。无法访问源码或运行环境时，将实现状态标为 `Unknown`，不能推断为已完成。

## 6. 输出 Contract

每次项目型任务结束必须按顺序包含：

1. 本轮实际产出；
2. 当前目标完成度；
3. 当前真实阻塞；
4. 最短复核方式；
5. 下一项交付动作；
6. 需要用户或外部负责人完成的动作；
7. 下一 Gate。

`BLOCKED` 不能自动结束工作。必须说明在现有权限下 Codex 仍能继续完成什么；只有下一项交付动作确实需要新的用户决策、授权或外部状态变化时才停下。

## 7. Validator v0.2

扩展现有脚本，而不是新增第二个状态系统：

- 识别 `Implementation Coverage` 表；
- 校验成熟度枚举与单调证据要求；
- 检查当前成熟度是否高于可定位证据所支持的等级；
- 检查目标差距是否有状态和下一动作；
- 保持现有 Artifact、Gate、Evidence、Contract 校验；
- Schema 版本升级为 `0.2`。

Validator 通过只证明状态文件明确且自洽，不证明代码真的正确。当前代码、Browser、Trace、Eval 和用户结果仍由 Codex 在项目中实际复核。

## 8. 回归场景

至少覆盖：

1. 完整 Agent 设计、没有代码：必须进入 Implementation，不能进入 Eval。
2. 有代码、只有 Mock 数据：最高 `IMPLEMENTED`，不能标记 `INTEGRATED`。
3. 接入真实数据、没有运行证据：最高 `INTEGRATED`。
4. Demo 能运行、目标用户未验收：最高 `RUNTIME_VERIFIED`。
5. 单条成功 Demo、没有代表性 Eval：可以完成 Implementation Gate，但 Release Candidate 仍被 Eval 阻塞。
6. 生产 SLO 文档存在、没有生产 Outcome：不能标记 `PRODUCTION_PROVEN`。
7. Gate 为 `BLOCKED`：最终输出仍必须包含下一项 Codex 交付动作和外部责任动作。

## 9. Plugin Alpha

把当前仓库根目录包装为一个最小 Codex Plugin：

```text
agent-product-os/
├── .codex-plugin/plugin.json
├── skills/ship-agent-products/
├── 00-guide/ ... 08-sources/
└── tests/
```

Plugin Alpha 只声明仓库内 Skill，不添加 MCP、App、Hook 或认证要求。成功标准：

- Plugin manifest 通过官方本地 Validator；
- Skill quick validation、Contract tests、Validator tests 全部通过；
- 仓库可以作为 Git marketplace source 或后续 marketplace entry 的插件源；
- 本机安装的 `ship-agent-products` 与仓库版本同步；
- 不把个人项目状态、凭证或公司数据打包进插件。

## 10. 暂不实现

- 不在本轮拆成五个专项 Skill。
- 不接 Jira、Linear、飞书、GitHub 或 Eval 平台 Adapter。
- 不增加自动生产写操作。
- 不宣称达到 Team Plugin 或 v1.0；需要多项目 Forward Eval 后再升级。
