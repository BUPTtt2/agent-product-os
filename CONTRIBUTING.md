# Contributing

## Router Skill changes

Changes to `ship-agent-products` must keep `SKILL.md` concise, link every conditional reference directly, and add or update a routing fixture when behavior changes.

Run:

```bash
python tests/ship-agent-products/test_contract.py
python -m unittest tests/ship-agent-products/test_validator.py -v
python ~/.codex/skills/.system/skill-creator/scripts/quick_validate.py skills/ship-agent-products
```

Do not merge a new route without a distinct decision, Gate, artifact, and failure owner.

感谢你帮助完善 Agent Product OS。

本项目优先接受能提升真实 Agent 产品交付质量的贡献：

- 可泛化的 Failure Pattern；
- 更明确的 Stage Gate；
- 可直接使用的 Contract 或 Template；
- 能稳定检查结构性错误的 Validator；
- Framework-neutral 的工程方法；
- 匿名化、可复核的端到端案例；
- Skill Trigger、Routing 和 Generalization Eval。

## 提交前

1. 确认内容不包含客户、公司或个人敏感信息。
2. 优先修改现有唯一权威条目，不追加冲突规则。
3. 区分稳定方法、易变框架事实和项目特定事实。
4. 为框架与平台能力提供官方来源和核验日期。
5. 新增 Failure Pattern 时说明症状、根因、诊断证据、处理和预防。
6. 新增模板字段时说明它能防止什么真实缺陷。

## Pull Request

- 每个 PR 只解决一个清晰问题；
- 说明改变了哪个生命周期阶段或 Gate；
- 列出验证方式和剩余风险；
- 默认先提交 Draft PR；
- 不提交生成缓存、凭证、真实用户数据或内部事故原文。

重大生命周期、Contract Schema 或 Skill Trigger 变更应先通过 Issue 讨论。
