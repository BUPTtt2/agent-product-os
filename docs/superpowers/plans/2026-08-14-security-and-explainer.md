# Agent Product OS Security and Explainer Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Close path and Eval trust-boundary defects, then ship a README, lifecycle diagram, and offline static explainer for Agent Product OS.

**Architecture:** Python scripts enforce canonical project containment and no-follow file access at the filesystem boundary. Documentation exposes one progressive-disclosure model, while a dependency-free static site provides the interactive explanation without becoming another source of product truth.

**Tech Stack:** Python 3.12 standard library, unittest, Markdown, HTML5, CSS, vanilla JavaScript.

## Global Constraints

- No network dependency or external write is required by the Skill or the site.
- Security checks fail closed on symbolic links and protected roots.
- Existing knowledge files remain the detailed authority; README and site route into them.
- Every behavior change follows RED, GREEN, REFACTOR.

---

### Task 1: Initializer filesystem boundary

**Files:**
- Modify: `tests/ship-agent-products/test_eval_harness.py`
- Modify: `skills/ship-agent-products/scripts/init_agent_product_project.py`

**Interfaces:**
- Produces: `UnsafeProjectPathError`, protected-root validation, no-follow regular-file reads, atomic writes.

- [ ] Add tests for linked `AGENTS.md`, dangling linked `PROJECT_STATE.md`, protected roots, and ordinary/idempotent initialization.
- [ ] Run the targeted initializer tests and confirm the new cases fail for the demonstrated vulnerability.
- [ ] Implement fail-closed path and file operations.
- [ ] Run the targeted and full initializer suites to GREEN.

### Task 2: Validator containment boundary

**Files:**
- Modify: `tests/ship-agent-products/test_validator.py`
- Modify: `skills/ship-agent-products/scripts/validate_agent_product.py`

**Interfaces:**
- Produces: canonical validation root on each `Artifact`; rejection of linked scan targets and outside-root references.

- [ ] Add tests for a linked Markdown artifact, explicit linked target, outside-root Markdown link, and outside-root Release Evidence.
- [ ] Run the targeted Validator tests and confirm RED.
- [ ] Enforce canonical containment during discovery and reference validation.
- [ ] Run Validator tests to GREEN.

### Task 3: Live Eval tool-log boundary

**Files:**
- Modify: `tests/ship-agent-products/test_eval_harness.py`
- Modify: `skills/ship-agent-products/scripts/run_skill_evals.py`
- Modify: `tests/ship-agent-products/eval_scenarios.json`

**Interfaces:**
- Produces: `forbidden_discovery_events(log: str) -> list[str]` and `tool-log-boundary` live failure.

- [ ] Add failing tests proving final JSON cannot hide forbidden discovery commands.
- [ ] Implement normalized Tool-log inspection and attach it to live scoring.
- [ ] Add a packaging security scenario and run harness tests to GREEN.

### Task 4: Skill and README contract

**Files:**
- Modify: `skills/ship-agent-products/SKILL.md`
- Modify: `skills/ship-agent-products/references/continuity-and-scope.md`
- Modify: `README.md`
- Modify: `tests/ship-agent-products/test_contract.py`

**Interfaces:**
- Produces: one authoritative explanation and shell-safe command contract.

- [ ] Add contract assertions for no-follow boundaries, protected roots, safe argv examples, and site links; confirm RED.
- [ ] Rewrite the relevant Skill and README sections to match implemented behavior.
- [ ] Run Contract and Skill Eval static checks to GREEN.

### Task 5: Offline explainer site

**Files:**
- Create: `site/index.html`
- Create: `site/styles.css`
- Create: `site/app.js`
- Create: `site/README.md`
- Create: `tests/ship-agent-products/test_explainer_site.py`

**Interfaces:**
- Produces: an offline documentation site with lifecycle selection, use-case routes, artifact map, and copyable commands.

- [ ] Add structural tests for required sections, local assets, accessible controls, reduced motion, and forbidden placeholder/copy patterns; confirm RED.
- [ ] Implement semantic HTML content and lifecycle interaction.
- [ ] Implement responsive tokens, focus states, and reduced-motion behavior.
- [ ] Run site tests and serve locally for browser inspection.

### Task 6: Full verification and publication-ready state

**Files:**
- Modify only when verification reveals a concrete defect.

- [ ] Run all  security, Validator, Contract, and static Eval tests.
- [ ] Run Skill quick validation, JSON validation, `git diff --check`, and secret/path scans.
- [ ] Inspect the site at desktop and mobile widths in a real browser.
- [ ] Reinstall the Plugin with a cachebuster and repeat the hostile-root and quoted-path live scenarios.
- [ ] Review the complete diff, commit, push the branch, and update the existing Draft PR only after every Gate passes.
