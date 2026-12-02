import json
import os
import subprocess
import sys
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "downstream_test_comments.py"
REPO = "example/downstream"
OTHER_REPO = "example/other-downstream"
HEAD = "a" * 40
TAG = "b" * 40
MARKER = "<!-- sticky:test-downstream -->"


def state(**overrides):
    return {
        "version": 1,
        "head_sha": HEAD,
        "tag_sha": TAG,
        "results": {REPO: "failure", OTHER_REPO: "success"},
    } | overrides


def comment(comment_id, result=None, *, login="github-actions[bot]", app="github-actions", marker=MARKER):
    body = marker + "\nPrevious battery result"
    if result is not None:
        body += "\n<!-- state:test-downstream " + json.dumps(result) + " -->\n"
    return {
        "id": comment_id,
        "body": body,
        "user": {"login": login},
        "performed_via_github_app": {"slug": app} if app else None,
    }


class DownstreamTestCommentsTests(unittest.TestCase):
    def run_command(self, pages, *args):
        return subprocess.run(
            [sys.executable, "-I", str(SCRIPT), *args],
            input=json.dumps(pages),
            env=os.environ | {"DOWNSTREAM_MAP": json.dumps([{"repo": REPO}, {"repo": OTHER_REPO}])},
            capture_output=True,
            encoding="utf-8",
        )

    def test_retry_and_cleanup_ignore_comments_without_verified_provenance(self):
        earlier = state(results={REPO: "success"})
        current = state()
        pages = [
            [comment(1, earlier), comment(2, current)],
            [
                comment(3, earlier, login="contributor"),
                comment(4, earlier, app=None),
                comment(5, earlier, marker=f"Example comment:\n{MARKER}"),
            ],
        ]
        retry = self.run_command(pages, "retry-state", HEAD)
        self.assertEqual(retry.returncode, 0, retry.stderr)
        self.assertEqual(json.loads(retry.stdout), current)

        cleanup = self.run_command(pages, "ids")
        self.assertEqual(cleanup.returncode, 0, cleanup.stderr)
        self.assertEqual(cleanup.stdout.splitlines(), ["1", "2"])

    def test_retry_rejects_unverified_or_superseded_results(self):
        valid = comment(1, state())
        cases = [
            ([comment(2, state(), login="contributor", app=None)], "No verified previous battery result"),
            ([valid, comment(2)], "No verified previous battery result"),
            ([valid, comment(2, state(head_sha="c" * 40))], "The PR head moved"),
        ]
        for comments, error in cases:
            with self.subTest(error=error):
                result = self.run_command([comments], "retry-state", HEAD)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")
                self.assertIn(error, result.stderr)

    def test_retry_rejects_legacy_or_invalid_state(self):
        legacy = state()
        del legacy["version"]
        cases = [
            (legacy, "older format"),
            (state(results={}), "invalid downstream result"),
            (state(results={"example/not-in-the-map": "failure"}), "invalid downstream result"),
        ]
        for invalid, error in cases:
            with self.subTest(state=invalid):
                result = self.run_command([[comment(1, invalid)]], "retry-state", HEAD)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")
                self.assertIn(error, result.stderr)


if __name__ == "__main__":
    unittest.main()
