# Output Contract

Keep the response short enough to act on and complete enough to survive a new conversation.

## Routing Report

1. **路由结论**: mode, primary route, current lifecycle stage, current Gate, and deferred route.
2. **要做的决策**: one decision that this turn must resolve.
3. **证据边界**: Current Fact, Historical Evidence, Inference, and Unknown items that affect the decision.
4. **证据缺口**: only gaps that can change the decision or make the action unsafe.
5. **Gate 判断**: PASS, CONDITIONAL, BLOCKED, or NOT ASSESSED, with criterion-level reasons.
6. **本轮产物**: created or updated artifact and its authority path.
7. **风险与禁止项**: owner, mitigation, and actions that cannot yet be taken.
8. **下一步**: the shortest verification action that reduces the most important uncertainty.

Use `assets/ROUTING_REPORT.md` for a file artifact.

## Project State Update

Write only project-specific state:

- current lifecycle stage and Gate;
- confirmed facts with evidence links and verification time;
- unverified assumptions;
- current design decisions and their authority;
- current evidence, not copied logs;
- open risks and blockers;
- decisions needed and responsible authority;
- next shortest verification path;
- a copyable new-conversation prompt.

Do not copy generic knowledge into project state. Link to the applicable method or template instead.
