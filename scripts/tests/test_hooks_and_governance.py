#!/usr/bin/env python3
"""Unit tests for PreToolUse hook guard and governance validation."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO_ROOT / "global" / "hooks"))
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import pre_tool_guard  # noqa: E402
import validate_governance  # noqa: E402


class TestPreToolGuardSecrets(unittest.TestCase):
    def test_read_file_denies_env_and_allows_templates(self) -> None:
        for secret in (".env", "/srv/app/.env", "/srv/app/.env.local", ".env.production"):
            res = pre_tool_guard.evaluate({"toolCall": {"name": "read_file", "args": {"Path": secret}}})
            self.assertEqual(res["decision"], "deny", f"Expected deny for {secret}")

        for allowed in (".env.example", "/srv/app/.env.sample", ".env.template"):
            res = pre_tool_guard.evaluate({"toolCall": {"name": "read_file", "args": {"Path": allowed}}})
            self.assertEqual(res["decision"], "allow", f"Expected allow for {allowed}")

    def test_read_file_denies_keys_and_configs(self) -> None:
        for secret in (
            "/home/user/.nexus_api_key",
            "/home/user/.config/rclone/rclone.conf",
            "certs/foo.key",
            "certs/server.pem",
        ):
            res = pre_tool_guard.evaluate({"toolCall": {"name": "read_file", "args": {"Path": secret}}})
            self.assertEqual(res["decision"], "deny", f"Expected deny for {secret}")

    def test_run_command_denies_secret_reads_without_false_positives(self) -> None:
        for cmd in (
            "cat .env",
            "head -n 5 /srv/.env.prod",
            "less ~/.config/rclone/rclone.conf",
            "python3 -c \"print(open('.env').read())\"",
            "python3 -c \"open('/srv/app/.env').read()\"",
            "bash -c \"cat /srv/app/.env\"",
            "cat<.nexus_api_key",
        ):
            res = pre_tool_guard.evaluate({"toolCall": {"name": "run_command", "args": {"CommandLine": cmd}}})
            self.assertEqual(res["decision"], "deny", f"Expected deny for {cmd}")

        for safe_cmd in (
            "git status -sb",
            "cat .gitignore",
            "cat .env.example",
            "python3 -B scripts/validate_governance.py",
            "rclone --config ~/.config/rclone/rclone.conf copy /src remote:dst",
            "docker compose --env-file .env config",
            "test -f .env",
            "[ -f .env ]",
            "git check-ignore .env",
        ):
            res = pre_tool_guard.evaluate({"toolCall": {"name": "run_command", "args": {"CommandLine": safe_cmd}}})
            self.assertEqual(res["decision"], "allow", f"Expected allow for {safe_cmd}")

    def test_write_and_edit_deny_secrets_and_symlinks(self) -> None:
        for tool in ("write_file", "edit_file"):
            res = pre_tool_guard.evaluate({"toolCall": {"name": tool, "args": {"Path": "/srv/app/.env"}}})
            self.assertEqual(res["decision"], "deny", f"Expected deny for {tool} on .env")

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            secret = tmp / ".env"
            secret.write_text("SECRET=1\n", encoding="utf-8")
            link = tmp / "alias.txt"
            link.symlink_to(secret)
            res = pre_tool_guard.evaluate({"toolCall": {"name": "read_file", "args": {"Path": str(link)}}})
            self.assertEqual(res["decision"], "deny")


class TestPreToolGuardGitAndMainBranch(unittest.TestCase):
    def _init_temp_repo(self, branch: str = "main") -> tempfile.TemporaryDirectory[str]:
        tmpdir = tempfile.TemporaryDirectory()
        repo = Path(tmpdir.name)
        subprocess.run(["git", "init", "-b", branch, str(repo)], check=True, capture_output=True)
        subprocess.run(["git", "-C", str(repo), "config", "user.name", "Test"], check=True, capture_output=True)
        subprocess.run(
            ["git", "-C", str(repo), "config", "user.email", "test@example.com"],
            check=True,
            capture_output=True,
        )
        readme = repo / "README.md"
        readme.write_text("# temp\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(repo), "add", "README.md"], check=True, capture_output=True)
        subprocess.run(["git", "-C", str(repo), "commit", "-m", "init"], check=True, capture_output=True)
        return tmpdir

    def test_write_and_edit_on_main_require_force_ask(self) -> None:
        gemini_only = ((Path.home() / ".gemini").resolve(),)
        with (
            self._init_temp_repo("main") as tmpdir,
            mock.patch.object(pre_tool_guard, "_skip_paths", return_value=gemini_only),
        ):
            repo = Path(tmpdir)
            for tool in ("write_file", "edit_file"):
                res = pre_tool_guard.evaluate(
                    {"toolCall": {"name": tool, "args": {"Path": str(repo / "nested" / "new_file.py")}}}
                )
                self.assertEqual(res["decision"], "force_ask")
                self.assertIn("new_file.py", res["reason"])

            rel_res = pre_tool_guard.evaluate(
                {
                    "cwd": str(repo),
                    "toolCall": {"name": "write_file", "args": {"Path": "rel_file.py"}},
                }
            )
            self.assertEqual(rel_res["decision"], "force_ask")
            self.assertIn("rel_file.py", rel_res["reason"])

            subprocess.run(["git", "-C", str(repo), "checkout", "-b", "feat/test"], check=True, capture_output=True)
            for tool in ("write_file", "edit_file"):
                res = pre_tool_guard.evaluate(
                    {"toolCall": {"name": tool, "args": {"Path": str(repo / "nested" / "new_file.py")}}}
                )
                self.assertEqual(res["decision"], "allow")

    def test_artifact_and_tmp_paths_bypass_main_guard(self) -> None:
        gemini_artifact = str(Path.home() / ".gemini" / "antigravity-cli" / "brain" / "conv" / "plan.md")
        for path in (gemini_artifact, "/tmp/scratch_notes.md"):
            res = pre_tool_guard.evaluate({"toolCall": {"name": "write_file", "args": {"Path": path}}})
            self.assertEqual(res["decision"], "allow")

    def test_git_mutation_commands(self) -> None:
        for cmd in ("git push --force origin feat", "git push -f origin feat", "git -C /tmp push origin feat --force"):
            res = pre_tool_guard.evaluate({"toolCall": {"name": "run_command", "args": {"CommandLine": cmd}}})
            self.assertEqual(res["decision"], "deny", f"Expected deny for {cmd}")

        for cmd in (
            "git push --force-with-lease origin feat",
            "git push origin feat",
            "git commit -m 'msg'",
            "git -C /repo merge feat/x",
            "git reset --hard HEAD",
            "cd /tmp\ngit commit -m hi",
            "bash -c \"git commit -m hi\"",
            "sh -lc \"git commit -m hi\"",
        ):
            res = pre_tool_guard.evaluate({"toolCall": {"name": "run_command", "args": {"CommandLine": cmd}}})
            self.assertEqual(res["decision"], "force_ask", f"Expected force_ask for {cmd}")

        for cmd in ("git status", "git diff --check", "git reset HEAD file.txt"):
            res = pre_tool_guard.evaluate({"toolCall": {"name": "run_command", "args": {"CommandLine": cmd}}})
            self.assertEqual(res["decision"], "allow", f"Expected allow for {cmd}")

    def test_subprocess_smoke(self) -> None:
        guard_script = REPO_ROOT / "global" / "hooks" / "pre_tool_guard.py"
        payload = json.dumps({"toolCall": {"name": "read_file", "args": {"Path": "/app/.env"}}})
        proc = subprocess.run(
            [sys.executable, "-B", str(guard_script)],
            input=payload,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0)
        parsed = json.loads(proc.stdout)
        self.assertEqual(parsed["decision"], "deny")


class TestPreToolGuardBuilderSpec(unittest.TestCase):
    def test_non_builder_subagents_allow_without_spec(self) -> None:
        for tool_args in (
            {"TypeName": "research", "Role": "Codebase Researcher", "Prompt": "Find auth callers."},
            {"TypeName": "image-generator", "Role": "Asset Creator", "Prompt": "Draw icon."},
            {"TypeName": "self", "Role": "Codebase Scout", "Prompt": "Locate files."},
            {"TypeName": "self", "Role": "Adversarial Reviewer", "Prompt": "Review diff."},
            {"TypeName": "self", "Role": "Implementation Reviewer", "Prompt": "Review PR."},
            {"TypeName": "self", "Role": "Refactor Auditor", "Prompt": "Audit refactor."},
            {"TypeName": "self", "Role": "Planner", "Prompt": "Plan feature."},
            {"TypeName": "self", "Role": "Documenter", "Prompt": "Update README."},
        ):
            res = pre_tool_guard.evaluate({"toolCall": {"name": "invoke_subagent", "args": tool_args}})
            self.assertEqual(res["decision"], "allow", f"Expected allow for {tool_args}")

    def test_builder_subagent_denies_when_spec_missing_or_unreferenced(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            res_no_ref = pre_tool_guard.evaluate(
                {
                    "cwd": tmpdir,
                    "toolCall": {
                        "name": "invoke_subagent",
                        "args": {"TypeName": "self", "Role": "Backend Builder", "Prompt": "Edit foo.py."},
                    },
                }
            )
            self.assertEqual(res_no_ref["decision"], "deny")

            res_no_file = pre_tool_guard.evaluate(
                {
                    "cwd": tmpdir,
                    "toolCall": {
                        "name": "invoke_subagent",
                        "args": {
                            "TypeName": "self",
                            "Role": "Backend Engineer",
                            "Prompt": "Follow SPEC.md and edit foo.py.",
                        },
                    },
                }
            )
            self.assertEqual(res_no_file["decision"], "deny")

            templates_dir = Path(tmpdir) / "templates"
            templates_dir.mkdir()
            (templates_dir / "SPEC.md").write_text("# template\n", encoding="utf-8")
            res_template_only = pre_tool_guard.evaluate(
                {
                    "cwd": tmpdir,
                    "toolCall": {
                        "name": "invoke_subagent",
                        "args": {
                            "TypeName": "self",
                            "Role": "Backend Builder",
                            "Prompt": "Use templates/SPEC.md to guide changes.",
                        },
                    },
                }
            )
            self.assertEqual(res_template_only["decision"], "deny")

    def test_builder_subagent_allows_when_spec_exists_in_cwd_git_root_or_prompt_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            non_git = Path(tmpdir) / "plain"
            non_git.mkdir()
            (non_git / "SPEC.md").write_text("# SPEC: plain\n", encoding="utf-8")
            res_non_git = pre_tool_guard.evaluate(
                {
                    "cwd": str(non_git),
                    "toolCall": {
                        "name": "invoke_subagent",
                        "args": {"TypeName": "self", "Role": "Executor", "Prompt": "Follow SPEC.md."},
                    },
                }
            )
            self.assertEqual(res_non_git["decision"], "allow")

            repo = Path(tmpdir) / "repo"
            subprocess.run(["git", "init", "-b", "main", str(repo)], check=True, capture_output=True)
            nested = repo / "sub" / "dir"
            nested.mkdir(parents=True)
            (repo / "SPEC.md").write_text("# SPEC: test\n", encoding="utf-8")

            res_git_root = pre_tool_guard.evaluate(
                {
                    "cwd": str(nested),
                    "toolCall": {
                        "name": "invoke_subagent",
                        "args": {"TypeName": "self", "Role": "Python Builder", "Prompt": "Implement SPEC.md."},
                    },
                }
            )
            self.assertEqual(res_git_root["decision"], "allow")

            with tempfile.TemporaryDirectory() as worktree:
                wt_spec = Path(worktree) / "SPEC.md"
                wt_spec.write_text("# SPEC: wt\n", encoding="utf-8")
                for prompt in (
                    f"Read [{wt_spec}] and apply changes.",
                    f"Read file://{wt_spec} and apply changes.",
                ):
                    res_explicit = pre_tool_guard.evaluate(
                        {
                            "cwd": "/tmp",
                            "toolCall": {
                                "name": "invoke_subagent",
                                "args": {
                                    "TypeName": "self",
                                    "Role": "Refactor Implementer",
                                    "Prompt": prompt,
                                },
                            },
                        }
                    )
                    self.assertEqual(res_explicit["decision"], "allow", f"Failed for {prompt}")


class TestValidateGovernance(unittest.TestCase):
    def test_repo_passes_validation(self) -> None:
        errors, _warnings = validate_governance.validate(REPO_ROOT, check_symlinks=False)
        self.assertEqual(errors, [])

    def test_invalid_frontmatter_and_hooks_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            rules_dir = root / "global" / "rules"
            hooks_dir = root / "global" / "hooks"
            rules_dir.mkdir(parents=True)
            hooks_dir.mkdir(parents=True)

            (rules_dir / "bad.md").write_text("---\ntrigger: invalid\n---\n# Bad\n", encoding="utf-8")
            (hooks_dir / "hooks.json").write_text("{not valid json", encoding="utf-8")

            errors, _ = validate_governance.validate(root, check_symlinks=False)
            self.assertTrue(any("invalid trigger" in e for e in errors))
            self.assertTrue(any("missing non-empty description" in e for e in errors))
            self.assertTrue(any("invalid JSON" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
