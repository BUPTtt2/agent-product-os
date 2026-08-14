#!/usr/bin/env python3
"""Initialize durable Agent product state and optionally pin project routing."""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path


PIN_START = "<!-- agent-product-os:start -->"
PIN_END = "<!-- agent-product-os:end -->"
PIN_BLOCK = f"""{PIN_START}
## Agent Product OS

For Agent product discovery, design, implementation, evaluation, release, operations, or recovery tasks, use `$ship-agent-products`. Read `PROJECT_STATE.md` first, recheck volatile evidence, and continue from the earliest unresolved Capability maturity gap. Use ordinary project workflows for unrelated questions, CRUD, and isolated bug fixes.
{PIN_END}
"""


def skill_root() -> Path:
    return Path(__file__).resolve().parents[1]


def state_template() -> Path:
    return skill_root() / "assets" / "PROJECT_STATE.md"


def upsert_pin(agents_path: Path) -> str:
    existing = agents_path.read_text(encoding="utf-8") if agents_path.exists() else ""
    if PIN_START in existing or PIN_END in existing:
        if existing.count(PIN_START) != 1 or existing.count(PIN_END) != 1:
            raise ValueError(f"managed block markers are inconsistent in {agents_path}")
        start = existing.index(PIN_START)
        end = existing.index(PIN_END, start) + len(PIN_END)
        updated = existing[:start] + PIN_BLOCK.rstrip() + existing[end:]
        action = "updated" if updated != existing else "existing"
    else:
        separator = "" if not existing else ("\n" if existing.endswith("\n") else "\n\n")
        updated = f"{existing}{separator}{PIN_BLOCK}"
        action = "created"
    agents_path.write_text(updated, encoding="utf-8")
    return action


def initialize_project(project: Path, *, pin: bool) -> dict[str, str]:
    root = project.expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    state_path = root / "PROJECT_STATE.md"
    if state_path.exists():
        state_action = "existing"
    else:
        shutil.copyfile(state_template(), state_path)
        state_action = "created"

    pin_action = upsert_pin(root / "AGENTS.md") if pin else "unchanged"
    return {
        "project": str(root),
        "state": state_action,
        "state_path": str(state_path),
        "pin": pin_action,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Initialize PROJECT_STATE.md and optionally pin ship-agent-products in AGENTS.md."
    )
    parser.add_argument("project", help="Project root")
    parser.add_argument(
        "--pin",
        action="store_true",
        help="Add or update the managed Agent Product OS block in AGENTS.md",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    result = initialize_project(Path(args.project), pin=args.pin)
    for key in ("state", "state_path", "pin"):
        print(f"{key}: {result[key]}")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(str(error), file=sys.stderr)
        raise SystemExit(1) from error
