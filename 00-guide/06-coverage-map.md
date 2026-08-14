# 知识覆盖与成熟度地图

## 成熟度定义

| 级别 | 含义 |
|---|---|
| M1 | 有稳定概念与决策原则 |
| M2 | 有可直接使用的模板 |
| M3 | 有故障模式与排查方式 |
| M4 | 有端到端案例 |
| M5 | 有确定性 Validator 或自动检查 |
| M6 | 有跨项目 Skill Eval 和公开 Benchmark |

## 当前覆盖

| 领域 | 当前成熟度 | 下一项最有价值的建设 |
|---|---|---|
| 问题与需求发现 | M3 | 增加不同业务类型的真实匿名案例 |
| 可行性与能力边界 | M3 | Capability Boundary 一致性 Validator |
| AI 产品体验 | M3 | 可交互体验反例和无障碍检查 |
| Agent Runtime | M3 | Agent Contract 静态检查 |
| Tool / Context / State / Memory | M3 | Tool Contract 与代码 Schema 对照 |
| Multi-Agent | M4 | 单 Agent 与多 Agent 标准对照 Eval |
| Framework Selection | M2 | 随版本核验的 Adapter Matrix |
| Coding Agent Delivery | M3 | 项目初始化和证据收集脚本 |
| Eval | M3 | 可运行 Skill / Agent Product Benchmark |
| Production Reliability | M3 | Runtime Trace 统一导入 Schema |
| Security / Privacy | M3 | 威胁建模和 Red Team 样本包 |
| Business / Operations | M2 | Cost per Success 计算模板和运营案例 |
| Knowledge Governance | M2 | 链接、陈旧度和重复定义检查 |
| Router Skill | M0 | 从 `knowledge-index.json` 生成 v0.1 Skill |

成熟度不是质量分数，也不是发布日期。它表示该领域从“可学习”走到“可执行、可验证、可泛化”的程度。

## 长期新增主题

以下主题不应全部塞进核心 Skill，而应按真实使用逐步形成 Reference 或扩展包：

- Voice / Realtime Agent；
- Computer Use Agent；
- Browser Agent；
- Deep Research Agent；
- Data / Analytics Agent；
- Coding Agent Harness；
- Agentic Commerce；
- A2A 与跨组织协作；
- 行业合规包；
- 多模态输入与生成；
- On-device / Edge Agent；
- Agent Identity、Delegation 和 Non-human Identity；
- Simulation 与 Synthetic User；
- Agent Marketplace 与计费；
- Agent Skill 供应链安全；
- Agent 生命周期退役与数据删除。

每个新增领域必须说明：它改变了生命周期的哪一个 Gate、需要什么新 Contract、有哪些新 Failure Pattern，以及是否真的需要进入核心包。
