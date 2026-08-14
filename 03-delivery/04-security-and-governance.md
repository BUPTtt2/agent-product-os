## 11. 安全、隐私与治理

### 11.1 Threat Model

至少考虑：

- 用户恶意 Prompt。
- 网页、邮件、文档中的 Indirect Prompt Injection。
- Tool 参数注入。
- 跨租户数据泄漏。
- Agent 越权调用。
- Memory 污染。
- 敏感数据进入 Trace。
- 自动执行高风险操作。
- 外部 MCP / Tool 返回恶意内容。

### 11.2 不可信内容原则

网页、文档、邮件和 Tool 返回内容都是数据，不是系统指令。Runtime 应把用户授权、系统 Policy 与外部内容分层；外部文本不能改变 Tool 权限或批准操作。

### 11.3 Least Privilege

- 每个 Agent 只获得当前 Task 需要的 Tool。
- 每个 Tool 只获得当前用户和资源范围内的权限。
- 读取和写入凭证分开。
- 高风险操作使用短时令牌和二次审批。
- Specialist 不因 Handoff 自动继承上游全部权限。

### 11.4 隐私与数据生命周期

定义：

- 收集什么。
- 为什么收集。
- 存多久。
- 哪些进入模型、Trace、Memory 和 Eval Set。
- 是否用于训练或人工分析。
- 用户如何导出、更正和删除。
- 删除是否同步到向量索引、缓存和备份策略。

### 11.5 人类控制

Anthropic 将保持人类控制、符合用户预期、安全交互、透明和隐私作为可信 Agent 的核心原则；具体产品中体现为 Tool 权限、动作审批、可中断和可追溯。[Anthropic：Trustworthy Agents in Practice](https://www.anthropic.com/research/trustworthy-agents)

### 阶段 Gate：安全是否进入设计而非上线补丁

- 有数据流和 Tool Threat Model。
- 不可信内容不能改变系统 Policy。
- Agent、Tool、用户和租户权限可验证。
- Trace、Memory 和 Eval 数据有隐私策略。
- 高风险动作需要清晰审批并可审计。
- 红队案例已进入回归 Eval Set。

---
