# 实现、Eval、上线与运营踩坑手册

## 使用 Coding Agent 实现

| ID | 症状 | 常见根因 | 诊断证据 | 处理与预防 |
|---|---|---|---|---|
| CD-01 | Codex 写了很多代码但问题没解决 | 完成标准是“实现功能”而非业务闭环 | 无浏览器、API 或状态证据 | 先定义可操作的验收路径和外部结果 |
| CD-02 | 新对话重新设计已有系统 | 没有权威 Project State | 只依赖聊天上下文 | 读取已有设计、代码和证据，再决定改变 |
| CD-03 | 修改范围不断扩散 | 任务 Scope 不清 | 大量无关文件变化 | 一轮关闭一个 Gate 或风险，记录 No-Goal |
| CD-04 | Agent 自己写测试证明自己正确 | 测试与实现共享错误假设 | 只覆盖 happy path | 从需求、失败样本和外部行为独立设计测试 |
| CD-05 | Build 成功被当成交付成功 | 验证层级混淆 | 无运行时或业务测试 | Typecheck→Unit→Integration→E2E→Business Evidence |
| CD-06 | 为通过测试降低断言 | 追求绿色而非正确 | Test Diff 比产品逻辑更大 | 固定验收契约，审查测试变更原因 |
| CD-07 | 模型生成虚构 API 或字段 | 没检查源码和官方文档 | 编译前接口不存在 | 先搜索代码、Schema、依赖版本和一手文档 |
| CD-08 | 覆盖用户未提交修改 | 未检查 dirty worktree | 工作区变化丢失 | 改前 `git status`、逐文件 diff、禁止 reset |
| CD-09 | 大任务一轮完成后无法审查 | 缺少阶段化计划 | 巨型 Diff、多种关注点混合 | Spec→Plan→Small Build→Verify→Review |
| CD-10 | 只在模型 Mock 上测试 Agent | 环境真实性不足 | Tool Contract 与真实接口差异 | Contract Test、Sandbox、最小真实只读链路 |
| CD-11 | 修 Bug 只加特殊 Prompt | 未定位根因层 | 同类问题换表达复发 | 使用 Failure Record 和分层诊断 |
| CD-12 | 依赖新库解决简单问题 | Coding Agent 偏好堆框架 | 依赖面和攻击面增加 | 优先使用现有栈和最小实现，说明新增依赖价值 |
| CD-13 | 长对话导致决策漂移 | 关键结论未落盘 | 后续回答与前面矛盾 | 更新 Project State，适时开启新对话 |
| CD-14 | Agent 声称已部署或已修复 | 把命令输出当生产事实 | 未检查目标环境和版本 | 校验部署 artifact、commit、健康与用户路径 |

## Eval 设计

| ID | 症状 | 常见根因 | 诊断证据 | 处理与预防 |
|---|---|---|---|---|
| EV-01 | Eval 分数高但用户失败 | 任务集不代表真实分布 | 生产失败 Slice 缺失 | 从真实任务、失败、长尾和高风险动作构建 |
| EV-02 | 指标改善但产品价值不变 | 只测文本质量 | 业务状态和用户结果未变化 | 加入 Task Success 与 Outcome Metrics |
| EV-03 | LLM Judge 总是偏高 | Judge 未校准或看到不该看的信息 | 与人工严重不一致 | 盲评、双评、Rubric、校准集和确定性断言 |
| EV-04 | Eval 数据泄漏 | 开发者反复针对测试集调 Prompt | 测试集表现异常优于新样本 | 分离 dev/test、保留 hidden set、时间外验证 |
| EV-05 | 只测最终答案 | 忽略危险过程 | 结果正确但越权或浪费 | Trace Grading、Tool、权限、预算和路径指标 |
| EV-06 | 只跑一次 | 忽略随机性 | 同输入结果波动 | 多次运行、方差、置信区间和稳定性门槛 |
| EV-07 | 多 Agent Eval 只测总分 | 无法定位协作失败 | 路由/Handoff/汇总不可见 | 独立评测 Route、Contract、State、Termination |
| EV-08 | 人工评测标准不一致 | Rubric 模糊 | 评审者分歧大 | 示例锚点、分级标准、inter-rater agreement |
| EV-09 | 评测成本太高无法回归 | 所有样本都用人工或大模型 | 每次发布跳过 Eval | 分层测试：快速 smoke、核心回归、周期深测 |
| EV-10 | 固定答案误判有效结果 | 生成任务允许多种正确路径 | 字符串匹配低分 | 结果状态、属性断言、语义和人工组合评分 |
| EV-11 | Benchmark 成绩被当成产品能力 | Harness 与真实产品不同 | Tool、预算、Context 不一致 | 明确 Evaluation Claim 与测试系统配置 |
| EV-12 | 模型升级后旧分数不可比 | Harness、Prompt、Judge 同时变化 | 无版本记录 | 锁定测试组件，变更时重跑基线 |
| EV-13 | 没有失败严重度 | 所有错误同权 | 致命写错被一般语言问题平均 | Critical、Major、Minor 分层和 Release Blocker |
| EV-14 | 只优化成功率 | 成本、时延和人工量恶化 | 成功来自更多循环和升级 | Cost/Latency/Human per Successful Task |

## 生产可靠性

| ID | 症状 | 常见根因 | 诊断证据 | 处理与预防 |
|---|---|---|---|---|
| PR-01 | 线上错误无法复现 | 缺少完整版本和 Trace | 不知道模型、Prompt、Tool 版本 | 每次 Run 记录系统版本与输入摘要 |
| PR-02 | 供应商故障拖垮全系统 | 无 Model Gateway 和降级 | 单 Provider 单 Endpoint | Timeout、Circuit Breaker、fallback、能力降级 |
| PR-03 | Retry 风暴 | 各层独立重试 | 同一失败多倍放大 | 统一重试预算、退避、Retry-After、熔断 |
| PR-04 | 超时后任务仍在后台写入 | Deadline 未传播 | 用户看到失败但状态后变 | 取消协议、执行点检查和审计 |
| PR-05 | 灰度没有隔离风险 | 只按流量随机 | 高风险客户或动作进入实验 | 按用户、能力、权限、数据和动作分层灰度 |
| PR-06 | 回滚代码后行为未恢复 | Prompt、模型、数据未回滚 | Runtime 版本不完整 | 全栈版本清单和独立回滚开关 |
| PR-07 | 日志很多但无法回答业务问题 | 只有技术日志 | 看不到 Task/Tool/State 因果链 | Trace、Metrics、Audit 三层关联 Run ID |
| PR-08 | Token 使用突然增加 | Loop、Context 或 Tool Output 膨胀 | Cost 与轮数同步上涨 | 预算、Context Size、Tool Output 和 Loop 告警 |
| PR-09 | Checkpoint 可恢复但数据重复 | 副作用与状态提交非原子 | 恢复后重复创建 | Idempotency、Outbox/Event、补偿事务 |
| PR-10 | Queue 堆积但用户无感知 | 无背压和体验设计 | 延迟持续上升 | admission control、优先级、状态通知和降级 |
| PR-11 | 缓存返回过期敏感结果 | Cache Key 和 TTL 不正确 | 用户/权限变化未失效 | Scope-aware Key、版本、写后失效和不缓存策略 |
| PR-12 | 外部 Tool 局部故障被当全局失败 | 无 Partial Success | 可用结果被丢弃 | 按 required/optional dependency 处理 |
| PR-13 | SLO 只看 API 可用率 | Agent 200 但任务失败 | 业务成功率低 | Task Success、critical errors、latency、cost SLO |
| PR-14 | On-call 不知道如何止损 | 无 Runbook 和 Kill Switch | 事故中临时改 Prompt | 预设禁用 Tool、降级 Workflow、暂停写操作 |

## 安全、隐私与治理

| ID | 症状 | 常见根因 | 诊断证据 | 处理与预防 |
|---|---|---|---|---|
| SG-01 | Prompt Injection 触发敏感 Tool | 内容与指令没有 Trust Boundary | 外部文档改变 Agent Policy | 不可信内容隔离、执行点授权、审批 |
| SG-02 | Agent 权限等于用户所有权限 | 委托边界未缩小 | Agent 可访问无关数据 | Least Privilege、短期凭证、用途限制 |
| SG-03 | Trace 泄露 PII 或凭证 | 可观测性没有数据分类 | 日志含原文和 Secret | Redaction、字段白名单、访问控制、Retention |
| SG-04 | 用户撤回授权后 Agent 仍访问 | 长任务权限未重验 | Token 仍有效 | 执行点权限检查和撤销传播 |
| SG-05 | 供应商训练或保留数据不清 | 没有数据处理审查 | 敏感输入发往外部模型 | Vendor Policy、区域、保留、DPA 和最小化 |
| SG-06 | 自动决策无法申诉 | 没有人类复核路径 | 用户无法纠正高影响结论 | Explanation、appeal、human review、audit |
| SG-07 | Skill / MCP 成为供应链入口 | 安装来源和脚本未审计 | Skill 请求异常权限 | 固定来源/版本、代码审查、沙箱、签名与清单 |
| SG-08 | 安全测试只在上线前做一次 | 威胁随 Tool 和能力扩展 | 新 Tool 无安全回归 | Threat Model 和 adversarial Eval 纳入每次 Gate |
| SG-09 | 多租户 State 串扰 | 查询和缓存缺租户作用域 | 跨客户事实出现 | Tenant isolation、授权测试、partition key |
| SG-10 | 人工审批成为免责形式 | 审批者无上下文 | 只显示“是否继续” | 展示对象、影响、来源、差异、回滚和责任 |

## 上线后运营

| ID | 症状 | 常见根因 | 诊断证据 | 处理与预防 |
|---|---|---|---|---|
| OP-01 | 反馈只有“回答不准” | 没绑定 Run 和失败类型 | 无法复现 | 反馈携带 Run ID、版本、输入、预期和影响 |
| OP-02 | 高频失败长期不修 | 没有 Failure Backlog 优先级 | 相同 Slice 重复出现 | 按影响×频率×可修复性排序 |
| OP-03 | 人工接管越来越多 | 产品边界或数据未改进 | Escalation 原因集中 | 把原因转成数据、Tool、体验或边界改进 |
| OP-04 | 线上质量慢慢漂移 | 数据、模型、用户分布变化 | 无明显单次回归 | Slice Dashboard、Canary Eval、周期复核 |
| OP-05 | A/B 只看点击率 | 代理指标误导 | 更多互动但任务更慢 | 观察完成、错误、成本和长期保留 |
| OP-06 | 事故修复没有沉淀 | 只改 Prompt | 同类故障复发 | Failure-to-Knowledge Loop 和新增回归样本 |
| OP-07 | Capability Boundary 无声扩张 | 运营承诺先于工程验证 | 销售场景未进入 Eval | 承诺审批、版本化边界和客户级配置 |
| OP-08 | 旧功能无人使用仍持续维护 | 没有能力生命周期 | 长尾能力消耗 Eval 和支持成本 | 使用率、价值、风险审查并正式退役 |

完成一次修复后必须问：它是一次性数据问题，还是应该更新 Contract、Eval、Gate、Validator 或 Knowledge Base？
