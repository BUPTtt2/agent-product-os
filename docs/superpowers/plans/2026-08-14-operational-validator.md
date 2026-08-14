# Operational Validator Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a deterministic, zero-dependency validator to `ship-agent-products` that diagnoses structural and cross-contract gaps without claiming business correctness.

**Architecture:** A focused Python module parses the constrained Markdown shape used by Agent Product OS, classifies known artifacts, applies artifact-specific rule functions, and returns typed diagnostics. A thin CLI renders text or JSON and maps diagnostics to stable exit codes.

**Tech Stack:** Python 3 standard library, `unittest`, Markdown templates, GitHub Actions.

## Global Constraints

- Use no third-party runtime dependency.
- Never read external systems, credentials, or production data.
- Never modify the validated artifacts.
- Validator success must never imply Gate `PASS`.
- Keep stable diagnostic codes and JSON schema version `0.1`.

---

### Task 1: Markdown discovery and diagnostic model

**Files:**
- Create: `skills/ship-agent-products/scripts/validate_agent_product.py`
- Create: `tests/ship-agent-products/test_validator.py`

**Interfaces:**
- Produces: `Diagnostic`, `Artifact`, `discover_artifacts(path)`, `validate_path(path, strict=False)` and `main(argv=None)`.

- [ ] Write tests proving unknown Markdown is ignored, missing paths return CLI exit `2`, and JSON has `schema_version`, `summary`, and `diagnostics`.
- [ ] Run `python -m unittest tests/ship-agent-products/test_validator.py -v` and confirm failure because the module does not exist.
- [ ] Implement the immutable diagnostic shape, constrained Heading/field/table parser, filename/title classification, safe directory discovery, JSON serialization, and exit-code mapping.
- [ ] Run the focused tests and confirm they pass.

### Task 2: Project State rules

**Files:**
- Modify: `skills/ship-agent-products/scripts/validate_agent_product.py`
- Modify: `tests/ship-agent-products/test_validator.py`

**Interfaces:**
- Produces diagnostic codes `PS_REQUIRED_FIELD`, `PS_FACT_EVIDENCE`, `PS_FACT_CHECKED_AT`, `PS_RISK_INCOMPLETE`, `PS_NEXT_PATH`, `PS_PASS_HISTORICAL_ONLY`, `PS_RECHECK_PROMPT`, and `PS_UNLOCATABLE_EVIDENCE`.

- [ ] Add real temporary-file tests for a complete state, incomplete Current Fact, historical-only `PASS`, incomplete risk, missing shortest path, and unlocatable evidence.
- [ ] Run the tests and confirm failures name the missing rule behavior.
- [ ] Implement Project State rules from parsed fields and table rows without interpreting business truth.
- [ ] Run the focused tests and confirm they pass.

### Task 3: Contract structure and consistency

**Files:**
- Modify: `skills/ship-agent-products/scripts/validate_agent_product.py`
- Modify: `tests/ship-agent-products/test_validator.py`

**Interfaces:**
- Produces common codes `DOC_REQUIRED_HEADING`, `DOC_REQUIRED_FIELD`, `DOC_EMPTY_TABLE`, plus `AGENT_TOOL_UNRESOLVED`, `AGENT_HANDOFF_MISSING`, `MULTI_AGENT_CATALOG_EMPTY`, and `MULTI_AGENT_HANDOFF_MISSING`.

- [ ] Add tests for Agent, Tool, Multi-Agent, Handoff, Eval, and Release required structure using files in temporary directories.
- [ ] Add tests showing Multi-Agent requires a non-empty Agent Catalog and Handoff, Single Agent does not, and an unresolved external Tool is a Warning.
- [ ] Run the tests and confirm failures come from missing structure and cross-file rules.
- [ ] Implement data-driven artifact specifications and cross-contract checks.
- [ ] Run all Validator tests and confirm they pass.

### Task 4: Skill integration, CI, installation, and publication

**Files:**
- Modify: `skills/ship-agent-products/SKILL.md`
- Modify: `tests/ship-agent-products/test_contract.py`
- Modify: `.github/workflows/validate-skill.yml`
- Modify: `README.md`

**Interfaces:**
- `SKILL.md` instructs Codex to run `scripts/validate_agent_product.py` after producing or updating an artifact and explicitly separates structural validity from Gate evidence.

- [ ] Extend the Skill contract test to require the script link and structural-validity warning.
- [ ] Run the contract test and confirm it fails before the Skill text changes.
- [ ] Update Skill instructions, CI, and user-facing commands.
- [ ] Run unit tests, contract tests, Skill validation, JSON validation, Markdown link validation, and `git diff --check`.
- [ ] Install the branch Skill as a copied global Codex Skill and validate installation parity.
- [ ] Commit, push, and open a Draft PR based on `agent/ship-agent-products-v0-1`; do not merge.
