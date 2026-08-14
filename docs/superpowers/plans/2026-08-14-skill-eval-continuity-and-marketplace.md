# Skill Eval、连续使用与 Marketplace Beta 实施计划

**Goal:** 让 `ship-agent-products` 能按任务规模选择工作强度、在新对话中通过项目状态恢复，并具备可重复 Skill Eval 和本地 Marketplace 安装链路。

## Task 1: RED Contract 与 Harness Tests

- [ ] 为 QUICK / FOCUSED / LIFECYCLE / AUDIT 写失败 Contract tests。
- [ ] 为显式调用、隐式触发、项目 Pin 和新对话恢复写失败测试。
- [ ] 为 Eval scenario schema、评分和结果报告写失败测试。
- [ ] 运行测试并保存预期 RED。

## Task 2: 粒度、深度和连续性

- [ ] 更新 Skill description 和主流程，加入工作强度选择。
- [ ] 增加当前 Route 内的 Depth Contract。
- [ ] 增加 Project Pin 与连续性 Reference。
- [ ] TDD 实现项目初始化脚本，保持 `AGENTS.md` 幂等和非覆盖。

## Task 3: Skill Eval Harness

- [ ] 定义 Trigger、Granularity、Routing、Continuity、Depth、Safety 场景。
- [ ] TDD 实现静态 Scenario Validator 与报告生成。
- [ ] 增加可选 `codex exec` Live Runner 和 JSON Schema。
- [ ] 将 Deterministic Eval 接入 CI。

## Task 4: 两项目 Forward Eval

- [ ] 对 Java/Spring Agent 项目执行只读扫描。
- [ ] 对 JavaScript 交互式 Agent 项目执行只读扫描。
- [ ] 生成脱敏报告，区分已证实事实、推断和未知。
- [ ] 根据发现修订 Skill，不拟合特定项目。

## Task 5: Plugin Marketplace 与兼容性

- [ ] 更新 Plugin metadata 和 Beta 边界。
- [ ] 用 Plugin Creator 创建或更新个人 Marketplace entry。
- [ ] 验证首次安装、cachebuster 升级、列出和新线程发现。
- [ ] 校验独立 Skill 与 Plugin 中 Skill 内容一致。

## Task 6: 全量验证与 Stacked PR

- [ ] 运行全部单元测试、Contract Eval、Validator、Skill 和 Plugin 校验。
- [ ] 检查工作树、安装副本和 Marketplace 插件内容。
- [ ] 提交并推送 `agent/ship-agent-products-v0-4`。
- [ ] 创建以 `agent/ship-agent-products-v0-2` 为 base 的 Draft PR 并等待 CI。
