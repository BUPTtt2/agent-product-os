# Handoff Contract Template

> 用途：确保接收 Agent 能继续任务，而不是重新猜测全部上下文。

## Envelope

- `handoff_id`：
- `from_agent`：
- `to_agent`：
- `task_id`：
- `state_version`：
- `created_at`：
- `reason`：

## Payload

- 用户目标：
- 当前子任务：
- 已完成动作：
- 已确认事实：
- 事实来源：
- 尚未验证的推断：
- 当前阻塞：
- 接收方必须完成的动作：
- 完成判据：
- 允许的 Tool 和权限：
- 剩余预算：
- 截止或超时：

## Acceptance

- 接收方是否接受：
- 拒绝原因：能力不匹配 / 信息不足 / 权限不足 / 预算不足
- 缺少字段：
- 回退对象：

## Completion

- 执行结果：
- 新证据：
- State 更新：
- 是否需要再次 Handoff：
- 最终责任 Agent：
