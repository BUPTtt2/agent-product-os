# Agent 与 Multi-Agent 踩坑手册

Agent 失败时先定位决策单元、协作契约和终止机制，不要把“增加 Agent 数量”当成质量优化。

## Agent 定义与 Loop

| ID | 症状 | 常见根因 | 诊断证据 | 处理与预防 |
|---|---|---|---|---|
| AG-01 | Agent 像一个模糊万能助手 | 没有单一职责和输出合同 | System Prompt 只有人格描述 | 写 Agent Contract 和外部完成判据 |
| AG-02 | Agent 反复规划但不行动 | Action Policy 不清或 Tool 不可用 | Trace 中连续生成计划 | 明确何时行动、Tool 前置条件和最大规划轮数 |
| AG-03 | Agent 过早结束 | 终止由“看起来完成”决定 | 外部状态未改变却返回成功 | 终止绑定业务状态、结构化输出或验证 Tool |
| AG-04 | Agent 无限循环 | State 没记录进展或退出条件不可达 | 重复相同 Observation–Action | 记录已尝试动作、进度变量、Loop Budget |
| AG-05 | 换个表达结果差很多 | 指令、Context 或结构化输入不稳定 | 语义等价输入 variance 高 | 输入规范化、契约化输出和稳定 Eval |
| AG-06 | Agent 频繁请求无关信息 | 缺少最小信息策略 | 问题与完成任务无关 | 定义 Required / Optional Context 和澄清预算 |
| AG-07 | Agent 在错误目标上执行很好 | Goal 未确认或中途漂移 | 计划与原始目标不一致 | 保存 Goal State，重大重规划需确认 |
| AG-08 | Retry 后表现越来越差 | 重试携带错误上下文 | 历史失败全文不断累积 | 使用结构化失败摘要和新策略，而非原样重试 |
| AG-09 | Agent 声称完成但没有证据 | 自评被当成终态 | 无 Tool Result、状态或产物验证 | 独立 Verifier 或确定性 completion check |
| AG-10 | Agent 拒绝本可完成任务 | Guardrail 过宽或权限描述矛盾 | 安全规则覆盖合法场景 | 做拒绝 Slice Eval，分离政策与能力失败 |
| AG-11 | Agent 自主度过高 | 没有按风险分级 | 低置信仍执行高风险动作 | 对动作定义 autonomy ladder 与审批 |
| AG-12 | Agent 自主度过低 | 所有决策写死为 Workflow | 遇到变化无法重新规划 | 仅把不确定决策交给模型，保留确定性骨架 |
| AG-13 | Agent 无法处理 Partial Success | 结果只有成功/失败 | 一部分动作已产生副作用 | 定义部分结果、补偿动作和可恢复状态 |
| AG-14 | 复杂 Prompt 难以维护 | 多种策略和政策混在一个文件 | 改一条规则导致无关回归 | 拆分稳定契约、动态策略和领域参考 |

## Multi-Agent 必要性

| ID | 症状 | 常见根因 | 诊断证据 | 处理与预防 |
|---|---|---|---|---|
| MA-01 | Agent 越多效果越差 | 没有先证明单 Agent 边界 | 每个 Agent 职责高度重叠 | 用单 Agent 基线和拆分依据做对照 |
| MA-02 | 每个业务岗位映射一个 Agent | 复制组织结构而非计算边界 | 多个 Agent 使用同一 Context 和 Tool | 按专业、权限、Context、并行性和验证职责拆分 |
| MA-03 | “专家 Agent”只是不同名字 | 没有不同知识、Tool 或 Eval | Prompt 只替换角色名称 | 若无独立能力边界则合并 |
| MA-04 | 增加 Judge 后仍不可靠 | Judge 没有更强证据 | Judge 只评价语言风格 | 提供 Rubric、外部验证、独立 Context 或 Tool |
| MA-05 | Multi-Agent 只是串行 Prompt 链 | 无动态协作必要 | 固定路径可由 Workflow 表达 | 使用 Workflow，避免不必要的 Agent Runtime |
| MA-06 | 并行带来成本但无延迟收益 | 子任务存在依赖或汇总瓶颈 | Worker 等待相同数据 | 只并行独立子任务，测量 critical path |

## 路由与 Handoff

| ID | 症状 | 常见根因 | 诊断证据 | 处理与预防 |
|---|---|---|---|---|
| MH-01 | Router 经常分错任务 | 路由标签重叠、粒度不一致 | 错误集中在边界类 | 重写互斥定义，增加 `unknown/clarify` 路径 |
| MH-02 | Router 置信很低仍强制路由 | 没有拒绝和补充信息机制 | 边界输入被随机分配 | 设置澄清、默认安全 Agent 或人工分流 |
| MH-03 | Handoff 后重新问用户全部信息 | Payload 不完整 | 接收方无法从 Handoff 继续 | 使用 Handoff Contract 和 completeness Eval |
| MH-04 | Handoff 携带大量无关历史 | Context 直接转发 | 接收 Agent 注意力被污染 | 传 Goal、事实、证据、约束和剩余任务 |
| MH-05 | Agent 相互踢皮球 | 责任边界和接收条件不清 | A→B→A 循环 | 设置 Handoff TTL、Owner 和拒绝原因 |
| MH-06 | 接收方静默拒绝任务 | 没有 Handoff Acceptance | 任务停在中间状态 | 显式 accept/reject、回退和超时处理 |
| MH-07 | 路由正确但任务仍失败 | 下游 Agent Contract 不完整 | 路由指标好、Task Success 低 | 分离 Route Eval 与 End-to-End Eval |
| MH-08 | 任务上下文在多次转交中变形 | 事实和摘要混在自然语言 | 后续 Agent 引用错误版本 | 使用结构化 State、版本号和证据引用 |
| MH-09 | 用户不知道当前由谁负责 | 产品层没有责任可见性 | 多 Agent 状态只存在 Trace | 对外展示任务阶段而非内部人格剧场 |

## Shared State 与协作

| ID | 症状 | 常见根因 | 诊断证据 | 处理与预防 |
|---|---|---|---|---|
| MS-01 | Agent 对同一事实给出不同版本 | 没有事实权威 | 各自 Context 保存副本 | 定义 Source of Truth、版本和读取策略 |
| MS-02 | 后写入覆盖了正确结果 | Last-write-wins 不适合业务 | 无并发控制或合并规则 | 乐观锁、字段 Owner、事件或显式 merge |
| MS-03 | Blackboard 变成垃圾场 | 所有消息都写共享状态 | State 无限增长 | 区分事件、事实、草稿和临时 Context |
| MS-04 | Worker 修改不属于自己的状态 | 写权限过宽 | 多 Agent 可写同一关键字段 | State 字段级权限和提交协议 |
| MS-05 | 汇总结果遗漏关键少数意见 | Aggregator 只追求共识 | 异常证据被平均掉 | 保留 dissent、证据权重和未解决冲突 |
| MS-06 | Debate 越辩越自信但仍错误 | 所有 Agent 使用相同错误来源 | 观点多样但证据同质 | 引入独立数据、不同 Tool 或确定性验证 |
| MS-07 | Group Chat 难以复现 | 发言顺序和选择高度随机 | 同输入产生不同拓扑 | 约束 speaker policy、预算和记录完整事件 |
| MS-08 | Supervisor 成为瓶颈 | 所有细节都回传中央 Agent | Context 爆炸、延迟增加 | 让 Worker 输出合同化摘要，分层汇总 |
| MS-09 | Worker 重复执行同一子任务 | 缺少 Task ID 和领取状态 | 重复 Tool 调用和副作用 | 任务租约、幂等、去重和完成登记 |
| MS-10 | 某 Worker 失败导致全部丢失 | 无 Partial Failure 策略 | Fan-in 等待所有结果 | 定义 required/optional worker、超时和降级 |

## 终止、预算与恢复

| ID | 症状 | 常见根因 | 诊断证据 | 处理与预防 |
|---|---|---|---|---|
| MT-01 | Multi-Agent 永不结束 | 只有局部终止，没有全局终止 | Agent 各自认为仍有任务 | 全局任务状态机、预算和终态集合 |
| MT-02 | 达到最大轮数但没有可用结果 | Max Turns 只是保险丝 | 终止没有业务语义 | 为每种状态定义完成、失败、升级、取消 |
| MT-03 | 成本呈指数增长 | Agent 可递归生成任务或调用 Agent | 调用图深度不断增加 | 限制 fan-out、深度、并发和全局预算 |
| MT-04 | Checkpoint 恢复后重复动作 | 状态恢复与副作用提交不一致 | 恢复点位于写操作之前 | Write-ahead event、幂等键、提交确认 |
| MT-05 | 某 Agent 超时后系统卡死 | 无超时传播与取消 | 上游一直等待 | Deadline propagation、取消、fallback |
| MT-06 | 人工接管后 Agent 继续运行 | Human State 未进入全局状态机 | 后台仍执行 Tool | 明确 paused/taken-over/cancelled 终态 |

## Framework 相关

| ID | 症状 | 常见根因 | 诊断证据 | 处理与预防 |
|---|---|---|---|---|
| MF-01 | 为框架改造产品逻辑 | 先选框架再选 Pattern | 架构术语来自框架示例 | 先写 Agent、State、Handoff、Termination Contract |
| MF-02 | 框架升级导致行为改变 | 版本和默认策略未锁定 | 同代码 Trace 路径变化 | 锁版本、回归 Eval、记录 Runtime Version |
| MF-03 | Debug 只能看聊天记录 | 框架 Trace 没映射业务状态 | 看不出谁改了什么 | 业务事件、State Diff、Tool Audit 独立于框架 |
| MF-04 | 迁移框架代价巨大 | 领域逻辑与 Runtime API 耦合 | Contract 只能用框架对象表达 | 保持领域 Schema 和 Tool Contract 中立 |
| MF-05 | 自定义 Runtime 不断重造基础设施 | 低估 checkpoint、trace、retry、auth | 大量非业务代码 | 按需求矩阵评估成熟框架与自建边界 |
| MF-06 | 成熟框架反而过重 | 简单 Loop 被复杂图和事件系统包裹 | 调试成本超过业务逻辑 | 选择最简单满足状态、恢复和审计的 Runtime |

新增 Multi-Agent 之前，必须回答：这个失败为什么不能通过更好的 Tool、Context、State、单 Agent Contract 或确定性 Workflow 解决？
