# Continuity and Scope Policy

## Trigger Contract

Implicit activation is appropriate only when a concrete Agent product needs its next product decision, delivery slice, evidence Gate, resumption, or audit. Explicit `$ship-agent-products` invocation is the reliable override.

Do ordinary work without this Skill for generic Agent education, résumé or presentation writing, ordinary CRUD, visual-only demos, isolated known bugs, and documentation that does not change an Agent product decision. A pinned project re-evaluates applicability on every request; pinning preserves project continuity, not permanent execution control.

## Work Mode Decision

| Signal | Mode |
|---|---|
| One bounded answer or decision with no project mutation | `QUICK` |
| One accepted vertical slice, Contract, design decision, implementation, or Eval | `SLICE` |
| Existing-project resumption, evidence dispute, release claim, observed failure, or risky action | `AUDIT` |

Lifecycle is project state, not a work mode. A product can span discovery through operations across many tasks while the current turn remains one `SLICE` or `AUDIT`.

Any production write, external message, deletion, payment, permission change, device control, real-data write, or other irreversible action uses `AUDIT`. Authority, blast radius, auditability, rollback, and human approval remain required.

## Scope Budget

- `QUICK`: no Project State creation, lifecycle inventory, implementation, subagent, review, or Effect Receipt.
- `SLICE`: one Route, one externally observable outcome, one implementation unit, one stage artifact, and no later Gate.
- `AUDIT`: one evidence question; begin read-only and perform at most one smallest authorized repair for the current failed criterion.

Depth and breadth are independent. “深入” expands terminology, alternatives, contracts, failure behavior, evidence, and Eval inside the current Route. It does not add another lifecycle stage.

## Time and Execution Budget

The canonical limits live in `assets/EXECUTION_BUDGET.json`:

- `QUICK`: answer directly; no execution loop.
- `SLICE`: 45-minute soft limit, 90-minute hard limit, one implementation unit, at most two authorized subagents, one review, and one repair round.
- `AUDIT`: 30-minute soft limit, 60-minute hard limit, one implementation unit, at most one authorized subagent, one review, and one repair round.

Before spawning a subagent, starting review, starting repair, or crossing into another Route or Gate, run:

```bash
python "$SKILL_ROOT/scripts/check_execution_budget.py" \
  --mode SLICE --elapsed-minutes 30 --implementation-units 1 \
  --subagents 0 --reviews 0 --repair-rounds 0 --scope-changes 0
```

- `CONTINUE`: remain inside the current outcome.
- `STOP_AFTER_ATOMIC_ACTION`: finish the current safe file write or test, persist evidence and handoff, then end.
- `STOP_NOW`: stop new mutation, preserve recoverable state, and report the boundary.

“继续”“不要停” means continue without needless confirmation inside the approved outcome. It does not authorize another implementation unit, Route, Gate, review loop, or irreversible action.

## Review Budget

Treat review as a bounded decision, not an always-on loop:

- `QUICK`: 0 reviews.
- `SLICE`: at most 1 targeted review of the current acceptance boundary.
- `AUDIT`: at most 1 review selected by the observed risk.

Do not repeat a passed review against unchanged evidence. A failed current criterion may use one repair round; re-run only the focused check that failed plus the relevant existing full suite. A second review is not created by plan tasks, components, subagents, Standards/Spec axes, or a reviewer discovering ordinary hardening opportunities.

Security review is selected only for changed permissions, credentials, untrusted input, sensitive data, external writes, production boundaries, or irreversible actions. Ordinary robustness and scale findings outside the current failure go to the next slice or backlog.

## Compatibility With Other Process Skills

Read [superpowers-compatibility.md](superpowers-compatibility.md) when another process Skill is active. Agent Product OS owns the outcome and shared budget; downstream Skills supply methods inside it.

## Conversation and Project Continuity

### Same conversation

Reuse confirmed decisions while they remain current. End the task when the selected outcome is complete, the budget stops, or the next action belongs to another Gate.

### New conversation in the same project

1. Read `AGENTS.md` and `PROJECT_STATE.md` when present.
2. Recheck volatile Git, runtime, data, test, deployment, and external-system facts relevant to the requested outcome.
3. Select one current Route and one outcome.
4. Do not reconstruct project truth from chat memory alone.

### Project Pin

When the user explicitly wants this method available for Agent product work in the project, run:

```bash
python "$SKILL_ROOT/scripts/init_agent_product_project.py" --pin -- "/absolute/project-root"
```

The managed `AGENTS.md` block is idempotent and preserves unrelated rules. It routes only applicable Agent product work; it does not attach the Skill to every future request.

## Handoff Minimum

Record the selected outcome, current Route and Gate, current evidence, budget consumed, unfinished boundary, and exactly one next slice. A fresh task resumes from project authority rather than carrying a long conversation indefinitely.
