# Model、Data 与 Retrieval 工程

## 1. 模型不是产品能力的唯一变量

系统结果由以下组合决定：

```text
Model
× Instructions
× Context
× Data Coverage
× Tool Reliability
× Runtime Policy
× Evaluation Harness
```

一次模型比较必须固定其余变量，否则无法确定差异来自模型还是 Harness。

## 2. 模型选择顺序

1. 用当前可用的强模型建立能力上限；
2. 在代表性 Eval Set 上确认关键 Slice；
3. 记录 reasoning setting、Tool、Context 和预算；
4. 再尝试更快、更便宜的模型；
5. 以 Cost per Successful Task 决定路由，而不是单次调用价格；
6. 为模型升级设置 Shadow Eval、Canary 和回滚。

不要用一个模型处理所有步骤。分类、抽取、规划、生成、验证和总结对能力、时延和成本的要求不同。

## 3. Data Coverage

按任务决策逐项检查：

- Authority：谁是事实权威；
- Completeness：关键字段是否缺失；
- Freshness：允许多旧；
- Granularity：粒度是否足以支持决定；
- Identity：对象能否正确关联；
- Permission：调用主体是否有权访问；
- Lineage：结果能否回到原始来源；
- Quality：冲突、异常和空值如何表达；
- Availability：数据源不可用时如何降级；
- Retention：保存多久，何时删除。

## 4. Retrieval Pipeline

```text
Ingest
→ Parse
→ Normalize
→ Classify
→ Chunk
→ Enrich Metadata
→ Index
→ Query Rewrite
→ Retrieve
→ Rerank
→ Context Assemble
→ Cite
→ Evaluate
```

每一层都可能导致“模型幻觉”的表面症状。

### Chunking

- 按语义和结构切分，不只按固定 Token；
- 保留标题、版本、日期、对象和权限元数据；
- 表格、代码和规则需要专门解析；
- 不把相互依赖的条件拆开；
- 保留到原文的可追溯位置。

### Query

- 区分关键词、实体、时间、权限和意图；
- 对多跳问题拆分子查询；
- 对缩写、别名和产品名做规范化；
- 允许“没有可靠结果”，不要强行召回。

### Rerank 与 Assembly

- 相关性不能替代权威性；
- 新版本不能与旧版本无差别混排；
- 冲突来源应同时保留并标记；
- Context 应包含解决当前子任务所需的最小片段；
- 引用必须连接到实际支持结论的内容。

## 5. Retrieval Eval

至少分开评测：

- Recall：支持答案的证据是否进入候选；
- Precision：注入的内容是否真正相关；
- Authority：是否优先权威来源；
- Freshness：是否使用当前有效版本；
- Citation Correctness：引用是否支持对应结论；
- Answer Faithfulness：回答是否超出证据；
- Permission Correctness：是否泄露无权数据；
- No-answer Behavior：没有证据时是否诚实拒绝。

End-to-End 答案正确不能代替 Retrieval Eval，因为模型可能依赖预训练知识碰巧答对。

## 6. Structured Data 与非结构化数据

- 结构化查询优先通过受控 Tool 和 Schema，不让模型自由生成并执行高风险查询；
- 非结构化材料需要解析质量、页码/段落引用和版式异常测试；
- 混合任务要保留数据类型和来源，不在摘要中把推断写成数据库事实；
- 对实时数据明确查询时间和缓存策略。

## 7. Synthetic Data

合成样本适合补边界、对抗和稀有故障，但不能证明真实分布表现。使用时记录生成方法、模型、人工审查和与生产样本的差异。

## 8. 常见错误

- 把向量数据库等同于知识；
- 只优化 Top-k，不看最终引用；
- 使用旧文档覆盖当前政策；
- 让模型在无证据时补全事实；
- 把数据权限过滤放到生成之后；
- 没有独立的实体解析；
- Index 更新后不跑回归；
- 用 Eval Set 同时调参和报告最终成绩。

## 9. Gate

进入实现或上线前应能回答：

- 当前能力需要哪些事实；
- 每个事实来自哪里、允许多旧；
- 缺失和冲突如何表达；
- 权限在哪里执行；
- Retrieval 与 Answer 分别如何评测；
- 模型升级如何比较和回滚；
- 没有可靠数据时产品如何安全失败。
