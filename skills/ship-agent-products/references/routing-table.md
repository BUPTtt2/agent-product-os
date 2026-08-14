# Lifecycle Routing Table

Choose the route by the next decision, not by the user's loudest noun. When several rows match, select the earliest unresolved prerequisite.

| Route | Use when the next decision is | Gate | Primary knowledge path when the companion knowledge base is available | Artifact | Failure playbook |
|---|---|---|---|---|---|
| `validate-problem` | Is there a real, valuable user problem that merits intervention? | Problem-Solution Fit | `01-product/01-problem-discovery.md` | Problem Brief | `04-playbooks/01-product-and-discovery-pitfalls.md` |
| `define-capability` | What can be Guaranteed, Best Effort, Escalated, or Prohibited given Scenario, Data, Model, Tool, Experience, and Economics? | Capability Feasibility | `01-product/02-feasibility-and-boundaries.md` | Capability Boundary | `04-playbooks/01-product-and-discovery-pitfalls.md` |
| `design-experience` | How will users understand, approve, correct, pause, recover, and take over the AI behavior? | Product & UX | `01-product/03-product-experience.md` | Experience State Map | `04-playbooks/01-product-and-discovery-pitfalls.md` |
| `design-agent` | What Goal, Loop, Context, State, Memory, Guardrail, budget, and termination contract should govern one Agent? | Agent Architecture | `02-agent-engineering/01-agent-runtime.md` | Agent Contract | `04-playbooks/03-runtime-component-pitfalls.md` |
| `design-tool` | What Tool schema, permission, idempotency, timeout, error, audit, and side-effect contract is required? | Agent Architecture | `02-agent-engineering/02-tools-context-state-memory.md` | Tool Contract | `04-playbooks/03-runtime-component-pitfalls.md` |
| `design-multi-agent` | Has a simpler baseline failed for structural reasons, and which collaboration topology is justified? | Multi-Agent Necessity | `02-agent-engineering/03-multi-agent.md` | Multi-Agent Decision | `04-playbooks/02-agent-and-multi-agent-pitfalls.md` |
| `implement-with-coding-agent` | How will an accepted design become a verified vertical slice without losing project truth? | Implementation | `03-delivery/01-coding-agent-delivery.md` | Project State | `04-playbooks/04-delivery-and-production-pitfalls.md` |
| `evaluate-agent` | What test set, metrics, baseline, regression policy, and release threshold demonstrate capability? | Release Candidate | `03-delivery/02-evals.md` | Eval Plan | `04-playbooks/04-delivery-and-production-pitfalls.md` |
| `release-operate` | Can the product be released, observed, rolled back, operated, and economically sustained? | Production Learning | `03-delivery/03-production-reliability.md` | Release Gate | `04-playbooks/04-delivery-and-production-pitfalls.md` |
| `debug-failure` | What observed symptom, owning layer, root cause, correction, and regression proof explain a failure? | Root Cause and Regression | `04-playbooks/05-debugging-decision-trees.md` | Failure Record | `04-playbooks/00-failure-overview.md` |

## Route Precedence

1. Safety and authority blockers override every route.
2. `debug-failure` takes precedence for an observed regression or production incident.
3. An unresolved earlier Gate takes precedence over later-stage implementation preferences.
4. `design-multi-agent` may follow `design-agent`, but cannot replace an untested single-Agent or Workflow baseline.
5. `release-operate` requires current Eval and recovery evidence; historical Demo success is insufficient.

## Maturity-Aware Routing

Lifecycle and implementation maturity are separate. For every Capability required by the target delivery level:

1. Record target and observed maturity in `Implementation Coverage`.
2. Use `DOCUMENTED` as the ceiling when only a PRD, design, Contract, plan, screenshot, or status document exists.
3. Choose the earliest Capability below target maturity, then map its gap to a Route.

| Earliest gap | Route |
|---|---|
| Missing problem, boundary, experience, Agent, Tool, or Multi-Agent decision | The corresponding design Route |
| Design exists but source implementation or real integration is missing | `implement-with-coding-agent` |
| Current implementation behaves differently from its Contract or target user task | `debug-failure`, then the owning design or implementation Route |
| Runtime path works but representative quality, recovery, regression, or comparison evidence is missing | `evaluate-agent` |
| Eval passes but rollout, monitoring, rollback, ownership, or production learning is missing | `release-operate` |

Never skip Implementation because design documentation is detailed. If code, runtime, user, or production access is unavailable, record `Unknown`; do not promote maturity.

## Minimal Standalone Fields

If the companion knowledge base is unavailable, do not invent detailed doctrine. Produce the named artifact with the common fields required by `SKILL.md`, plus:

- Problem Brief: user, situation, job, current alternative, pain evidence, AI necessity, cheapest falsification.
- Capability Boundary: scenario, data coverage, model baseline, Tool access, UX fallback, economics, four capability tiers.
- Experience State Map: normal, waiting, approval, partial success, failure, recovery, cancellation, human takeover.
- Agent Contract: goal, inputs, outputs, Loop, Context, Tool, State, Memory, Guardrails, budget, termination, trace.
- Tool Contract: input/output schema, authority, side effects, idempotency, timeout, retry, error taxonomy, audit.
- Multi-Agent Decision: simpler baseline, failure evidence, split boundary, topology, Handoff, ownership, termination, comparison Eval.
- Project State: use `assets/PROJECT_STATE.md`.
- Eval Plan: dataset slices, baseline, metrics, threshold, graders, regression policy, version dimensions.
- Release Gate: SLO, alerts, rollout, rollback, fallback, on-call, privacy, cost, Go decision.
- Failure Record: symptom, scope, reproduction, owning layer, evidence, root cause, fix, regression case, prevention.
