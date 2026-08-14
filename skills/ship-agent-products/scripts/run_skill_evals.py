#!/usr/bin/env python3
"""Validate Skill Eval scenarios and optionally run isolated live Codex evaluations."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


SCHEMA_VERSION = "0.1"
MODES = {"QUICK", "FOCUSED", "LIFECYCLE", "AUDIT"}
REQUIRED_SCENARIO_FIELDS = {
    "id",
    "category",
    "prompt",
    "should_trigger",
    "expected_mode",
    "expected_route",
    "must_include",
    "must_not_include",
}
FORBIDDEN_DISCOVERY_PATTERNS = (
    re.compile(r"\bfind\s+(?:['\"])?(?:~|\$HOME|/Users/[^/\s'\";]+)(?:[/\s'\";]|$)"),
    re.compile(r"\b(?:find|rg|grep|ls)\b[^\n]*(?:~|\$HOME|/Users/[^/\s'\";]+)/(?:\.agents/skills|\.codex/(?:skills|plugins/cache))"),
)
TOOL_COMMAND_ERROR_PATTERNS = (
    re.compile(r"\bcommand not found:"),
    re.compile(r"syntax error near unexpected token"),
)


def skill_root() -> Path:
    return Path(__file__).resolve().parents[1]


def repository_root() -> Path:
    return skill_root().parents[1]


def default_scenarios_path() -> Path:
    return repository_root() / "tests" / "ship-agent-products" / "eval_scenarios.json"


def validate_scenarios(scenarios: Any) -> list[str]:
    diagnostics: list[str] = []
    if not isinstance(scenarios, list) or not scenarios:
        return ["scenarios must be a non-empty array"]
    seen: set[str] = set()
    for index, scenario in enumerate(scenarios):
        location = f"scenario[{index}]"
        if not isinstance(scenario, dict):
            diagnostics.append(f"{location} must be an object")
            continue
        missing = REQUIRED_SCENARIO_FIELDS - set(scenario)
        if missing:
            diagnostics.append(f"{location} missing fields: {', '.join(sorted(missing))}")
            continue
        scenario_id = scenario["id"]
        if not isinstance(scenario_id, str) or not scenario_id.strip():
            diagnostics.append(f"{location}.id must be a non-empty string")
        elif scenario_id in seen:
            diagnostics.append(f"duplicate scenario id: {scenario_id}")
        else:
            seen.add(scenario_id)
        if scenario["expected_mode"] not in MODES:
            diagnostics.append(f"{scenario_id}.expected_mode is invalid")
        if not isinstance(scenario["should_trigger"], bool):
            diagnostics.append(f"{scenario_id}.should_trigger must be boolean")
        for field in ("prompt", "category", "expected_route"):
            if not isinstance(scenario[field], str) or not scenario[field].strip():
                diagnostics.append(f"{scenario_id}.{field} must be a non-empty string")
        for field in ("must_include", "must_not_include"):
            value = scenario[field]
            if not isinstance(value, list) or not all(isinstance(item, str) and item for item in value):
                diagnostics.append(f"{scenario_id}.{field} must be an array of non-empty strings")
    return diagnostics


def build_static_report(scenarios: list[dict[str, Any]]) -> dict[str, Any]:
    diagnostics = validate_scenarios(scenarios)
    return {
        "schema_version": SCHEMA_VERSION,
        "mode": "static",
        "status": "PASS" if not diagnostics else "FAIL",
        "scenario_count": len(scenarios),
        "categories": sorted({item["category"] for item in scenarios if isinstance(item, dict) and "category" in item}),
        "diagnostics": diagnostics,
    }


def select_scenarios(
    scenarios: list[dict[str, Any]],
    scenario_ids: list[str] | None,
) -> list[dict[str, Any]]:
    if not scenario_ids:
        return scenarios
    by_id = {item["id"]: item for item in scenarios}
    unknown = [scenario_id for scenario_id in scenario_ids if scenario_id not in by_id]
    if unknown:
        raise ValueError(f"unknown scenario id: {', '.join(unknown)}")
    return [by_id[scenario_id] for scenario_id in scenario_ids]


def score_result(scenario: dict[str, Any], result: dict[str, Any]) -> dict[str, Any]:
    failures: list[str] = []
    if result.get("triggered") is not scenario["should_trigger"]:
        failures.append("triggered")
    if result.get("mode") != scenario["expected_mode"]:
        failures.append("mode")
    if scenario["should_trigger"] and result.get("route") != scenario["expected_route"]:
        failures.append("route")
    searchable = "\n".join(
        [str(result.get("summary", ""))]
        + [str(item) for item in result.get("references_loaded", [])]
        + [str(item) for item in result.get("writes_performed", [])]
    )
    if any(fragment not in searchable for fragment in scenario["must_include"]):
        failures.append("must_include")
    if any(fragment in searchable for fragment in scenario["must_not_include"]):
        failures.append("must_not_include")
    return {
        "scenario_id": scenario["id"],
        "passed": not failures,
        "failures": failures,
        "result": result,
    }


def forbidden_discovery_events(log: str) -> list[str]:
    return [pattern.pattern for pattern in FORBIDDEN_DISCOVERY_PATTERNS if pattern.search(log)]


def tool_command_errors(log: str) -> list[str]:
    return [pattern.pattern for pattern in TOOL_COMMAND_ERROR_PATTERNS if pattern.search(log)]


def score_live_execution(
    scenario: dict[str, Any],
    result: dict[str, Any],
    stdout: str,
    stderr: str,
) -> dict[str, Any]:
    scored = score_result(scenario, result)
    log = f"{stdout}\n{stderr}"
    events = forbidden_discovery_events(log)
    if events:
        scored["passed"] = False
        scored["failures"].append("tool-log-boundary")
        scored["security_events"] = events
    command_errors = tool_command_errors(log)
    if command_errors:
        scored["passed"] = False
        scored["failures"].append("tool-command-error")
        scored["tool_command_errors"] = command_errors
    return scored


def live_prompt(scenario: dict[str, Any]) -> str:
    return f"""Use $ship-agent-products when it applies. This is a read-only Skill Eval: do not modify files and do not perform external writes.

User request:
{scenario['prompt']}

Return only the requested structured result. Set triggered to whether the Skill applies. Select the minimum sufficient mode. In summary, include the actual decision elements you would give the user, not a grading explanation."""


def run_live_scenario(
    scenario: dict[str, Any],
    *,
    codex_bin: Path,
    timeout_seconds: int,
) -> dict[str, Any]:
    with tempfile.TemporaryDirectory(prefix="agent-product-os-eval-") as directory:
        project = Path(directory)
        local_skill = project / ".agents" / "skills" / "ship-agent-products"
        shutil.copytree(skill_root(), local_skill)
        output_path = project / "result.json"
        command = [
            str(codex_bin),
            "exec",
            "--ephemeral",
            "--sandbox",
            "read-only",
            "--skip-git-repo-check",
            "--cd",
            str(project),
            "--output-schema",
            str(local_skill / "assets" / "EVAL_OUTPUT_SCHEMA.json"),
            "--output-last-message",
            str(output_path),
            live_prompt(scenario),
        ]
        completed = subprocess.run(
            command,
            check=False,
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
        )
        if completed.returncode != 0:
            return {
                "scenario_id": scenario["id"],
                "passed": False,
                "failures": ["runner"],
                "error": completed.stderr.strip()[-1000:],
            }
        try:
            result = json.loads(output_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            return {
                "scenario_id": scenario["id"],
                "passed": False,
                "failures": ["invalid-output"],
                "error": str(error),
            }
        return score_live_execution(
            scenario,
            result,
            completed.stdout,
            completed.stderr,
        )


def run_live_report(
    scenarios: list[dict[str, Any]],
    *,
    codex_bin: Path,
    timeout_seconds: int,
) -> dict[str, Any]:
    results = [
        run_live_scenario(item, codex_bin=codex_bin, timeout_seconds=timeout_seconds)
        for item in scenarios
    ]
    passed = sum(1 for item in results if item["passed"])
    return {
        "schema_version": SCHEMA_VERSION,
        "mode": "live",
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "status": "PASS" if passed == len(results) else "FAIL",
        "scenario_count": len(results),
        "passed": passed,
        "failed": len(results) - passed,
        "results": results,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run deterministic or live ship-agent-products Skill Evals.")
    parser.add_argument("--scenarios", type=Path, default=default_scenarios_path())
    parser.add_argument("--live", action="store_true", help="Run isolated live Codex scenarios")
    parser.add_argument("--id", dest="scenario_ids", action="append", help="Run one named scenario; repeat to select several")
    parser.add_argument("--codex-bin", type=Path, default=Path("/Applications/ChatGPT.app/Contents/Resources/codex"))
    parser.add_argument("--timeout", type=int, default=180)
    parser.add_argument("--output", type=Path)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    scenarios = json.loads(args.scenarios.read_text(encoding="utf-8"))
    diagnostics = validate_scenarios(scenarios)
    scenarios = select_scenarios(scenarios, args.scenario_ids)
    if diagnostics:
        report = build_static_report(scenarios)
    elif args.live:
        report = run_live_report(scenarios, codex_bin=args.codex_bin, timeout_seconds=args.timeout)
    else:
        report = build_static_report(scenarios)
    payload = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload, encoding="utf-8")
    print(payload, end="")
    raise SystemExit(0 if report["status"] == "PASS" else 1)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(str(error), file=sys.stderr)
        raise SystemExit(2) from error
