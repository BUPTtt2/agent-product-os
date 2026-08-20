# Agent Product OS Effect Dashboard Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add bounded Effect Receipts, review budgets, a local MCP server, and an in-conversation dashboard to the existing Agent Product OS plugin.

**Architecture:** The Skill writes explicit attribution guidance and review budgets. A TypeScript stdio MCP server owns receipt validation and project-local persistence, while a decoupled render tool returns a bundled MCP Apps UI resource. Existing project state remains authoritative.

**Tech Stack:** TypeScript, Node.js 20+, `@modelcontextprotocol/sdk`, Zod, Node test runner, Python Skill contract tests, MCP Apps UI.

**Spec:** `docs/superpowers/specs/2026-08-20-effect-dashboard-design.md`

## Global Constraints

- Never infer direct activation without a receipt or direct task evidence.
- Never scan the user home directory, global Codex state, or unrelated projects.
- Refuse symlinks and protected project roots.
- Do not repeat a passed review against unchanged evidence.
- Keep MCP tools usable when the host does not render UI.
- Keep all receipt data local to the selected project.

---

### Task 1: Review budget contract

**Files:**
- Modify: `tests/ship-agent-products/test_contract.py`
- Modify: `skills/ship-agent-products/references/continuity-and-scope.md`
- Modify: `skills/ship-agent-products/SKILL.md`

**Interfaces:**
- Produces: Work Mode review-budget rules consumed by future Skill runs and Effect Receipts.

- [ ] Add failing contract assertions for all four budgets and repeat conditions.
- [ ] Run the contract test and confirm it fails because review-budget terms are absent.
- [ ] Add the minimum review-budget policy to the continuity reference and Skill operating contract.
- [ ] Run the contract test and confirm it passes.

### Task 2: Effect Receipt domain and persistence

**Files:**
- Create: `mcp-server/src/effect-receipt.ts`
- Create: `mcp-server/src/project-boundary.ts`
- Create: `mcp-server/test/effect-receipt.test.ts`
- Create: `mcp-server/test/project-boundary.test.ts`
- Create: `mcp-server/package.json`
- Create: `mcp-server/tsconfig.json`

**Interfaces:**
- Produces: `EffectReceiptSchema`, `recordEffect`, `getLatestEffect`, and `listEffects`.

- [ ] Write failing tests for schema validation, protected roots, symlinks, traversal, idempotency, and conflict detection.
- [ ] Run targeted tests and confirm expected failures.
- [ ] Implement the minimal domain and persistence functions.
- [ ] Run targeted tests and confirm they pass.

### Task 3: MCP tools and UI resource

**Files:**
- Create: `mcp-server/src/server.ts`
- Create: `mcp-server/src/dashboard-resource.ts`
- Create: `mcp-server/ui/dashboard.html`
- Create: `mcp-server/test/server.test.ts`
- Create: `mcp-server/test/dashboard.test.ts`

**Interfaces:**
- Consumes: Effect Receipt domain functions.
- Produces: four `agent_product_*` MCP tools and `ui://agent-product-os/effect-dashboard.html`.

- [ ] Write failing tests for tool annotations, structured content, UI association, empty state, responsive layout, focus, and reduced motion.
- [ ] Run targeted tests and confirm expected failures.
- [ ] Implement tools, resource registration, and the evidence-rail UI.
- [ ] Run targeted tests and confirm they pass.

### Task 4: Plugin packaging and user guidance

**Files:**
- Create: `.mcp.json`
- Modify: `.codex-plugin/plugin.json`
- Modify: `README.md`
- Modify: `tests/ship-agent-products/test_contract.py`

**Interfaces:**
- Consumes: built MCP server at `mcp-server/dist/server.js`.
- Produces: installable `agent-product-os` plugin version `0.5.0`.

- [ ] Add failing package assertions for MCP wiring and visible dashboard capability.
- [ ] Run tests and confirm expected failures.
- [ ] Add local stdio MCP configuration, manifest capability, and concise usage guidance.
- [ ] Build the MCP server and run all Node and Python tests.

### Task 5: Validation and local reinstall

**Files:**
- Modify: plugin version cachebuster through the official update helper.

**Interfaces:**
- Produces: validated local plugin available to a new Codex task.

- [ ] Run TypeScript type-check and production build.
- [ ] Run the complete Node and Python test suites.
- [ ] Run Skill quick validation and plugin validation.
- [ ] Inspect the final diff for credentials, absolute developer paths, generated residue, and stale rules.
- [ ] Update the plugin cachebuster and reinstall from the configured local marketplace.
- [ ] Start a new Codex task and call the dashboard render tool against a temporary fixture project.
