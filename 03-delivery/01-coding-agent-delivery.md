## 8. 使用 Coding Agent 实现：从“生成代码”转向“交付证据”

### 核心判断

> Coding Agent 的效率来自承担更多可验证的执行，而不是让人减少对需求、架构和验收的判断。

### 8.1 Coding Agent 的合理角色

Coding Agent 可以参与：

- 读取和解释陌生代码库。
- 将产品需求整理成 Spec 和 Task。
- 设计技术方案并识别依赖。
- 实现前端、后端、数据库、测试和文档。
- 运行命令、定位错误、修复缺陷。
- Review Diff、检查安全和回归风险。
- 生成部署配置和验收材料。

但人仍要负责：

- 判断问题是否值得解决。
- 定义业务边界与风险容忍度。
- 授权外部写入和不可逆操作。
- 决定架构权衡。
- 确认真实用户路径是否完成。
- 对最终上线结果负责。

### 8.2 Spec–Plan–Build–Verify–Review 工作法

#### Step 1：Spec

一份能交给 Coding Agent 的 Spec 至少包括：

- Background：为什么做。
- User：谁使用。
- Goal：期望结果。
- Non-goals：明确不做什么。
- User Flow：完整入口到结果。
- Functional Requirements：行为要求。
- Data / API Contract：输入、输出和状态。
- Safety Boundary：权限和高风险动作。
- Acceptance Criteria：如何证明完成。
- Constraints：技术栈、目录、兼容性和不可修改范围。

模糊要求“做得高级一点”会把产品决策偷偷交给模型。可以要求 Agent 提方案，但最终标准必须可检查。

#### Step 2：Plan

计划应把大任务拆成可独立验证的增量：

```text
Task 1: 建立数据与 API Contract
Task 2: 跑通最小后端路径
Task 3: 跑通前端核心流程
Task 4: 接入 Agent Runtime
Task 5: 补齐错误、恢复与人工审批
Task 6: 建立 Eval 与 E2E
Task 7: 部署和线上检查
```

每个 Task 都要写：涉及文件、输入输出、依赖、测试方法和完成证据。

#### Step 3：Build

- 修改前先读现有实现和项目规则。
- 尽量形成小而完整的 Vertical Slice。
- 不同时重写多个无关模块。
- 不绕过现有权限、Request Layer 和数据边界。
- 涉及迁移、删除、发送和生产操作时，先停在审批点。

#### Step 4：Verify

要求 Agent 提供证据：

- 运行了哪些测试。
- 退出码和失败数量。
- 实际走了哪些用户路径。
- 哪些场景仍未验证。
- 哪些结果只来自静态检查或推测。

`Build Passed` 只能证明编译成功，不能证明用户流程、权限、外部依赖和生产环境正确。

#### Step 5：Review

Review 分成两条轴：

- `Spec Review`：是否满足原始需求和 Acceptance Criteria。
- `Engineering Review`：是否符合项目架构、安全、性能和维护标准。

### 8.3 给 Coding Agent 什么 Context

高质量 Context 通常包括：

- 权威需求文档。
- 当前目录与目标模块。
- AGENTS.md / Rules / Coding Standards。
- 相关 API、Schema 和测试。
- 真实错误日志和复现步骤。
- 用户提供的视觉参考。
- 允许和禁止修改的范围。
- 完成后必须运行的命令。

不要一次把整个代码库和所有历史文档都塞入 Context。先定位相关路径，再逐步加载。

### 8.4 Session 如何拆分

可以按责任拆 Session：

- Product / Spec Session
- Architecture Session
- Frontend Session
- Backend / Runtime Session
- Eval / Testing Session
- Security / Risk Review Session
- Release / Deployment Session

拆分的目的不是制造更多对话，而是减少 Context 冲突并保留清晰责任。多个 Session 并行时必须避免修改同一文件或共享状态；需要通过明确文件边界、Branch 或 Worktree 隔离。

### 8.5 Rules、Skill、Tool 与 MCP 在开发中的位置

- `Rules`：对所有相关任务持续生效的项目约束。
- `Skill`：一类可重复任务的完整方法、参考资料、脚本和验收规则。
- `Tool`：Agent 可调用的具体能力。
- `MCP`：把外部 Tool 和 Resource 接入 Agent 环境的协议。

当你反复复制同一段开发提示，应判断它属于：

- 永久约束 → Rules
- 可复用工作方法 → Skill
- 确定性操作 → Script / Tool
- 外部系统连接 → MCP / API

### 8.6 Coding Agent 常见失败

- 未读项目就重写已有能力。
- 为了通过测试而修改测试目标。
- 构建成功后声称功能完成。
- 自己生成数据，再用同一逻辑验证自己。
- 用 Mock 证明了真实外部系统链路。
- 修改了超出范围的公共模块。
- 多个 Agent 同时修改同一文件造成覆盖。
- 在错误层加 Patch，留下重复状态和兼容分支。
- 把临时解决方案写进正式文档。
- 未经确认执行部署、发送、删除或生产写操作。

### 8.7 一次高质量 Coding Agent 交付应包含

1. 改了什么，为什么。
2. 关键文件和接口。
3. 完成了哪条用户链路。
4. 运行了哪些测试及结果。
5. 未验证内容与剩余风险。
6. 需要人工完成的验收步骤。
7. 若涉及部署，说明环境、版本和回滚方式。

Anthropic 对大量真实 Coding Agent Session 的研究指出，领域专业知识仍然会放大 Agent 的有效使用；常见模式是人做更多“做什么”的规划判断，Agent 承担更多“怎么做”的执行判断。[Anthropic：Agentic Coding and Persistent Returns to Expertise](https://www.anthropic.com/research/claude-code-expertise)

### 阶段 Gate：实现能否进入系统验收

- 核心需求和 Non-goals 已写成权威 Spec。
- 任务被拆成可验证的 Vertical Slice。
- 每个增量有测试和运行证据。
- Coding Agent 没有越过文件、权限和环境边界。
- 核心用户流程已在真实运行环境中走通，而非只通过单元测试。
- 未验证项和风险被明确记录。

---
