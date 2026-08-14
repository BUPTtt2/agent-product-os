# Evidence and Gate Policy

## Evidence Labels

- `Current Fact`: directly rechecked in this turn from an authoritative source, running system, current Git state, current Eval, Trace, browser flow, or external side effect.
- `Historical Evidence`: valid evidence from an earlier check whose underlying state may have changed.
- `Inference`: a reasoned conclusion derived from named evidence, not directly observed.
- `Unknown`: material information that has not been established.

Never silently promote Historical Evidence, Inference, or Unknown into Current Fact.

## Capability Maturity

Use maturity to answer whether a designed capability exists at the level required by the current target.

| Maturity | Meaning | Minimum evidence |
|---|---|---|
| `ABSENT` | No accepted design or implementation is established | Explicit gap or search result |
| `DOCUMENTED` | Requirement, design, or Contract exists | Authority link |
| `IMPLEMENTED` | Corresponding source exists | Code path or commit |
| `INTEGRATED` | Real upstream, downstream, Tool, or business path is connected | Integration, API, or real-data evidence |
| `RUNTIME_VERIFIED` | The current version executed through the required path | Current Trace, API, browser, E2E, or Eval evidence with check time |
| `USER_VERIFIED` | The target user or authorized grader completed and judged the outcome | User acceptance or grader result |
| `PRODUCTION_PROVEN` | Production outcomes remain observable over time | Production outcome, SLO, operation, and learning evidence |

Evidence is monotonic: a higher maturity requires evidence for its lower levels too. A document cannot prove `IMPLEMENTED`; source alone cannot prove `INTEGRATED`; an HTTP 200, build, unit test, or attractive Demo cannot prove `USER_VERIFIED`; a release plan cannot prove `PRODUCTION_PROVEN`.

Record `PARTIAL` when the next maturity gap can be closed within current authority. Record `BLOCKED` when the next gap requires missing authority, permission, dependency, or critical proof. Both states require a concrete next delivery action; `BLOCKED` also requires the external owner and prohibited later action.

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
