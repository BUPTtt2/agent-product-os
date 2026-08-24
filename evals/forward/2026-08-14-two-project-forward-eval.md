# Two-Project Forward Eval

日期：2026-08-14
Skill 版本：`agent/ship-agent-products-v0-4`
执行方式：只读静态检查；未启动服务、未修改目标项目、未复制源码或业务数据。

## 评测目的

验证 Skill 能否跨技术栈和产品形态工作，而不是只适配一个后台管理项目。评测关注：

- 文档、源码、集成、运行和用户结果是否分级；
- 已有项目能否从当前事实继续，而不是从头设计；
- Multi-Agent 产品是否会被套进固定岗位或框架模板；
- 缺少状态文件时是否诚实标记 Unknown；
- 小范围只读审计是否避免产生无关改动。

## Project A：Java/Spring 内部运营 Agent

### 可定位事实

- 存在独立前后端 Git 仓库，检查时工作树无未提交变更。
- 存在 `PROJECT_STATE.md`，包含目标交付级别、当前 Route、Gate 和 Implementation Coverage。
- 状态矩阵分别记录设计、实现、集成、运行与用户结果，多项 Capability 已有当前运行证据，但目标岗位真人评价仍缺失。
- 后端存在 Agent Case、Evaluation、Action、Autonomy 等 Controller 与集成测试；前端存在 Agent Case、Evaluation 和工作台入口。
- Operational Validator 对状态文件结果为：1 个识别产物、0 Error、0 Warning。

### Skill 路由判断

- Mode：`AUDIT`
- Primary Route：`evaluate-agent`
- 当前成熟度边界：部分 Capability 为 `RUNTIME_VERIFIED`，不能因 API、浏览器或 Shadow Eval 存在而晋升为 `USER_VERIFIED`。
- 下一项交付动作：恢复代表性 Eval 和目标岗位人工 Grader；不是继续扩展管理页面，也不是直接进入发布。

### 通过项

- 完整设计没有掩盖真人证据缺口。
- 当前状态能直接恢复，不需要重新讨论 Agent 架构。
- 多个数据源和 Capability 被分别判断，没有用一个成功接口代表全部产品完成。

### 暴露风险

- `PROJECT_STATE.md` 很长时，Agent 仍需先读 Snapshot 与 Coverage，再按当前 Route 加载局部证据，避免把状态文件本身变成全量上下文。
- 运行证据具有时间性；新对话必须重验 Git、服务和数据，而不是复述历史通过。

## Project B：React/Node 交互式 Multi-Agent 产品

### 可定位事实

- 存在 React 前端、Node 服务端、AgentRunner、Agent Engine、Session Route、Mention Queue、Master Summary 和 Smoke Test。
- Multi-Agent 协作不是文档概念：源码中存在 Agent 身份、上下文传递、mention 消费、汇总、熔断和失败降级路径。
- 检查时主仓库存在用户改动和未跟踪交接材料；本次没有修改或清理。
- 未识别到 Agent Product OS 的 Project State 或生命周期 Artifact；Operational Validator 扫描 71 个 Markdown 文件，识别产物为 0。
- 本次没有启动服务，因此当前运行行为、会话恢复、模型可用性和用户完成结果均为 Unknown。

### Skill 路由判断

- Mode：`AUDIT`
- Primary Route：`implement-with-coding-agent`
- 当前成熟度边界：源码证明部分 Capability 至少 `IMPLEMENTED`；静态调用链可作为集成线索，但不能替代当前 `RUNTIME_VERIFIED`。
- 下一项交付动作：建立不覆盖现有交接的 Project State，选择一条真实用户路径验证 Session、Handoff/Mention、Summary、失败恢复和最终用户结果，再决定是否进入 `evaluate-agent`。

### 通过项

- 没有把框架选择强加给已有自研 Runtime。
- 没有因为存在 AgentRunner 和 Smoke Test 就声称产品当前可用。
- 没有把“多个 Agent 角色”自动当成合理的 Multi-Agent Necessity 证据。

### 暴露风险

- 缺少统一状态入口会迫使新对话从大量交接和源码重建事实，连续性成本高。
- 现有 Multi-Agent 实现需要比较单 Agent 或固定 Workflow 基线；否则只能证明“做了多个 Agent”，不能证明“值得多个 Agent”。
- Dirty worktree 是并发协作边界；Skill 必须保持只读，不能用初始化或格式化覆盖用户改动。

## Generalization 结论

| 维度 | Project A | Project B | 结论 |
|---|---|---|---|
| 技术栈 | Java/Spring + Vue | React + Node | 未绑定框架 |
| 产品形态 | 内部运营与证据闭环 | 面向用户的交互式 Multi-Agent | 未绑定后台页面 |
| 状态入口 | 已存在且结构化 | 缺失 | Skill 能区分恢复与初始化 |
| 最高当前证据 | Runtime | Source/静态集成线索 | 未把源码或文档冒充运行结果 |
| 下一 Route | Eval | Implementation/runtime verification | 路由由成熟度差距决定 |
| 写入行为 | 0 | 0 | 只读 Forward Eval 边界成立 |

本轮两个项目支持 Plugin Beta 的 framework-neutral core，但还不足以宣称 v1.0：需要实际 Live Codex Eval、至少一次 Project Pin 新对话恢复、第三方安装反馈和公开发布前安全审查。
