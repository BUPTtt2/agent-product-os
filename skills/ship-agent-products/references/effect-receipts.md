# Effect Receipt Contract

## Purpose

Record what the selected Skill changed without claiming credit for ordinary engineering work. Effect Receipts are project-local attribution evidence, not completion evidence or activity telemetry.

## When to record

Record one receipt at the end of a concrete-project `SLICE` or `AUDIT` turn when the Skill materially selected a Route, changed a decision, produced or updated an artifact, changed a Gate, or enforced a safety boundary.

Do not record a receipt for `QUICK`, generic learning, unrelated CRUD, an answer-only turn with no material Agent-product decision, or a turn where project-local writes are outside authority.

## Attribution

| Value | Required evidence |
|---|---|
| `DIRECT` | This selected Skill was loaded and governed the current turn. Explicit user invocation is not required. |
| `INFERRED` | A historical audit finds method-shaped artifacts or decisions but no direct activation record. |
| `NOT_OBSERVED` | No direct or method-influence evidence is available. |

Never promote `INFERRED` to `DIRECT` from similar wording, `PROJECT_STATE.md`, a screenshot, or a later model claim.

## Required content

Use schema version `1.1`. Include a unique receipt ID, UTC timestamp, canonical absolute project root, selected Skill version, attribution, Work Mode, Route, Gate before and after, review budget and reviews used, decisions changed, artifacts, evidence, blockers, and one next action. Also include `executionBudget`: elapsed/soft/hard minutes, implementation units, subagent budget/usage, repair budget/usage, scope changes, and the stop reason.

Version `1.0` receipts remain readable for history. New work must use `1.1`; legacy `FOCUSED` and `LIFECYCLE` values are display-only history and cannot start a new unbounded execution mode.

Engineering delivery belongs in `artifacts` or `evidence`; describe it as Skill-attributed only when the Skill changed the decision that produced it. A receipt can show `DIRECT` activation while the Gate remains `BLOCKED`.

## Plugin tools

When `agent_product_record_effect` is available, use it to validate and persist the receipt. To show the result:

1. Call `agent_product_get_effect` for the selected project.
2. Pass the returned project root and receipt to `agent_product_render_dashboard`.

Use `agent_product_list_effects` only when the user asks for history or comparison. Do not render after every Tool call.

The tools reject protected roots, symbolic links, traversal, invalid attribution, and conflicting reuse of a receipt ID. Tool success proves only that the receipt is structurally valid and locally persisted.
