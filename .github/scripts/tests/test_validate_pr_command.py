import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

import yaml


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from validate_pr_command import ValidationError, parse_command, validate  # noqa: E402


HEAD_SHA = "a" * 40
OTHER_SHA = "b" * 40
WORKFLOW = Path(__file__).resolve().parents[3] / ".github/workflows/Test Downstream.yml"
BASH = shutil.which("bash") or next(
    (str(path) for path in (Path(r"C:\Program Files\Git\bin\bash.exe"),) if path.is_file()),
    None,
)


class ValidatePrCommandTests(unittest.TestCase):
    def test_internal_commands_allow_shorthand(self):
        for command in ("/prepare-test", "/test", "/test-all"):
            with self.subTest(command=command):
                self.assertEqual(
                    validate(command, command, False, HEAD_SHA, HEAD_SHA),
                    (command, HEAD_SHA),
                )

    def test_fork_commands_require_full_matching_sha(self):
        for command in ("/prepare-test", "/test", "/test-all"):
            with self.subTest(command=command):
                with self.assertRaises(ValidationError):
                    validate(command, command, True, HEAD_SHA, HEAD_SHA)
                self.assertEqual(
                    validate(f"{command} {HEAD_SHA.upper()}", command, True, HEAD_SHA, HEAD_SHA),
                    (command, HEAD_SHA),
                )

    def test_retest_accepts_no_sha_for_forks(self):
        self.assertEqual(
            validate("/retest", "/retest", True, HEAD_SHA, HEAD_SHA),
            ("/retest", HEAD_SHA),
        )
        with self.assertRaises(ValidationError):
            parse_command(f"/retest {HEAD_SHA}", "/retest")

    def test_rejects_malformed_commands_and_shas(self):
        invalid = (
            "/test abc123",
            f"/test {HEAD_SHA} trailing",
            f"/test  {HEAD_SHA}",
            f"/test\n{HEAD_SHA}",
        )
        for comment in invalid:
            with self.subTest(comment=comment), self.assertRaises(ValidationError):
                validate(comment, "/test", True, HEAD_SHA, HEAD_SHA)

    def test_rejects_supplied_api_or_fetched_sha_mismatch(self):
        cases = (
            (f"/test {OTHER_SHA}", HEAD_SHA, HEAD_SHA),
            (f"/test {HEAD_SHA}", HEAD_SHA, OTHER_SHA),
        )
        for comment, api_sha, fetched_sha in cases:
            with self.subTest(comment=comment), self.assertRaises(ValidationError):
                validate(comment, "/test", True, api_sha, fetched_sha)

    @unittest.skipUnless(BASH, "Bash is required")
    def test_downstream_comments_only_on_fork_test_without_sha(self):
        steps = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))["jobs"]["test-downstream"]["steps"]
        step = next(step for step in steps if step.get("name") == "Comment when a fork /test is missing its SHA")
        script = """gh() { printf 'gh:%s\\n' "$@"; }\n""" + step["run"]
        cases = (
            (True, "/test", True),
            (True, "/test  ", True),
            (False, "/test", False),
            (True, f"/test {HEAD_SHA}", False),
            (True, "/test-all", False),
            (True, "/retest", False),
        )
        for fork, comment, blocked in cases:
            with self.subTest(fork=fork, comment=comment):
                result = subprocess.run(
                    [BASH, "--noprofile", "--norc"],
                    input=script,
                    env=os.environ | {
                        "GH_TOKEN": "fixture",
                        "GITHUB_REPOSITORY": "example/workflows",
                        "PR_NUMBER": "123",
                        "API_HEAD_SHA": HEAD_SHA,
                        "IS_CROSS_REPOSITORY": str(fork).lower(),
                        "COMMENT_BODY": comment,
                    },
                    capture_output=True,
                    encoding="utf-8",
                    timeout=30,
                )
                self.assertEqual(result.returncode, int(blocked), result.stdout + result.stderr)
                args = [line[3:] for line in result.stdout.splitlines() if line.startswith("gh:")]
                if blocked:
                    self.assertEqual(args[:5], ["api", "--method", "POST", "repos/example/workflows/issues/123/comments", "-f"])
                    self.assertTrue(args[5].startswith("body="))
                    self.assertIn(f"`/test {HEAD_SHA}`", args[5])
                    self.assertIn("review", args[5])
                else:
                    self.assertEqual(args, [])


if __name__ == "__main__":
    unittest.main()