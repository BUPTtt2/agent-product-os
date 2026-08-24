#!/usr/bin/env python3
"""Initialize durable Agent product state and optionally pin project routing."""

from __future__ import annotations

import argparse
import os
import stat
import sys
import tempfile
from pathlib import Path


PIN_START = "<!-- agent-product-os:start -->"
PIN_END = "<!-- agent-product-os:end -->"
PIN_BLOCK = f"""{PIN_START}
## Agent Product OS

For a concrete Agent product decision, bounded delivery slice, evidence Gate, resumption, or release/failure audit, use `$ship-agent-products`. Read `PROJECT_STATE.md`, select one outcome and one Route, and apply its shared execution budget. Do not invoke it for generic education, résumé or presentation writing, ordinary CRUD, isolated known bugs, or unrelated documentation. Never advance the next Gate in the same turn.
{PIN_END}
"""


def skill_root() -> Path:
    return Path(__file__).resolve().parents[1]


def state_template() -> Path:
    return skill_root() / "assets" / "PROJECT_STATE.md"


def is_within(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
    except ValueError:
        return False
    return True


def validate_project_root(project: Path) -> Path:
    root = project.expanduser().resolve()
    home = Path.home().resolve()
    protected_roots = (
        Path(root.anchor),
        home,
        home / ".codex",
        home / ".agents",
        skill_root().resolve(),
    )
    if any(root == protected or is_within(root, protected) for protected in protected_roots[2:]):
        raise ValueError(f"protected project root: {root}")
    if root in protected_roots[:2]:
        raise ValueError(f"protected project root: {root}")
    return root


def reject_unsafe_file(path: Path) -> None:
    if path.is_symlink():
        raise ValueError(f"refusing symbolic link: {path}")
    if path.exists() and not path.is_file():
        raise ValueError(f"refusing non-regular file: {path}")


def read_regular_file(path: Path) -> str:
    reject_unsafe_file(path)
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    descriptor = os.open(path, flags)
    try:
        if not stat.S_ISREG(os.fstat(descriptor).st_mode):
            raise ValueError(f"refusing non-regular file: {path}")
        with os.fdopen(descriptor, "r", encoding="utf-8") as stream:
            descriptor = -1
            return stream.read()
    finally:
        if descriptor >= 0:
            os.close(descriptor)


def atomic_write_regular_file(path: Path, content: str) -> None:
    reject_unsafe_file(path)
    descriptor, temporary_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(temporary, 0o644)
        os.replace(temporary, path)
    finally:
        if temporary.exists():
            temporary.unlink()


def upsert_pin(agents_path: Path) -> str:
    reject_unsafe_file(agents_path)
    existing = read_regular_file(agents_path) if agents_path.exists() else ""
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
    atomic_write_regular_file(agents_path, updated)
    return action


def initialize_project(project: Path, *, pin: bool) -> dict[str, str]:
    root = validate_project_root(project)
    root.mkdir(parents=True, exist_ok=True)
    state_path = root / "PROJECT_STATE.md"
    reject_unsafe_file(state_path)
    if state_path.exists():
        state_action = "existing"
    else:
        atomic_write_regular_file(state_path, state_template().read_text(encoding="utf-8"))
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
