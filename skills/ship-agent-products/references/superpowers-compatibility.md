# Superpowers Compatibility Contract

Agent Product OS owns **one shared budget** for the current outcome. A downstream Skill may change how that outcome is implemented, but it cannot create a second budget, widen the Route, advance the next Gate, or restart review counts.

Host and user instructions remain authoritative. Agent Product OS never grants permission to spawn subagents, write externally, or bypass approvals.

## Compatibility Matrix

| Downstream Skill | Compatible use inside the current outcome | Budget rule |
|---|---|---|
| `superpowers:brainstorming` | Clarify a material product decision before implementation | Existing approval remains valid; do not reopen approved scope merely because another Skill loaded |
| `superpowers:writing-plans` | Describe the one selected vertical slice | A plan step or task does not create a new review unit; do not plan later Routes or Gates |
| `superpowers:executing-plans` | Execute the one selected slice inline | Check the shared budget before starting another implementation unit |
| `superpowers:subagent-driven-development` | Use only when delegation is authorized and at least two tasks are genuinely independent | At most the mode's subagent budget; one slice-level review replaces per-task review pairs |
| `superpowers:test-driven-development` | Red–Green–Refactor the behavior required by the current acceptance criterion | Test iterations are verification, not new implementation units; do not expand the feature set |
| `superpowers:systematic-debugging` | Diagnose an observed failure that blocks the current outcome | Route the root cause back to the current slice; unrelated hardening becomes backlog |
| `superpowers:requesting-code-review` or `code-review` | Perform the single review selected for the current risk | Standards and Spec are alternative lenses unless the user explicitly requests both |
| `superpowers:receiving-code-review` | Repair a rejected current criterion | One repair round; immediate findings are limited to current acceptance, security, data loss, and unauthorized writes |
| `superpowers:verification-before-completion` | Run focused verification and the relevant existing full suite | Verification does not consume the review budget; repeated unchanged suites do not add evidence |
| `pristine` | Keep one source of truth and hand off long sessions | Around 15 turns, persist the current slice state and continue in a fresh task instead of extending the session |

## Precedence

1. User, system, developer, permissions, and project instructions.
2. Agent Product OS outcome, Route, Gate, safety boundary, and shared budget.
3. Downstream process Skills inside that boundary.
4. Framework- or language-specific guidance.

If a downstream Skill requires more reviews, subagents, implementation units, or elapsed time than the shared budget permits, keep the useful method but stop its repetition. Record unresolved work as the next slice; do not silently widen the current one.

## Review Finding Triage

- `NOW`: security, data corruption, unauthorized writes, irreversible harm, or a failed current acceptance criterion.
- `NEXT_SLICE`: necessary capability that belongs to a different Route or Gate.
- `BACKLOG`: robustness, scale, elegance, or production hardening that does not cause the current failure.

Only `NOW` can consume the single repair round. A second `NOW` finding after that round changes the Gate to `CONDITIONAL` or `BLOCKED` and ends the turn with a reproducible handoff.
