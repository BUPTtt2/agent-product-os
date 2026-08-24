#!/usr/bin/env python3
"""Evaluate the bounded execution budget for one Agent Product OS turn."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


POLICY_PATH = Path(__file__).resolve().parents[1] / "assets" / "EXECUTION_BUDGET.json"


def load_policy() -> dict[str, Any]:
    return json.loads(POLICY_PATH.read_text(encoding="utf-8"))


def evaluate_budget(
    mode: str,
    *,
    elapsed_minutes: int,
    implementation_units: int,
    subagents: int,
    reviews: int,
    repair_rounds: int,
    scope_changes: int,
    next_gate: bool,
) -> dict[str, Any]:
    counters = {
        "elapsed_minutes": elapsed_minutes,
        "implementation_units": implementation_units,
        "subagents": subagents,
        "reviews": reviews,
        "repair_rounds": repair_rounds,
        "scope_changes": scope_changes,
    }
    if any(value < 0 for value in counters.values()):
        raise ValueError("budget counters must be non-negative")

    policy = load_policy()
    try:
        limits = policy["modes"][mode]
    except KeyError as error:
        raise ValueError(f"unsupported mode: {mode}") from error

    hard_reasons: list[str] = []
    stop_reasons: list[str] = []
    if limits["hardLimitMinutes"] and elapsed_minutes >= limits["hardLimitMinutes"]:
        hard_reasons.append("hard_limit")
    if limits["softLimitMinutes"] and elapsed_minutes >= limits["softLimitMinutes"]:
        stop_reasons.append("soft_limit")
    if implementation_units > limits["implementationUnits"]:
        stop_reasons.append("implementation_unit_budget")
    if subagents > limits["subagents"]:
        stop_reasons.append("subagent_budget")
    if reviews > limits["reviews"]:
        stop_reasons.append("review_budget")
    if repair_rounds > limits["repairRounds"]:
        stop_reasons.append("repair_budget")
    if scope_changes > limits["scopeChanges"]:
        stop_reasons.append("scope_change")
    if next_gate:
        stop_reasons.append("next_gate")

    if hard_reasons:
        decision = "STOP_NOW"
        reasons = hard_reasons + stop_reasons
    elif stop_reasons:
        decision = "STOP_AFTER_ATOMIC_ACTION"
        reasons = stop_reasons
    else:
        decision = "CONTINUE"
        reasons = []

    return {
        "schemaVersion": policy["schemaVersion"],
        "mode": mode,
        "decision": decision,
        "reasons": reasons,
        "limits": limits,
        "counters": counters,
        "next_gate": next_gate,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Check one Agent Product OS execution budget.")
    parser.add_argument("--mode", choices=("QUICK", "SLICE", "AUDIT"), required=True)
    parser.add_argument("--elapsed-minutes", type=int, default=0)
    parser.add_argument("--implementation-units", type=int, default=0)
    parser.add_argument("--subagents", type=int, default=0)
    parser.add_argument("--reviews", type=int, default=0)
    parser.add_argument("--repair-rounds", type=int, default=0)
    parser.add_argument("--scope-changes", type=int, default=0)
    parser.add_argument("--next-gate", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    result = evaluate_budget(
        args.mode,
        elapsed_minutes=args.elapsed_minutes,
        implementation_units=args.implementation_units,
        subagents=args.subagents,
        reviews=args.reviews,
        repair_rounds=args.repair_rounds,
        scope_changes=args.scope_changes,
        next_gate=args.next_gate,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
