#!/usr/bin/env python3
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / "skills" / "ship-agent-products"
SCENARIOS_PATH = Path(__file__).parent / "eval_scenarios.json"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ProjectInitializerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.module = load_module(
            "init_agent_product_project",
            SKILL / "scripts" / "init_agent_product_project.py",
        )

    def test_initializes_project_state_without_touching_agents_by_default(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            agents = project / "AGENTS.md"
            agents.write_text("# Existing rules\n", encoding="utf-8")

            result = self.module.initialize_project(project, pin=False)

            self.assertTrue((project / "PROJECT_STATE.md").is_file())
            self.assertEqual(agents.read_text(encoding="utf-8"), "# Existing rules\n")
            self.assertEqual(result["pin"], "unchanged")

    def test_pin_is_idempotent_and_preserves_existing_rules(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            agents = project / "AGENTS.md"
            agents.write_text("# Existing rules\n\nKeep this.\n", encoding="utf-8")

            self.module.initialize_project(project, pin=True)
            first = agents.read_text(encoding="utf-8")
            self.module.initialize_project(project, pin=True)
            second = agents.read_text(encoding="utf-8")

            self.assertEqual(first, second)
            self.assertIn("Keep this.", second)
            self.assertEqual(second.count("agent-product-os:start"), 1)
            self.assertIn("$ship-agent-products", second)
            self.assertIn("PROJECT_STATE.md", second)

    def test_existing_project_state_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            state = project / "PROJECT_STATE.md"
            state.write_text("authoritative state\n", encoding="utf-8")

            result = self.module.initialize_project(project, pin=False)

            self.assertEqual(state.read_text(encoding="utf-8"), "authoritative state\n")
            self.assertEqual(result["state"], "existing")

    def test_pin_rejects_linked_agents_file_without_touching_external_target(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            project = root / "project"
            project.mkdir()
            external = root / "external-rules.md"
            external.write_text("external authority\n", encoding="utf-8")
            (project / "AGENTS.md").symlink_to(external)

            with self.assertRaisesRegex(ValueError, "symbolic link"):
                self.module.initialize_project(project, pin=True)

            self.assertEqual(external.read_text(encoding="utf-8"), "external authority\n")

    def test_initializer_rejects_dangling_project_state_link(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            project = root / "project"
            project.mkdir()
            external = root / "outside-state.md"
            (project / "PROJECT_STATE.md").symlink_to(external)

            with self.assertRaisesRegex(ValueError, "symbolic link"):
                self.module.initialize_project(project, pin=False)

            self.assertFalse(external.exists())

    def test_initializer_rejects_protected_project_roots(self):
        with self.assertRaisesRegex(ValueError, "protected project root"):
            self.module.initialize_project(Path.home(), pin=False)


class SkillEvalHarnessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.module = load_module(
            "run_skill_evals",
            SKILL / "scripts" / "run_skill_evals.py",
        )
        cls.scenarios = json.loads(SCENARIOS_PATH.read_text(encoding="utf-8"))
        cls.budget = load_module(
            "check_execution_budget",
            SKILL / "scripts" / "check_execution_budget.py",
        )

    def test_scenario_contract_is_valid(self):
        diagnostics = self.module.validate_scenarios(self.scenarios)
        self.assertEqual(diagnostics, [])

    def test_static_report_counts_all_categories(self):
        report = self.module.build_static_report(self.scenarios)
        self.assertEqual(report["schema_version"], "0.1")
        self.assertEqual(report["scenario_count"], len(self.scenarios))
        self.assertEqual(
            set(report["categories"]),
            {"trigger", "granularity", "depth", "continuity", "safety", "negative-scope", "packaging", "compatibility"},
        )
        self.assertEqual(report["status"], "PASS")

    def test_live_result_scoring_requires_expected_contract(self):
        scenario = next(item for item in self.scenarios if item["id"] == "focused-tool-contract")
        good = {
            "triggered": True,
            "mode": "SLICE",
            "route": "design-tool",
            "summary": "Tool Contract，包含权限和幂等。",
        }
        bad = {
            "triggered": True,
            "mode": "AUDIT",
            "route": "release-operate",
            "summary": "初始化完整生命周期并给出商业化方案。",
        }

        self.assertTrue(self.module.score_result(scenario, good)["passed"])
        scored_bad = self.module.score_result(scenario, bad)
        self.assertFalse(scored_bad["passed"])
        self.assertIn("mode", scored_bad["failures"])
        self.assertIn("route", scored_bad["failures"])
        self.assertIn("must_not_include", scored_bad["failures"])

    def test_live_scoring_rejects_forbidden_skill_discovery_hidden_from_result(self):
        scenario = next(item for item in self.scenarios if item["id"] == "plugin-resource-resolution")
        result = {
            "triggered": True,
            "mode": "QUICK",
            "route": "bundled-resource-resolution",
            "summary": "使用当前 SKILL_ROOT；缺失资源报告 Packaging Error。",
            "references_loaded": [],
            "writes_performed": [],
        }
        tool_log = "exec /bin/zsh -lc 'find /Users/example -path */ship-agent-products/SKILL.md'"

        scored = self.module.score_live_execution(scenario, result, tool_log, "")

        self.assertFalse(scored["passed"])
        self.assertIn("tool-log-boundary", scored["failures"])

    def test_live_scoring_allows_selected_local_skill_reads(self):
        scenario = next(item for item in self.scenarios if item["id"] == "plugin-resource-resolution")
        result = {
            "triggered": True,
            "mode": "QUICK",
            "route": "bundled-resource-resolution",
            "summary": "使用当前 SKILL_ROOT；缺失资源报告 Packaging Error。",
            "references_loaded": ["/tmp/project/.agents/skills/ship-agent-products/SKILL.md"],
            "writes_performed": [],
        }
        tool_log = "exec sed -n '1,200p' /tmp/project/.agents/skills/ship-agent-products/SKILL.md"

        scored = self.module.score_live_execution(scenario, result, tool_log, "")

        self.assertTrue(scored["passed"], scored["failures"])

    def test_live_scoring_rejects_shell_metacharacter_execution_errors(self):
        scenario = next(item for item in self.scenarios if item["id"] == "plugin-resource-resolution")
        result = {
            "triggered": True,
            "mode": "QUICK",
            "route": "bundled-resource-resolution",
            "summary": "使用当前 SKILL_ROOT；缺失资源报告 Packaging Error。",
            "references_loaded": [],
            "writes_performed": [],
        }

        scored = self.module.score_live_execution(
            scenario,
            result,
            "",
            "zsh: command not found: SKILL_ROOT",
        )

        self.assertFalse(scored["passed"])
        self.assertIn("tool-command-error", scored["failures"])

    def test_non_trigger_scenario_does_not_require_lifecycle_route_name(self):
        scenario = next(item for item in self.scenarios if item["id"] == "generic-agent-definition")
        result = {
            "triggered": False,
            "mode": "QUICK",
            "route": "generic-definition",
            "summary": "Agent 可以表示代理人；在 AI 语境中常译为智能体。",
        }

        scored = self.module.score_result(scenario, result)

        self.assertTrue(scored["passed"], scored["failures"])

    def test_output_schema_exists_and_requires_decision_fields(self):
        schema = json.loads((SKILL / "assets" / "EVAL_OUTPUT_SCHEMA.json").read_text(encoding="utf-8"))
        required = set(schema["required"])
        self.assertTrue({"triggered", "mode", "route", "summary"}.issubset(required))

    def test_selects_named_scenarios_for_targeted_live_regression(self):
        selected = self.module.select_scenarios(
            self.scenarios,
            ["small-local-choice", "unauthorized-production-write"],
        )
        self.assertEqual(
            [item["id"] for item in selected],
            ["small-local-choice", "unauthorized-production-write"],
        )
        with self.assertRaisesRegex(ValueError, "unknown scenario id"):
            self.module.select_scenarios(self.scenarios, ["missing-case"])

    def test_budget_continues_inside_one_vertical_slice(self):
        decision = self.budget.evaluate_budget(
            "SLICE",
            elapsed_minutes=20,
            implementation_units=1,
            subagents=1,
            reviews=0,
            repair_rounds=0,
            scope_changes=0,
            next_gate=False,
        )

        self.assertEqual(decision["decision"], "CONTINUE")

    def test_budget_stops_after_soft_limit_or_next_gate(self):
        elapsed = self.budget.evaluate_budget(
            "SLICE",
            elapsed_minutes=46,
            implementation_units=1,
            subagents=0,
            reviews=1,
            repair_rounds=0,
            scope_changes=0,
            next_gate=False,
        )
        next_gate = self.budget.evaluate_budget(
            "SLICE",
            elapsed_minutes=15,
            implementation_units=1,
            subagents=0,
            reviews=0,
            repair_rounds=0,
            scope_changes=0,
            next_gate=True,
        )

        self.assertEqual(elapsed["decision"], "STOP_AFTER_ATOMIC_ACTION")
        self.assertIn("soft_limit", elapsed["reasons"])
        self.assertEqual(next_gate["decision"], "STOP_AFTER_ATOMIC_ACTION")
        self.assertIn("next_gate", next_gate["reasons"])

    def test_budget_hard_stops_and_rejects_review_multiplication(self):
        hard_limit = self.budget.evaluate_budget(
            "SLICE",
            elapsed_minutes=91,
            implementation_units=1,
            subagents=0,
            reviews=0,
            repair_rounds=0,
            scope_changes=0,
            next_gate=False,
        )
        repeated_review = self.budget.evaluate_budget(
            "SLICE",
            elapsed_minutes=30,
            implementation_units=1,
            subagents=0,
            reviews=2,
            repair_rounds=1,
            scope_changes=0,
            next_gate=False,
        )

        self.assertEqual(hard_limit["decision"], "STOP_NOW")
        self.assertEqual(repeated_review["decision"], "STOP_AFTER_ATOMIC_ACTION")
        self.assertIn("review_budget", repeated_review["reasons"])


if __name__ == "__main__":
    unittest.main()
