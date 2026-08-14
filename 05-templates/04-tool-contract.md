# Tool Contract Template

> 用途：把 Tool 定义为可审计的能力和风险边界，而不是函数名列表。

## Tool Identity

- 名称：
- 业务目的：
- Read / Write / External Side Effect：
- Owner：
- 上游系统：

## Invocation

- 适用条件：
- 禁止条件：
- 参数 Schema：
- 必填字段：
- 枚举与边界：
- 前置权限：
- Idempotency Key：

## Result

- 成功 Schema：
- 失败 Schema：
- Partial Success 表达：
- 数据新鲜度：
- 来源与证据字段：
- 是否允许重试：

## Side Effects

- 会改变什么业务状态：
- 影响范围：
- 可逆性：
- Dry Run：
- 审批要求：
- 回滚方式：
- 审计事件：

## Failure Semantics

| 错误码 | 含义 | Agent 应对 | 是否重试 | 是否升级给人 |
|---|---|---|---|---|
| | | | | |

## Security

- 最小权限：
- 秘密信息处理：
- 不可信 Tool Output 的隔离：
- 输入输出脱敏：
- Rate Limit：

## Verification

- Contract Test：
- Mock / Sandbox：
- 生产健康检查：
- 版本兼容策略：
