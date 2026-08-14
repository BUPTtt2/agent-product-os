## 13. 常见失败模式：从症状找到根因

| 症状 | 常见根因 | 优先检查 |
|---|---|---|
| 用户觉得答案正确但没用 | 没有完成真实任务 | JTBD、Artifact、下一步行动 |
| Agent 总在追问 | Completion 与信息充分标准不清 | Clarification Policy |
| Agent 不追问直接脑补 | 未区分事实、理解、未知 | State Schema、UX |
| Tool 经常选错 | Tool 描述重叠、暴露过多 | Tool Contract、Routing |
| 写操作重复 | Retry 未结合幂等 | Idempotency、External Effect |
| 页面刷新后丢失 | State 只存在前端或消息中 | Session、Checkpoint |
| 多 Agent 内容重复 | Agent 无真实职责差异 | Split Criteria、Independent Context |
| Multi-Agent 无限讨论 | 无 Termination 和 Artifact | Budget、Stop Condition |
| 最终总结丢失证据 | Aggregator 只接收摘要 | Evidence Ref、Handoff Contract |
| Reviewer 总说通过 | Rubric 模糊、与生成同源偏差 | Deterministic Check、独立 Context |
| RAG 有资料仍幻觉 | 检索不足或证据未绑定 | Retrieval Eval、Citation |
| 成本突然上升 | Context、并行、重试和循环叠加 | Trace、Budget、Model Routing |
| Build 通过但页面不可用 | 把编译当 E2E | Browser / Device Acceptance |
| Demo 很惊艳但没人复用 | 验证了新奇感而非持续价值 | Retention、真实任务 |
| 上线后难以定位问题 | Trace 与业务结果未关联 | ID 链、Product Metrics |
| 自动化不敢开放 | 权限、审批和回滚缺失 | Autonomy Level、Tool Policy |
| Memory 越用越错 | 未验证推测被长期写入 | Write Policy、TTL、Correction |
| Fallback 后质量悄悄下降 | 降级不透明且无 Eval | Model Gateway、Degradation State |
| 多 Session 相互覆盖代码 | 缺少文件和 Branch 边界 | Worktree、Ownership |
| 一直改 Prompt 没改善 | 根因在数据、Tool 或产品流程 | Failure Taxonomy |

---
