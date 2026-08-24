# Agent Product OS Effect Dashboard Design

## Purpose

Make Skill use visible inside Codex without turning every task into a long audit. The plugin must distinguish direct activation, method influence, and ordinary engineering delivery, then show the evidence chain in an inline card with an optional fullscreen detail view.

## Product decision

Extend the existing `agent-product-os` plugin. Do not create a separate dashboard product.

The plugin contains three cooperating parts:

1. `ship-agent-products` remains the lifecycle decision method.
2. A local stdio MCP server reads and writes bounded, project-local Effect Receipts.
3. An MCP Apps UI renders the selected project's latest receipt and history beside the conversation.

The UI is an inspection surface, not an authority. `PROJECT_STATE.md`, current source, runtime evidence, and user outcomes remain the authorities for maturity and Gate decisions.

## Effect Receipt

Each material Skill run may record one JSON receipt under `.agent-product-os/receipts/`. The receipt records attribution, not general activity telemetry.

Required fields:

- schema version, receipt ID, timestamp, project root, Skill version;
- activation: `DIRECT`, `INFERRED`, or `NOT_OBSERVED`;
- Work Mode, primary Route, Gate before and after;
- review budget and reviews actually used;
- decisions changed, artifacts, evidence, blockers, and next action.

`INFERRED` cannot be promoted to `DIRECT` from similar wording, a status document, or a later model claim. A receipt does not prove that an artifact works; its evidence links must be inspected independently.

## Review budget

Review depth is selected from observable risk, not from task length or agent availability.

| Work Mode | Default review budget | Repeat condition |
|---|---:|---|
| `QUICK` | 0 | Only after a new failure or new irreversible risk |
| `FOCUSED` | 1 targeted review | Only after material contract change or failed review |
| `LIFECYCLE` | 1 review at the current Gate | Only when Gate evidence changes or conflicts |
| `AUDIT` | 1 evidence review plus 1 targeted implementation review when code changes | Only after new evidence, a failed check, or a changed high-risk boundary |

Standards and Spec review are not automatically both required. A task must not re-run a passed review against unchanged evidence. Security review is separate and required only when permissions, credentials, untrusted input, external writes, production boundaries, or sensitive data are affected.

## MCP tools

- `agent_product_record_effect`: validate and persist one receipt inside an explicitly selected project root.
- `agent_product_get_effect`: return the latest receipt and project summary without mutation.
- `agent_product_list_effects`: list bounded receipt summaries with pagination.
- `agent_product_render_dashboard`: return the latest structured data with the dashboard UI resource.

All tools require an absolute project root. The server refuses symlinks, the filesystem root, the user's home directory, the Skill/plugin directory, and receipt paths outside the selected project. Read tools are read-only and closed-world. The record tool is idempotent by receipt ID and never scans task history, global Codex state, or unrelated projects.

## UI

The inline view answers four questions in order:

1. Was the Skill directly observed?
2. Which Route, Gate, and review budget were selected?
3. What decisions and artifacts changed?
4. What is the shortest next action?

The visual signature is an evidence rail: activation, decision, artifact, and outcome are connected but use different attribution states. The interface uses quiet neutral surfaces, one status color per evidence class, compact typography, keyboard focus, and reduced-motion support. It does not use decorative KPI cards or invented effectiveness scores.

## Failure behavior

- Missing receipts: render `NOT_OBSERVED`, not zero effectiveness.
- Invalid receipt: return a field-level error and do not write a partial file.
- Missing `PROJECT_STATE.md`: show receipt evidence only and mark project state unknown.
- Unsupported UI host: tools still return structured content and readable text.
- Stale evidence: show the receipt timestamp and do not describe it as current project truth.

## Acceptance

- Review budgets are enforced by Skill contract tests.
- Receipt schema rejects invalid attribution, traversal, symlinks, and protected roots.
- Reusing a receipt ID is idempotent; conflicting content is rejected.
- MCP tools return structured content and correct annotations.
- Render tool associates one UI resource and remains useful without UI.
- UI renders direct, inferred, and unobserved states, works at narrow width, supports keyboard focus and reduced motion.
- Existing Skill, validator, initializer, and explainer tests remain green.
- Plugin manifest, Skill, TypeScript build, and plugin package all validate.

## Deferred

- Automatic reading of all Codex task history.
- Cloud synchronization or team analytics.
- Always-on sidebar or background monitoring.
- Effectiveness scores inferred from token count, review count, or code volume.
- Production publishing to the universal plugin directory.
