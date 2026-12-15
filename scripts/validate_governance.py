#!/usr/bin/env python3
"""Validate global rule frontmatter/budgets, hooks.json schema, and optional symlinks."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

VALID_TRIGGERS = frozenset({"always_on", "model_decision"})
MAX_RULE_BYTES = 24576
WARN_ALWAYS_ON_BYTES = 20000
MAX_ALWAYS_ON_BYTES = 60000


def parse_frontmatter(text: str) -> dict[str, str] | None:
    """Parse simple key: value YAML frontmatter enclosed by --- markers."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None

    end_idx: int | None = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return None

    data: dict[str, str] = {}
    for raw_line in lines[1:end_idx]:
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if ":" not in line:
            return None
        key, val = line.split(":", 1)
        key = key.strip()
        val = val.strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in {"'", '"'}:
            val = val[1:-1]
        data[key] = val
    return data


def validate(repo_root: Path, check_symlinks: bool = False) -> tuple[list[str], list[str]]:
    """Validate rules, hooks.json, and optionally ~/.gemini/config symlinks.

    Returns (errors, warnings).
    """
    errors: list[str] = []
    warnings: list[str] = []

    rules_dir = repo_root / "global" / "rules"
    if not rules_dir.is_dir():
        errors.append(f"Missing rules directory: {rules_dir}")
        rule_files: list[Path] = []
    else:
        rule_files = sorted(rules_dir.glob("*.md"))
        if not rule_files:
            errors.append(f"No rule markdown files found in {rules_dir}")

    always_on_bytes = 0
    for rule_path in rule_files:
        raw_bytes = rule_path.read_bytes()
        size = len(raw_bytes)
        if size >= MAX_RULE_BYTES:
            errors.append(f"{rule_path.name}: size {size} bytes exceeds {MAX_RULE_BYTES} byte limit")

        try:
            text = raw_bytes.decode("utf-8")
        except UnicodeDecodeError as exc:
            errors.append(f"{rule_path.name}: invalid UTF-8 ({exc})")
            continue

        fm = parse_frontmatter(text)
        if fm is None:
            errors.append(f"{rule_path.name}: missing or malformed YAML frontmatter")
            continue

        trigger = fm.get("trigger", "")
        if trigger not in VALID_TRIGGERS:
            errors.append(
                f"{rule_path.name}: invalid trigger {trigger!r} (expected one of {sorted(VALID_TRIGGERS)})"
            )
        if not fm.get("description", "").strip():
            errors.append(f"{rule_path.name}: frontmatter missing non-empty description")

        if trigger == "always_on":
            always_on_bytes += size

    if always_on_bytes >= MAX_ALWAYS_ON_BYTES:
        errors.append(
            f"Aggregate always_on rule size {always_on_bytes} bytes exceeds {MAX_ALWAYS_ON_BYTES} byte ceiling"
        )
    elif always_on_bytes > WARN_ALWAYS_ON_BYTES:
        warnings.append(
            f"Aggregate always_on rule size {always_on_bytes} bytes exceeds {WARN_ALWAYS_ON_BYTES} byte soft target"
        )

    hooks_dir = repo_root / "global" / "hooks"
    hooks_json_path = hooks_dir / "hooks.json"
    if not hooks_json_path.is_file():
        errors.append(f"Missing hooks config: {hooks_json_path}")
    else:
        try:
            parsed = json.loads(hooks_json_path.read_text(encoding="utf-8"))
            if not isinstance(parsed, dict) or not parsed:
                errors.append("global/hooks/hooks.json: top-level value must be a non-empty JSON object")
            else:
                for name, cfg in parsed.items():
                    if not isinstance(cfg, dict):
                        errors.append(f"global/hooks/hooks.json: hook group {name!r} must be an object")
        except (json.JSONDecodeError, OSError) as exc:
            errors.append(f"global/hooks/hooks.json: invalid JSON ({exc})")

    if check_symlinks:
        config_dir = Path.home() / ".gemini" / "config"
        rules_dst = config_dir / "rules"
        resolved_rules_src = rules_dir.resolve()
        if not rules_dst.is_dir():
            errors.append(f"Missing symlink target directory: {rules_dst}")
        else:
            for rule_path in rule_files:
                link_path = rules_dst / rule_path.name
                if not link_path.is_symlink():
                    errors.append(f"{link_path}: expected symlink into {resolved_rules_src}")
                elif link_path.resolve() != rule_path.resolve():
                    errors.append(f"{link_path}: resolves to {link_path.resolve()}, expected {rule_path.resolve()}")

        hooks_json_dst = config_dir / "hooks.json"
        if not hooks_json_dst.is_symlink():
            errors.append(f"{hooks_json_dst}: expected symlink to {hooks_json_path.resolve()}")
        elif hooks_json_dst.resolve() != hooks_json_path.resolve():
            errors.append(
                f"{hooks_json_dst}: resolves to {hooks_json_dst.resolve()}, expected {hooks_json_path.resolve()}"
            )

        hooks_dst = config_dir / "hooks"
        if not hooks_dst.is_symlink():
            errors.append(f"{hooks_dst}: expected symlink to {hooks_dir.resolve()}")
        elif hooks_dst.resolve() != hooks_dir.resolve():
            errors.append(f"{hooks_dst}: resolves to {hooks_dst.resolve()}, expected {hooks_dir.resolve()}")

    return errors, warnings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate governance rules and hook configurations.")
    parser.add_argument(
        "--check-symlinks",
        action="store_true",
        help="Verify ~/.gemini/config symlinks resolve into this repository.",
    )
    args = parser.parse_args(argv)

    repo_root = Path(__file__).resolve().parent.parent
    errors, warnings = validate(repo_root, check_symlinks=args.check_symlinks)

    for warning in warnings:
        print(f"WARNING: {warning}", file=sys.stderr)
    for error in errors:
        print(f"ERROR: {error}", file=sys.stderr)

    if errors:
        return 1

    print("Governance validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
