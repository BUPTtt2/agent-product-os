# Evidence and Gate Policy

## Evidence Labels

- `Current Fact`: directly rechecked in this turn from an authoritative source, running system, current Git state, current Eval, Trace, browser flow, or external side effect.
- `Historical Evidence`: valid evidence from an earlier check whose underlying state may have changed.
- `Inference`: a reasoned conclusion derived from named evidence, not directly observed.
- `Unknown`: material information that has not been established.

Never silently promote Historical Evidence, Inference, or Unknown into Current Fact.

## Evidence Strength

Prefer evidence nearest to the user-visible outcome:

1. Completed real business outcome with authorized, externally observable effects.
2. End-to-end flow with real dependencies and traceable state transitions.
3. Agent Eval on representative cases with versioned model, prompt, Tool, and dataset.
4. Component or integration test for a named contract.
5. Deterministic unit or schema test.
6. Build, lint, HTTP status, screenshot, log excerpt, or document claim.
7. Model self-report or unverified human recollection.

Lower levels can support a Gate criterion but cannot substitute for a higher-level outcome when the criterion concerns the outcome.

## Gate Decision

Use one state:

- `PASS`: every required criterion has current evidence and no unresolved critical risk.
- `CONDITIONAL`: proceed only within explicit constraints; name owner, deadline or trigger, monitoring, and rollback.
- `BLOCKED`: critical evidence, permission, authority, dependency, or safe rollback is absent.
- `NOT ASSESSED`: readiness was not requested or the evidence needed to judge is outside the current scope.

For each failed or conditional criterion, record:

- missing evidence;
- risk if ignored;
- smallest verification action;
- owner or decision authority;
- which later actions remain prohibited.

## Gate Summary

| Gate | Minimum decision question |
|---|---|
| Problem-Solution Fit | Is the user problem evidenced, consequential, and cheaper to falsify than to build? |
| Capability Feasibility | Can the system meet a measurable baseline within data, model, Tool, UX, safety, and economic limits? |
| Product & UX | Can users understand, correct, approve, recover, and take over every consequential state? |
| Agent Architecture | Are Goal, Loop, Tool, Context, State, Memory, Guardrail, budget, termination, and trace contracts explicit? |
| Multi-Agent Necessity | Does evidence justify coordination complexity over a simpler baseline? |
| Implementation | Does a current vertical slice satisfy acceptance criteria through the real user path? |
| Release Candidate | Do representative Evals, recovery tests, versioning, and operational controls meet release thresholds? |
| Production Learning | Can outcomes, failures, cost, and feedback be traced into safe product improvement? |
| Root Cause and Regression | Is the cause supported by reproduction evidence and guarded by a regression check? |
