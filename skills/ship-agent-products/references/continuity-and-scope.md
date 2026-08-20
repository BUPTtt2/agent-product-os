# Continuity and Scope Policy

## Trigger Contract

The Skill may activate implicitly when the request matches its description. Explicit `$ship-agent-products` invocation is the reliable override when the user wants this exact method. Do not claim that one invocation permanently attaches the Skill to every later message.

If a later request is unrelated to Agent product work, do ordinary work without forcing this lifecycle. If the request advances the same Agent product, recover its authority and continue the relevant Route even when the user does not repeat the whole background.

## Work Mode Decision

| Signal | Mode |
|---|---|
| Generic definition or one bounded local decision | `QUICK` |
| One named Route, Contract, architecture decision, or Eval | `FOCUSED` |
| A pain point intended to become a continuing product | `LIFECYCLE` |
| Existing-project resumption, handoff, failure, or release claim | `AUDIT` |

Any requested production write, external message, deletion, payment, permission change, device control, or other irreversible action uses `AUDIT` even when the prompt is only one sentence. The response may remain concise, but authority, blast radius, auditability, rollback, and human approval must be checked before action.

Mode controls breadth and persistence, not expertise. A `QUICK` answer can still contain a precise decision. A `FOCUSED` Agent or Multi-Agent design should be technically deep. `LIFECYCLE` does not mean completing every stage in one turn; it means maintaining continuity while advancing the earliest unresolved Gate.

## Scope Budget

- `QUICK`: no Project State, no lifecycle inventory, zero or one primary reference, no unrelated artifacts.
- `FOCUSED`: one primary Route, one artifact, its evidence policy, and at most one prerequisite Route when current evidence proves it is blocking.
- `LIFECYCLE`: read Project State, select one current Route, update the authoritative artifact and state; do not execute later stages speculatively.
- `AUDIT`: begin read-only, compare claims with source/integration/runtime/user evidence, then continue only the smallest authorized delivery action.

When the request names explicit non-goals, enforce them as a scope boundary. Do not add commercial, release, architecture, or implementation work to a bounded decision unless it is a proven prerequisite.

## Review Budget

Treat review as a bounded verification action, not as an always-on loop:

- `QUICK`: 0 reviews. Recheck only after a new failure or a newly discovered irreversible risk.
- `FOCUSED`: at most 1 targeted review of the changed Contract or implementation boundary.
- `LIFECYCLE`: 1 review at the current Gate. Do not review deferred lifecycle stages.
- `AUDIT`: 1 evidence review; add at most 1 targeted implementation review only when this turn changes code.

Do not repeat a passed review against unchanged evidence. Re-review only after a failed check, material Contract change, new conflicting evidence, or a changed high-risk boundary. Standards and Spec axes are alternatives selected by the observed risk, not a mandatory pair. Add a security review only when the task changes permissions, credentials, untrusted input, sensitive data, external writes, production boundaries, or irreversible actions.

Record the selected review budget and reviews used in the Effect Receipt when one is produced. Reaching the budget ends review unless a repeat condition above is present; it does not weaken the current Gate criteria.

## Depth Contract

When the user asks for detailed, professional, deep, comprehensive, architectural, Agent, Tool, Memory, State, Multi-Agent, framework, failure-recovery, security, or Eval analysis, expand within the current Route:

1. Define the decision and vocabulary precisely.
2. Compare realistic alternatives and the simpler baseline.
3. Specify object, input/output, State, authority, lifecycle, and termination where applicable.
4. Expose failure modes, degraded behavior, observability, and recovery.
5. Define evidence, Eval, and falsification criteria.
6. Separate current decision from deferred lifecycle work.

A list of terms is not a deep artifact. Depth ends in a decision, Contract, topology, testable hypothesis, or Gate criteria.

## Conversation and Project Continuity

### Same conversation

Use earlier confirmed decisions while they remain in context, but re-evaluate Skill applicability for each request. Do not force the Skill onto unrelated work.

### New conversation in the same project

1. Read `AGENTS.md` and `PROJECT_STATE.md` when present.
2. Recheck volatile Git, runtime, data, test, deployment, and external-system facts.
3. Resume from the earliest Capability below target maturity.
4. Do not reconstruct project truth from chat memory alone.

### Project Pin

When the user says this project should always use the Skill for Agent product work, run:

```bash
python "$SKILL_ROOT/scripts/init_agent_product_project.py" --pin -- "/absolute/project-root"
```

The script creates `PROJECT_STATE.md` when missing and manages one bounded block in `AGENTS.md`. It preserves existing rules and is idempotent. Without `--pin`, it initializes state only. It rejects symbolic links, non-regular target files, and protected project roots; do not bypass those failures with manual writes.

### Different project or projectless chat

Do not carry another project's decisions, maturity, evidence, or confidential facts. Start a new Project State only after the user establishes a continuing product project.

## Handoff Minimum

For a new conversation, the durable state must identify:

- target user, pain, outcome, and delivery level;
- current Route and Gate;
- Capability maturity and locatable evidence;
- decisions and explicit non-goals;
- risks, permissions, and real-data boundary;
- next Codex delivery action, external responsibility, and shortest recheck.

The Skill provides the method; the project files provide the memory; current tools provide the live facts.
