# Tool、Context、State 与 Memory 踩坑手册

这些组件是 Agent 可控性的基础。Prompt 往往只是最后暴露问题的表面。

## Tool

| ID | 症状 | 常见根因 | 诊断证据 | 处理与预防 |
|---|---|---|---|---|
| TL-01 | 模型选错 Tool | 名称和描述按实现而非任务编写 | Tool 语义重叠 | 用适用条件、禁止条件、结果说明重写描述 |
| TL-02 | 参数经常填错 | Schema 过宽或字段含义模糊 | 错误集中在枚举、时间、ID | 收紧 Schema、示例、格式和前置校验 |
| TL-03 | Agent 不调用正确 Tool | Context 中不知道 Tool 能解决什么 | 直接生成猜测答案 | 写明触发信号和调用必要性，加入 Tool Eval |
| TL-04 | Agent 滥用 Tool | Tool 数量过多或无成本意识 | 不必要查询和重复调用 | 最小 Tool 集、调用预算、缓存和去重 |
| TL-05 | Tool 返回成功但业务没完成 | 技术成功与业务成功混淆 | HTTP 200 但状态未变化 | 返回业务状态、对象 ID、证据和完成条件 |
| TL-06 | Tool 失败后 Agent 编造结果 | Error Schema 不可读 | 错误被当成空结果 | 结构化 failure、retryable、partial、next_action |
| TL-07 | 重试造成重复写入 | 无幂等键 | 同一意图生成多个业务对象 | Idempotency Key、业务唯一约束、动作账本 |
| TL-08 | Agent 可执行超范围动作 | Tool 粒度过大 | 一个 Tool 同时查询、修改和发布 | 按风险拆 Tool，读写隔离和最小权限 |
| TL-09 | Tool Output 注入后续指令 | 把外部内容当可信系统指令 | 网页或文档诱导调用敏感 Tool | 标记不可信数据、隔离指令与内容、审批高风险动作 |
| TL-10 | Tool 版本升级导致旧 Agent 失效 | Schema 无兼容策略 | 字段删除或语义变化 | 版本化 Contract、兼容期、Contract Test |
| TL-11 | Tool 延迟拖垮整个任务 | 无 timeout 和异步设计 | 单个调用占据 critical path | Deadline、取消、并行、缓存、fallback |
| TL-12 | Tool 返回数据太大 | 直接把原始响应塞入 Context | Token 激增、关键信息淹没 | 服务端过滤、分页、摘要和引用句柄 |
| TL-13 | Tool 使用真实生产凭证做测试 | 环境和权限未隔离 | 测试产生真实副作用 | Sandbox、测试账号、Dry Run、权限审查 |
| TL-14 | CLI Tool 在不同机器行为不同 | 环境依赖和交互式输出未声明 | 本地成功、CI 失败 | 固定版本、非交互参数、退出码和环境检查 |

## Context Engineering

| ID | 症状 | 常见根因 | 诊断证据 | 处理与预防 |
|---|---|---|---|---|
| CX-01 | 长上下文反而效果下降 | 把“更多”误认为“更相关” | 关键信息位置敏感 | 按任务构造最小上下文并保留引用 |
| CX-02 | 规则互相冲突 | 多层 Prompt、Rules、Skill 重复定义 | 同一行为有不同约束 | 建立优先级和单一事实来源 |
| CX-03 | 历史错误反复影响决策 | 旧结论未标记失效 | Agent 引用已改变事实 | 版本、时间、失效标记和重新核验 |
| CX-04 | 摘要丢掉关键限制 | 压缩只保留主题 | 恢复后缺权限、承诺或风险 | 结构化摘要：Goal、事实、约束、证据、未决项 |
| CX-05 | RAG 命中相关但错误文档 | 相似度代替权威性 | 旧版本排名更高 | 来源权重、版本过滤、时间和 Authority Metadata |
| CX-06 | 检索不到正确知识 | Query 与知识结构不匹配 | 文档存在但召回失败 | Query Rewrite、关键词路由、分块和元数据 |
| CX-07 | Context 混入秘密信息 | 获取范围过宽 | Prompt/Trace 出现凭证或 PII | 数据最小化、脱敏、权限过滤和日志策略 |
| CX-08 | 多 Agent 共享全部 Context | 省事导致权限和注意力污染 | Worker 看到无关敏感数据 | Agent-specific Context Policy |
| CX-09 | Prompt 里塞满例外 | 没有把稳定规则变成代码或 Tool | 每次故障新增一句规则 | 规则归位：Schema、Validator、State Machine、Eval |
| CX-10 | 用户输入覆盖系统目标 | 指令层级未隔离 | Prompt Injection 改变 Tool Policy | 明确 Trust Boundary，用户内容作为数据处理 |
| CX-11 | 上下文刷新时机错误 | 缓存与任务状态不同步 | Agent 使用动作前的旧数据 | 写后失效、版本校验和新鲜度要求 |
| CX-12 | 同一文件被多次完整加载 | 路由不精确 | Token 成本高、重复内容 | Progressive Disclosure 和引用最小章节 |

## State

| ID | 症状 | 常见根因 | 诊断证据 | 处理与预防 |
|---|---|---|---|---|
| ST-01 | Agent “忘记”已经做过的动作 | 进度只存在聊天历史 | 重复 Tool 调用 | 显式 Task State、attempted_actions、result refs |
| ST-02 | State 同时保存事实和猜测 | 没有类型和来源 | 推断被后续当真 | 分离 Confirmed Fact、Hypothesis、Draft |
| ST-03 | 恢复后状态不一致 | Checkpoint 不是原子快照 | Tool 副作用已发生但 State 未提交 | Transaction、Event Log、幂等补偿 |
| ST-04 | State Schema 频繁随 Prompt 改变 | 没有领域模型 | 下游不断兼容临时字段 | 稳定业务 Schema，Prompt 只映射而不定义事实 |
| ST-05 | 多个 Agent 争写同一字段 | 无字段 Owner 和冲突策略 | Last write wins | Ownership、compare-and-set、merge policy |
| ST-06 | State 无限增长 | 每一步保存全部消息和输出 | 存储、Context 和恢复变慢 | 事件保留、物化视图、TTL、归档策略 |
| ST-07 | 任务状态和业务状态混淆 | Runtime 进度被当业务完成 | run=completed 但订单未创建 | 分离 Run State 与 Domain State |
| ST-08 | 无法回答“是谁改的” | 缺审计字段 | 关键状态只有最终值 | Actor、reason、source、timestamp、version |
| ST-09 | Cancel 后仍可能写入 | 取消只影响 UI | 后台任务继续 | 取消传播、状态检查和 Tool commit guard |
| ST-10 | Schema 迁移破坏旧 Checkpoint | 无版本化和迁移 | 恢复旧任务报错 | State Version、migration、旧任务处置策略 |

## Memory

| ID | 症状 | 常见根因 | 诊断证据 | 处理与预防 |
|---|---|---|---|---|
| MM-01 | Agent 记住错误事实 | 未验证内容直接写入长期 Memory | 以后持续引用错误 | 写入 Gate、来源、置信度、用户可修正 |
| MM-02 | Agent 记住过期偏好 | 无 TTL 和时效 | 用户行为已改变 | 时间戳、过期、再确认和删除入口 |
| MM-03 | Memory 泄露到其他用户 | 作用域隔离错误 | 跨租户检索命中 | Tenant/User/Project Scope 强隔离与测试 |
| MM-04 | 保存很多但调用时无用 | 无 Retrieval Policy | Memory 命中与任务无关 | 定义何时读取、为什么读取、最大预算 |
| MM-05 | Memory 让 Agent 过度个性化 | 偏好覆盖当前明确指令 | 历史偏好优先于本轮要求 | 当前指令优先，冲突时澄清 |
| MM-06 | 用户无法知道系统记住什么 | 记忆不可见 | 错误难以纠正 | 查看、编辑、删除和解释来源 |
| MM-07 | 摘要 Memory 丢失证据 | 只存结论不存来源 | 无法重新核验 | 保存证据引用和适用范围 |
| MM-08 | Memory 与 State 重复 | 生命周期边界不清 | 同一事实两处不同 | 当前任务事实归 State，跨任务稳定偏好归 Memory |
| MM-09 | 所有对话自动长期保存 | 数据最小化缺失 | 隐私和合规风险 | Opt-in、Purpose Limitation、Retention Policy |
| MM-10 | Skill 被误当 Memory | 稳定方法与项目事实混淆 | Skill 中出现具体项目进度 | Skill 存流程，Project State 存当前事实 |

## Guardrails

| ID | 症状 | 常见根因 | 诊断证据 | 处理与预防 |
|---|---|---|---|---|
| GR-01 | Guardrail 只检查最终文本 | 忽略中间 Tool 与 State | 敏感动作已执行后才拦截 | 输入、计划、Tool、输出、动作多层控制 |
| GR-02 | Guardrail 由同一模型自审 | 失败相关性高 | 主 Agent 和审查同时被注入 | 确定性策略、独立模型、权限层控制 |
| GR-03 | 安全规则让产品不可用 | 只优化拦截率 | 大量合法任务被拒 | 同时评估 false positive 和恢复体验 |
| GR-04 | 规则散落在 Prompt 中 | 无集中政策和版本 | 无法审计当前生效规则 | Policy Engine、版本和 Decision Log |
| GR-05 | Human Approval 只有“确认”按钮 | 人看不到动作对象和影响 | 机械确认 | 显示参数、差异、证据、影响和回滚 |
| GR-06 | 权限检查只发生在入口 | Tool 执行时不复核 | Handoff 后权限漂移 | 每个敏感动作在执行点授权 |

发生组件故障时，应优先修复 Contract、Schema、State Machine 或权限系统；只有确属模型理解问题时才修改 Prompt。
