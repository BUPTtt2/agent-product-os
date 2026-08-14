# Agent 系统故障决策树

## 0. 统一入口

```text
外部业务结果是否错误？
├─ 否：可能只是表达、性能或体验问题，进入对应分支
└─ 是
   ├─ 系统是否真的执行了动作？
   │  ├─ 否：检查路由、计划、Tool 选择、权限
   │  └─ 是：检查 Tool Result、业务状态、幂等与验证
   ├─ Agent 是否拥有正确事实？
   │  ├─ 否：检查 Data、Retrieval、Context、State、Memory
   │  └─ 是：检查推理、目标、Contract 和终止
   └─ 是否涉及多个 Agent？
      ├─ 否：定位单 Agent Loop
      └─ 是：继续检查 Route、Handoff、Shared State、Aggregation
```

先保存输入、Run ID、版本、Trace、Tool 调用和业务状态。没有这些证据时，不要急于修改 Prompt。

## 1. Agent 一直循环

```text
是否重复完全相同的 Action？
├─ 是
│  ├─ Tool Result 是否显示状态变化？
│  │  ├─ 否：修复 Tool Result / 业务完成信号
│  │  └─ 是：将变化写入显式 State
│  └─ 是否记录 attempted_actions？
│     ├─ 否：增加去重和进度状态
│     └─ 是：检查 Decision Policy 是否忽略该字段
└─ 否
   ├─ 是否不断生成新子任务？
   │  ├─ 是：限制深度、fan-out 和 task budget
   │  └─ 否：检查终止条件是否可达
   └─ 是否因失败重试？
      ├─ retryable：退避并限制全局重试
      └─ non-retryable：失败、降级或升级给人
```

验证修复不能只看“不再循环”，还要确认任务正确终止、没有提前结束，并将该案例加入 termination Eval。

## 2. Agent 声称完成但实际未完成

```text
完成判断来自哪里？
├─ 模型自然语言：改为结构化终态 + 外部验证
├─ Tool 返回 success
│  ├─ HTTP success：增加业务状态字段
│  └─ 业务 success：检查是否 Partial Success
├─ Runtime completed：分离 Run State 与 Domain State
└─ Verifier
   ├─ 使用同一 Context/模型：增加独立证据
   └─ 确定性校验仍通过：重新检查需求完成判据
```

## 3. Agent 选错 Tool

```text
正确 Tool 是否出现在可用列表？
├─ 否：检查权限、动态注册、环境和 Agent Contract
└─ 是
   ├─ 描述是否和其他 Tool 重叠？
   │  ├─ 是：写互斥适用条件与禁止条件
   │  └─ 否
   ├─ 输入是否足够判断？
   │  ├─ 否：要求澄清或先调用 discovery Tool
   │  └─ 是
   ├─ 训练/Eval 中是否覆盖？
   │  ├─ 否：加入 Tool Selection Slice
   │  └─ 是：检查模型、Context 顺序和 Tool 数量
```

## 4. Router 分错 Agent

```text
路由标签是否互斥？
├─ 否：重新定义 taxonomy
└─ 是
   ├─ 输入是否包含路由所需信号？
   │  ├─ 否：澄清 / enrich / unknown
   │  └─ 是
   ├─ 错误是边界样本还是明显样本？
   │  ├─ 边界：允许 fallback 或双路由验证
   │  └─ 明显：修复 description、few-shot 或 router model
   └─ 路由正确后任务是否成功？
      ├─ 否：问题在下游 Agent，不继续调 Router
      └─ 是：加入 Route Regression
```

## 5. Handoff 后任务丢失

```text
接收方是否收到 Handoff？
├─ 否：检查事件、队列、目标和超时
└─ 是
   ├─ 是否显式 accept？
   │  ├─ 否：增加 accept/reject 协议
   │  └─ 是
   ├─ Goal、事实、证据、剩余动作是否完整？
   │  ├─ 否：修 Handoff Contract
   │  └─ 是
   ├─ state_version 是否匹配？
   │  ├─ 否：冲突处理或重新读取 Source of Truth
   │  └─ 是：检查接收 Agent Contract 和权限
```

## 6. 多 Agent 相互矛盾

```text
矛盾发生在事实还是判断？
├─ 事实
│  ├─ 来源不同：定义 Authority 和 freshness
│  ├─ 版本不同：统一 State Version
│  └─ Tool 结果不同：检查输入、缓存和时间
└─ 判断
   ├─ 是否允许多解？保留 dissent，不强行共识
   ├─ 是否有 Rubric？没有则定义
   ├─ 是否可外部验证？优先验证
   └─ 只能主观判断：明确最终 Owner 和不确定性
```

## 7. Memory 让结果变差

```text
移除 Memory 后是否恢复？
├─ 否：问题不在 Memory，继续查 Context/Model/Tool
└─ 是
   ├─ 命中的内容是否属于当前用户/项目？
   ├─ 是否过期？
   ├─ 是否有来源与置信度？
   ├─ 是否与当前明确指令冲突？
   ├─ 是否把推断当成事实？
   └─ 修复 scope、TTL、write gate、retrieval policy，并提供删除
```

## 8. 成本突然升高

```text
Cost = 输入 Context + 输出 + Tool + Retry + Agent fan-out
├─ Context 增长：检查历史、RAG、Tool Output、重复加载
├─ 输出增长：检查格式、失败解释和 verbosity
├─ Tool 增长：检查重复调用、分页、缓存和无效探索
├─ Retry 增长：检查依赖故障和多层重试
├─ Agent 增长：检查 fan-out、递归委派和终止
└─ Model 变化：检查路由和版本配置
```

优化必须观察 Cost per Successful Task，不能通过减少调用但降低成功率来制造假节省。

## 9. Eval 高分、生产低分

```text
生产输入是否落在 Eval 分布内？
├─ 否：补真实 Slice，重新定义 claim
└─ 是
   ├─ Harness 是否一致？Model/Prompt/Tool/Budget/Guardrail
   ├─ 数据源和权限是否一致？
   ├─ Judge 是否被校准？
   ├─ 是否只评分最终文本？
   ├─ 是否存在测试集泄漏？
   └─ 是否忽略线上并发、延迟和外部故障？
```

## 10. 发布后突然回归

```text
先确定变化面：
├─ Code
├─ Model / reasoning setting
├─ Prompt / Skill / Rules
├─ Tool Schema / external API
├─ Data / Retrieval Index
├─ State Migration
├─ Guardrail / Policy
└─ User traffic distribution

若无法确定变化面，说明版本治理和 Trace 字段不足，应先补可观测性，再修复个案。
```

## 11. 安全事件

```text
是否仍在产生影响？
├─ 是：暂停敏感 Tool / 撤销凭证 / Kill Switch / 隔离任务
└─ 否：保存审计证据

然后判断：
├─ 越权访问
├─ Prompt Injection
├─ 数据泄露
├─ 重复或不可逆副作用
├─ 跨租户污染
└─ Skill / MCP / 依赖供应链

完成止损后再做根因分析；不要为保留调试现场而继续暴露用户。
```

## 12. 调试结束条件

只有同时满足以下条件才能关闭：

- 原始 Failure Record 可以稳定复现或已解释为何不可复现；
- 根因定位到具体 Contract、State、Tool、Runtime、Data 或产品边界；
- 修复在外部业务结果上成立；
- 没有通过降低断言或扩大权限掩盖问题；
- 增加了能够阻止复发的 Eval、Validator、Gate 或监控；
- 记录了剩余风险和适用范围。
