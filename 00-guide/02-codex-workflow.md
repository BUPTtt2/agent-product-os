# 用 Codex 驱动 Agent 产品全生命周期

## 1. 不要让 Codex“记住整个知识库”

正确目标不是让单轮对话携带全部知识，而是让 Codex 能够：

1. 判断项目处于哪个阶段；
2. 找到当前阶段的参考材料；
3. 读取项目自身的动态状态；
4. 产出并验证当前 Gate 所需证据；
5. 把重要结论沉淀回项目。

因此必须区分三种信息：

| 信息 | 载体 | 例子 |
|---|---|---|
| 稳定方法 | Knowledge Base / Skill | 怎样定义 Capability Boundary |
| 始终生效的小规则 | `AGENTS.md` | 不得未经确认执行生产写操作 |
| 项目动态状态 | `PROJECT_STATE.md` | 当前接入了哪些 Tool，Eval 通过到什么程度 |

## 2. 新项目的第一个对话

推荐开场：

> 使用 Agent Product Engineering Knowledge Base。先不要设计方案。读取需求发现和可行性章节，帮助我识别用户、任务、现有替代方案、可验证痛点、AI 适用性和关键假设。最后生成 Problem Brief，并指出进入下一 Gate 还缺什么证据。

这一步结束时应生成：

- `docs/agent-product/PROBLEM_BRIEF.md`
- `docs/agent-product/PROJECT_STATE.md`
- 必要的用户调研或数据验证任务

## 3. 继续已有项目的新对话

推荐开场：

> 使用 Agent Product Engineering Knowledge Base。先读取项目的 `PROJECT_STATE.md` 和其中列出的当前证据，重新检查易变事实。告诉我项目当前阶段、未关闭风险和下一 Gate，然后只加载推进该 Gate 必需的知识库章节。

不要让旧对话摘要直接成为项目权威。恢复顺序应当是：

```text
PROJECT_STATE
→ 权威需求/设计文档
→ 代码和配置
→ 测试、Trace、浏览器或生产证据
→ 才是历史对话
```

## 4. 每轮任务采用 Evidence Loop

```text
Scope
→ Inspect
→ Decide
→ Implement
→ Verify
→ Record
```

- **Scope**：本轮只关闭哪个风险或 Gate；
- **Inspect**：读取真实环境，而不是依赖旧结论；
- **Decide**：写出选择、放弃项与依据；
- **Implement**：在获授权范围内完成改变；
- **Verify**：用外部证据判断结果；
- **Record**：更新 Project State、ADR、Eval 或 Failure Record。

## 5. 项目建议目录

```text
docs/agent-product/
├── PROJECT_STATE.md
├── PROBLEM_BRIEF.md
├── CAPABILITY_BOUNDARY.md
├── AGENT_CONTRACTS.md
├── TOOL_CONTRACTS.md
├── MULTI_AGENT_DECISION.md
├── EVAL_PLAN.md
├── RELEASE_GATE.md
├── decisions/
├── evals/
├── failures/
└── evidence/
```

不要求每个项目一次性创建所有文件。只有当阶段需要时才产生对应文档。

## 6. Codex 不同工作模式

### 学习模式

让 Codex 解释一个概念并给出反例、判断题和案例推演。目标是形成认知，不修改项目。

### 设计模式

让 Codex基于现有证据生成合同、状态模型、Eval 或 ADR。目标是明确边界，不急于写代码。

### 实现模式

给出已批准的设计、工作区、完成标准和验证方式。目标是交付可复核增量。

### 审计模式

要求 Codex 不改代码，只检查某个 Gate 是否真正成立，并区分事实、推断、历史证据和未知项。

### 故障模式

从症状和 Trace 入手，先定位失败层级，再决定是否修改 Prompt、Tool、State、Runtime 或产品边界。

## 7. 项目状态更新规则

每次更新必须回答：

- 哪个结论由什么新证据改变；
- 哪些旧结论已经失效；
- 当前仍不能声称什么；
- 下一个最短验证动作是什么；
- 哪些动作需要用户或业务方授权。

项目状态文件保持短小。详细内容链接到权威文档、代码、Trace 或 Eval，不在其中复制整段知识库。
