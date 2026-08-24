# Output Contract

Keep the response short enough to act on and complete enough to survive a new conversation.

## Routing Report

1. **路由结论**: mode, primary route, current lifecycle stage, current Gate, and deferred route.
2. **目标与成熟度差距**: target delivery level plus the earliest Capability below its target maturity.
3. **要做的决策**: one decision that this turn must resolve.
4. **证据边界**: Current Fact, Historical Evidence, Inference, and Unknown items that affect the decision.
5. **证据缺口**: only gaps that can change the decision or make the action unsafe.
6. **Gate 判断**: PASS, CONDITIONAL, BLOCKED, or NOT ASSESSED, with criterion-level reasons.
7. **本轮产物**: created or updated artifact and its authority path.
8. **风险与禁止项**: owner, mitigation, and actions that cannot yet be taken.

Use `assets/ROUTING_REPORT.md` for a file artifact.

## Project State Update

Write only project-specific state:

- current lifecycle stage and Gate;
- target delivery level and Implementation Coverage;
- confirmed facts with evidence links and verification time;
- unverified assumptions;
- current design decisions and their authority;
- current evidence, not copied logs;
- open risks and blockers;
- decisions needed and responsible authority;
- next shortest verification path;
- a copyable new-conversation prompt.

Do not copy generic knowledge into project state. Link to the applicable method or template instead.

## Final Response Recipe

End every project turn with these slots in order:

1. **Work Mode 与 Route**: `QUICK`, `SLICE`, or `AUDIT`, plus the selected Route, one current outcome, shared execution budget, and scope reason.
2. **本轮实际产出**: only changes and outcomes supported by current evidence.
3. **当前目标完成度**: target delivery level, earliest maturity gap, Route, and Gate state.
4. **当前真实阻塞**: blockers that change safety or the next decision; say `无` when none.
5. **最短复核方式**: the smallest commands or user path that rechecks this turn's claims.
6. **下一项交付动作**: the next concrete artifact, implementation, integration, runtime, user, or production action Codex can perform.
7. **用户或外部责任动作**: the exact decision, permission, credential, environment, or human judgment required from someone else; say `无` when Codex can continue independently.
8. **停止与下一切片**: budget consumed, stop reason, one next slice, and its Gate entry evidence; do not execute it in the same turn.

Do not replace the next delivery action with verification commands or a blocker list. When Gate is `BLOCKED`, continue safe work within current authority and stop only if the next delivery action itself requires new authority, a user decision, or an external state change.
