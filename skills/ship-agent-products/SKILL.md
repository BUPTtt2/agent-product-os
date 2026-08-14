---
name: ship-agent-products
description: Route AI Agent product work through an evidence-gated lifecycle. Use when a user needs to validate an AI product problem, define capability boundaries, design product experience, Agent or Tool contracts, decide whether Multi-Agent is necessary, implement with a coding agent, build Evals, prepare a release, diagnose Agent failures, or resume an existing Agent project without losing decisions and evidence. Do not use for generic AI explanations that require no project decision, artifact, Gate, or next action.
---

# Ship Agent Products

Turn a vague Agent-product request into the minimum current-stage decision, artifact, evidence check, and next Gate. Keep the detailed knowledge base out of context until the selected route requires it.

## Operating Contract

1. Identify whether the request is for learning, designing, implementing, auditing, releasing, resuming, or debugging.
2. Detect the current lifecycle route before recommending architecture or implementation.
3. Inspect project authority and current evidence before applying general guidance.
4. Load only the selected route's primary reference, artifact template, and failure playbook.
5. Produce or update one stage-appropriate artifact.
6. Judge the Gate from external evidence; never treat model claims as completion.
7. Record confirmed facts, unknowns, risks, decisions, and the shortest next verification path.

## Intake

Discover the following from available files, tools, and user context. Ask only for information that cannot be discovered and would materially change the work.

- Target user, situation, job, and externally observable success criterion.
- Current lifecycle stage and the decision the user needs now.
- Existing authority: `PROJECT_STATE.md`, PRD, ADR, contracts, Eval, Trace, Git, build, deployment, or operations evidence.
- Allowed scope, non-goals, and acceptance criteria.
- Real-data, credential, external-system, production-write, privacy, and irreversible-action boundaries.
- Verification available in this turn.

Do not block a learning-only request for project details. Mark missing project facts as `Unknown` and teach through the relevant route.

## Route the Request

Read [references/routing-table.md](references/routing-table.md). Choose one primary route by the decision that must be made next, not by keyword count.

- If a request spans stages, start at the earliest unresolved prerequisite.
- If implementation has begun but the problem or capability boundary is unproven, surface that dependency instead of pretending the project is at Implementation.
- If the user reports a failure, use `debug-failure` first and route the root cause back to its owning lifecycle stage.
- If the request is only a generic definition, answer directly and do not create project artifacts.

State the selected route, current Gate, why it is the earliest unresolved decision, and which route was deliberately deferred.

## Inspect Project State

When a concrete project exists:

1. Search for `PROJECT_STATE.md`, requirements, architecture decisions, contracts, Eval results, traces, runtime entry points, Git state, and deployment evidence.
2. Treat project documents as claims until their volatile facts are rechecked.
3. Prefer the project's explicit authority over generic knowledge, unless current evidence contradicts it.
4. Separate what is true now from what passed historically.
5. Do not redesign an existing Agent solely because the current design differs from this Skill's examples.

If no state file exists and the user asked to build or change the project, copy [assets/PROJECT_STATE.md](assets/PROJECT_STATE.md) into the project's own documentation area. Do not create or modify it for answer-only, review-only, or learning-only requests.

## Load the Minimum Resources

Use progressive disclosure:

1. Always read only this file first.
2. Read `references/routing-table.md` to select a route.
3. Read [references/evidence-and-gates.md](references/evidence-and-gates.md) when judging readiness or presenting facts.
4. Read [references/output-contract.md](references/output-contract.md) when producing the routing report or project-state update.
5. If the Agent Product Engineering Knowledge Base is present, load only the primary reference, template, and playbook named by the selected route.
6. Load a second route only when a concrete dependency or observed failure requires it, and say why.

Do not read the whole knowledge base by default. Do not follow deep reference chains when the current Gate can be decided from the selected resources.

## Produce the Stage Artifact

For a design or planning request, create the route's stage artifact. For implementation, update the project's existing artifact rather than opening a parallel source of truth.

Every artifact must contain:

- decision to make and current status;
- confirmed facts with evidence and check time;
- assumptions and unknowns;
- explicit non-goals and prohibited actions;
- acceptance or Gate criteria;
- risks, owner, and verification action;
- next Gate and shortest next step.

Use [assets/ROUTING_REPORT.md](assets/ROUTING_REPORT.md) when the user needs orientation before a full artifact.

## Validate the Artifact

After creating or updating a recognized lifecycle artifact, run the deterministic [Operational Validator](scripts/validate_agent_product.py):

```bash
python scripts/validate_agent_product.py <project-or-artifact-path>
```

Use `--format json` when another Tool or CI job will consume the result. Fix structural Errors before calling the artifact complete; either fix Warnings or record their owner and smallest verification action in `PROJECT_STATE.md`. A successful Validator run proves only that explicit structure and local Contract relationships satisfy the checks; it does not imply Gate `PASS`, business correctness, current runtime behavior, or release readiness.

## Judge Evidence and Gate

Read `references/evidence-and-gates.md`. Label material claims as `Current Fact`, `Historical Evidence`, `Inference`, or `Unknown`.

Return exactly one Gate state:

- `PASS`: every required criterion has current, externally checkable evidence.
- `CONDITIONAL`: the decision can proceed only under named limits, owners, and follow-up checks.
- `BLOCKED`: a missing dependency, authority, permission, or critical proof prevents safe progress.
- `NOT ASSESSED`: the user did not ask for a readiness decision or evidence is intentionally out of scope.

A model statement, document assertion, HTTP 200, test command exit code, build completion, or attractive Demo is not by itself proof of a user-visible business loop.

## Apply Multi-Agent Necessity Guard

Never introduce Multi-Agent merely because the task is large or a 单 Agent performs poorly.

Before selecting Multi-Agent, show evidence that a simpler single Agent or deterministic Workflow cannot satisfy the task after checking Tool design, Context isolation, State, model capability, and Eval quality. Require at least one substantive split boundary such as permission isolation, incompatible Context, independent verification, parallelizable ownership, or different lifecycle owners. Compare the proposed topology against the simpler baseline on task success, cost, latency, handoff error, and debuggability.

## Persist Without Polluting

At the end of authorized project work:

1. Update the project's `PROJECT_STATE.md` with confirmed facts only.
2. Link detailed evidence instead of copying long logs or the knowledge base.
3. Record assumptions separately from facts.
4. Recheck volatile evidence in a new conversation.
5. Keep one authority for each decision; revise it instead of appending conflicting notes.

Never copy credentials, personal data, or production secrets into project state, prompts, logs, docs, or memory. Require explicit authority, approval, auditability, and rollback before 真实数据写入、external messages、production changes or other 不可逆操作.

## Finish the Turn

Summarize using the contract in `references/output-contract.md`: route, decision, evidence boundary, Gate state, artifact, risks, and next shortest action. Make uncertainty visible. Do not claim that the lifecycle is complete when only the current stage is complete.
