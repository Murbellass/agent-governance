#!/usr/bin/env python3
"""PreToolUse hook guard enforcing secret access, main-branch edit, and git mutation gates."""

from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

ENV_ALLOWED_NAMES = frozenset({".env.example", ".env.sample", ".env.template"})
EXACT_SECRET_NAMES = frozenset({".nexus_api_key", "rclone.conf"})
SECRET_SUFFIXES = (".key", ".pem")
BUILD_ROLE_KEYWORDS = ("builder", "executor", "implement", "coder", "refactor", "fixer", "engineer", "developer")
READONLY_ROLE_KEYWORDS = (
    "scout",
    "review",
    "audit",
    "research",
    "document",
    "monitor",
    "explorer",
    "analyst",
    "planner",
    "verifier",
    "tester",
    "qa",
    "architect",
)
SPEC_PATH_RE = re.compile(r"(?:file://)?(?:[^\s\"'`()<>[\]]*[\\/])?spec\.md", re.IGNORECASE)

GIT_GLOBAL_OPTS_WITH_ARG = frozenset(
    {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--super-prefix", "--config-env"}
)
COMMAND_WRAPPERS = frozenset({"env", "sudo", "command", "nohup", "time"})
SHELL_WRAPPERS = frozenset({"sh", "bash", "zsh", "dash"})
FILE_READ_OR_INLINE_CMDS = frozenset(
    {
        "awk",
        "base64",
        "bash",
        "bat",
        "cat",
        "cp",
        "curl",
        "dash",
        "dd",
        "grep",
        "head",
        "hexdump",
        "less",
        "more",
        "mv",
        "nl",
        "node",
        "od",
        "perl",
        "python",
        "python3",
        "rg",
        "ruby",
        "scp",
        "sed",
        "sh",
        "strings",
        "tail",
        "view",
        "xxd",
        "zsh",
    }
)
INLINE_SECRET_RE = re.compile(
    r"(?<![\w.-])"
    r"(\.env(?:\.[\w.-]+)?|\.nexus_api_key|rclone\.conf|[\w.-]+\.(?:key|pem))"
    r"(?![\w.-])",
    re.IGNORECASE,
)


def _allow() -> dict[str, str]:
    return {"decision": "allow"}


def _deny(reason: str) -> dict[str, str]:
    return {"decision": "deny", "reason": reason}


def _force_ask(reason: str) -> dict[str, str]:
    return {"decision": "force_ask", "reason": reason}


def _is_secret_path(candidate: str) -> bool:
    """Return True if candidate path or filename points to a protected secret file."""
    cleaned = candidate.strip().strip("\"'`()[]{}").rstrip("/")
    if not cleaned or cleaned.startswith(("http://", "https://")):
        return False
    name = os.path.basename(cleaned).lower()
    if not name:
        return False
    if name in ENV_ALLOWED_NAMES:
        return False
    if name == ".env" or name.startswith(".env."):
        return True
    if name in EXACT_SECRET_NAMES:
        return True
    return len(name) > 4 and name.endswith(SECRET_SUFFIXES)


def _resolve_target_path(raw_path: str, cwd: str | None = None) -> Path:
    """Resolve user path against cwd (when relative) and expand ~."""
    expanded = os.path.expanduser(raw_path)
    p = Path(expanded)
    if not p.is_absolute() and cwd:
        p = Path(os.path.expanduser(cwd)) / p
    return Path(os.path.abspath(str(p)))


def _is_secret_target(raw_path: str, cwd: str | None = None) -> tuple[bool, str]:
    """Check both literal path and resolved symlink target against secret rules."""
    if not raw_path:
        return False, ""
    if _is_secret_path(raw_path):
        return True, os.path.basename(raw_path.rstrip("/"))
    target = _resolve_target_path(raw_path, cwd=cwd)
    if _is_secret_path(str(target)):
        return True, target.name
    try:
        resolved = target.resolve()
    except OSError:
        return False, ""
    if _is_secret_path(str(resolved)):
        return True, resolved.name
    return False, ""


def _split_shell_segments(command_line: str) -> list[list[str]]:
    """Split a shell command line into simple command token lists across separators."""
    try:
        lexer = shlex.shlex(command_line, posix=True, punctuation_chars=";&|\n")
        lexer.whitespace = " \t\r"
        lexer.whitespace_split = True
        raw_tokens = list(lexer)
    except ValueError:
        raw_tokens = command_line.split()

    segments: list[list[str]] = []
    current: list[str] = []
    separators = {";", "&&", "||", "|", "&", "\n"}
    for tok in raw_tokens:
        if tok in separators:
            if current:
                segments.append(current)
                current = []
        else:
            current.append(tok)
    if current:
        segments.append(current)
    return segments


def _command_name(segment: list[str]) -> tuple[str, list[str]]:
    """Return (executable_basename, remaining_args) skipping leading env assignments and wrappers."""
    idx = 0
    while idx < len(segment):
        tok = segment[idx]
        if "=" in tok and not tok.startswith("-") and tok.split("=", 1)[0].isidentifier():
            idx += 1
            continue
        base = os.path.basename(tok)
        if base in COMMAND_WRAPPERS:
            idx += 1
            while idx < len(segment) and segment[idx].startswith("-"):
                idx += 1
            continue
        return base, segment[idx + 1 :]
    return "", []


def _extract_shell_c_inner(args: list[str]) -> str | None:
    """Return inner command string if shell args use -c (e.g., -c, -lc, -ec)."""
    idx = 0
    while idx < len(args):
        arg = args[idx]
        if arg == "--":
            break
        if arg.startswith("-") and not arg.startswith("--") and "c" in arg[1:]:
            if idx + 1 < len(args):
                return args[idx + 1]
            return None
        if not arg.startswith("-"):
            break
        idx += 1
    return None


def _expand_segments(command_line: str, depth: int = 0) -> list[list[str]]:
    """Split command line and recursively unwrap sh/bash/zsh/dash -c wrappers up to depth 2."""
    expanded: list[list[str]] = []
    for segment in _split_shell_segments(command_line):
        cmd_base, args = _command_name(segment)
        if cmd_base in SHELL_WRAPPERS and depth < 2:
            inner = _extract_shell_c_inner(args)
            if inner is not None:
                expanded.extend(_expand_segments(inner, depth + 1))
                continue
        expanded.append(segment)
    return expanded


def _parse_git_subcommand(args: list[str]) -> tuple[str, list[str]]:
    """Return (git_subcommand, remaining_args) skipping global git flags."""
    idx = 0
    while idx < len(args):
        arg = args[idx]
        if arg in GIT_GLOBAL_OPTS_WITH_ARG:
            idx += 2
            continue
        if any(arg.startswith(opt + "=") for opt in GIT_GLOBAL_OPTS_WITH_ARG):
            idx += 1
            continue
        if arg.startswith("-"):
            idx += 1
            continue
        return arg, args[idx + 1 :]
    return "", []


def _skip_allowed_secret_flag_indices(cmd_base: str, args: list[str]) -> set[int]:
    """Return indices in `args` that are explicitly allowed non-reading config/env-file references."""
    skip: set[int] = set()
    flag_name: str | None = None
    if cmd_base == "rclone":
        flag_name = "--config"
    elif cmd_base in {"docker", "docker-compose", "podman"}:
        flag_name = "--env-file"

    if flag_name is None:
        return skip

    for idx, arg in enumerate(args):
        if arg == flag_name:
            skip.add(idx)
            if idx + 1 < len(args):
                skip.add(idx + 1)
        elif arg.startswith(flag_name + "="):
            skip.add(idx)
    return skip


def _check_command_secrets(command_line: str) -> dict[str, str] | None:
    """Rule A check for run_command: deny direct secret path tokens or secret refs in file-reading commands."""
    for segment in _expand_segments(command_line):
        cmd_base, args = _command_name(segment)
        if cmd_base in {"test", "["}:
            continue
        if cmd_base == "git":
            subcmd, _ = _parse_git_subcommand(args)
            if subcmd == "check-ignore":
                continue

        is_reader_cmd = cmd_base in FILE_READ_OR_INLINE_CMDS or any(
            "<" in tok for tok in segment
        )
        prefix_len = len(segment) - len(args)
        allowed_arg_indices = _skip_allowed_secret_flag_indices(cmd_base, args)

        for idx, tok in enumerate(segment):
            if idx >= prefix_len and (idx - prefix_len) in allowed_arg_indices:
                continue

            candidates = [tok]
            if "=" in tok:
                candidates.append(tok.split("=", 1)[1])
            for sub in re.split(r"[<>]+", tok):
                if sub:
                    candidates.append(sub)

            for cand in candidates:
                if _is_secret_path(cand):
                    return _deny(
                        f"Access to secret file '{os.path.basename(cand)}' is blocked per filesystem-and-security.md."
                    )

            if is_reader_cmd:
                for match in INLINE_SECRET_RE.finditer(tok):
                    matched = match.group(1)
                    if _is_secret_path(matched):
                        return _deny(
                            f"Access to secret file '{matched}' is blocked per filesystem-and-security.md."
                        )
    return None


def _check_git_mutations(command_line: str) -> dict[str, str] | None:
    """Rule C check for run_command: block bare git push --force and gate human-owned git mutations."""
    pending_force_ask: dict[str, str] | None = None

    for segment in _expand_segments(command_line):
        cmd_base, args = _command_name(segment)
        if cmd_base != "git":
            continue

        subcommand, rest = _parse_git_subcommand(args)
        if subcommand == "push":
            has_force_with_lease = any(
                a == "--force-with-lease" or a.startswith("--force-with-lease=") for a in rest
            )
            has_bare_force = any(
                a == "--force" or (a.startswith("-") and not a.startswith("--") and "f" in a[1:])
                for a in rest
            )
            if has_bare_force and not has_force_with_lease:
                return _deny(
                    "Bare git push --force is blocked; use --force-with-lease on personal feature branches only."
                )
            pending_force_ask = _force_ask(
                "Git state mutation requires explicit per-action approval per git-workflow.md."
            )
        elif subcommand in {"commit", "merge"}:
            pending_force_ask = _force_ask(
                "Git state mutation requires explicit per-action approval per git-workflow.md."
            )
        elif subcommand == "reset" and "--hard" in rest:
            pending_force_ask = _force_ask(
                "Git state mutation requires explicit per-action approval per git-workflow.md."
            )

    return pending_force_ask


def _skip_paths() -> tuple[Path, ...]:
    """Return resolved path prefixes exempt from the main-branch edit guard."""
    return ((Path.home() / ".gemini").resolve(), Path("/tmp").resolve())


def _check_main_branch_edit(raw_path: str, cwd: str | None = None) -> dict[str, str] | None:
    """Rule B check for write_file/edit_file: gate direct edits on main/master."""
    if not raw_path:
        return None

    target = _resolve_target_path(raw_path, cwd=cwd)
    resolved = target.resolve()

    if any(resolved.is_relative_to(prefix) for prefix in _skip_paths()):
        return None

    probe_dir = resolved.parent
    while not probe_dir.exists():
        if probe_dir.parent == probe_dir:
            return None
        probe_dir = probe_dir.parent

    try:
        proc = subprocess.run(
            ["git", "-C", str(probe_dir), "rev-parse", "--abbrev-ref", "HEAD"],
            capture_output=True,
            text=True,
            timeout=2,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None

    if proc.returncode != 0:
        return None

    branch = proc.stdout.strip()
    if branch in {"main", "master"}:
        return _force_ask(
            f"Editing {target.name} directly on {branch}; approve for quick doc/backlog tweaks "
            "or branch first per git-workflow.md."
        )
    return None


def _is_real_spec_file(candidate: Path) -> bool:
    """Return True if candidate is an existing SPEC.md file outside templates/."""
    return candidate.name.lower() == "spec.md" and candidate.parent.name.lower() != "templates" and candidate.is_file()


def _spec_exists(prompt: str, cwd: str | None = None) -> bool:
    """Return True if a SPEC.md referenced in prompt or present in cwd/git-root exists."""
    for match in SPEC_PATH_RE.findall(prompt):
        cleaned = match.strip(".,:;[]\"'`()<>")
        if cleaned.lower().startswith("file://"):
            cleaned = cleaned[7:]
        resolved = _resolve_target_path(cleaned, cwd=cwd)
        if _is_real_spec_file(resolved):
            return True

    if cwd:
        cwd_path = Path(os.path.expanduser(cwd))
        if _is_real_spec_file(cwd_path / "SPEC.md"):
            return True
        try:
            proc = subprocess.run(
                ["git", "-C", str(cwd_path), "rev-parse", "--show-toplevel"],
                capture_output=True,
                text=True,
                timeout=2,
                check=False,
            )
            top = proc.stdout.strip()
            if proc.returncode == 0 and top:
                if _is_real_spec_file(Path(top) / "SPEC.md"):
                    return True
        except (OSError, subprocess.SubprocessError):
            pass

    return False


def _check_builder_spec(args: dict, cwd: str | None = None) -> dict[str, str] | None:
    """Rule D check for invoke_subagent: require an existing SPEC.md for Builder dispatches."""
    type_name = str(args.get("TypeName") or args.get("typeName") or "").strip().lower()
    if type_name in {"research", "image-generator"}:
        return None

    role = str(args.get("Role") or args.get("role") or "").strip().lower()
    has_readonly = any(k in role for k in READONLY_ROLE_KEYWORDS)
    if has_readonly and "builder" not in role and "executor" not in role:
        return None
    has_build = any(k in role for k in BUILD_ROLE_KEYWORDS)
    if not has_build:
        return None

    prompt = str(args.get("Prompt") or args.get("prompt") or "")
    if "spec.md" not in prompt.lower():
        return _deny(
            "Builder invoke_subagent requires a SPEC.md (create from agent-governance/templates/SPEC.md "
            "and reference SPEC.md in Prompt) per multi-agent-policy.md."
        )

    if not _spec_exists(prompt, cwd=cwd):
        return _deny(
            "SPEC.md was referenced in Prompt but no SPEC.md file exists in cwd, git root, or the given path; "
            "create SPEC.md first."
        )

    return None


def evaluate(payload: dict) -> dict[str, str]:
    """Evaluate a PreToolUse payload and return the hook decision dictionary."""
    tool_call = payload.get("toolCall")
    if not isinstance(tool_call, dict):
        return _allow()

    name = str(tool_call.get("name") or "")
    args = tool_call.get("args")
    if not isinstance(args, dict):
        args = {}
    cwd_raw = payload.get("cwd")
    cwd = str(cwd_raw) if isinstance(cwd_raw, str) and cwd_raw else None

    if name == "read_file":
        raw_path = str(args.get("Path") or args.get("path") or "")
        is_secret, secret_name = _is_secret_target(raw_path, cwd=cwd)
        if is_secret:
            return _deny(
                f"Access to secret file '{secret_name}' is blocked per filesystem-and-security.md."
            )
        return _allow()

    if name in {"write_file", "edit_file"}:
        raw_path = str(args.get("Path") or args.get("path") or "")
        is_secret, secret_name = _is_secret_target(raw_path, cwd=cwd)
        if is_secret:
            return _deny(
                f"Access to secret file '{secret_name}' is blocked per filesystem-and-security.md."
            )
        decision = _check_main_branch_edit(raw_path, cwd=cwd)
        return decision if decision is not None else _allow()

    if name == "run_command":
        cmd = str(args.get("CommandLine") or args.get("commandLine") or "")
        if not cmd:
            return _allow()
        secret_decision = _check_command_secrets(cmd)
        if secret_decision is not None:
            return secret_decision
        git_decision = _check_git_mutations(cmd)
        if git_decision is not None:
            return git_decision
        return _allow()

    if name == "invoke_subagent":
        spec_decision = _check_builder_spec(args, cwd=cwd)
        return spec_decision if spec_decision is not None else _allow()

    return _allow()


def main() -> int:
    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
        if not isinstance(payload, dict):
            payload = {}
    except (json.JSONDecodeError, OSError):
        payload = {}

    sys.stdout.write(json.dumps(evaluate(payload)) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
