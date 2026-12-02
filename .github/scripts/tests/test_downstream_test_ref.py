import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[3]
SCRIPT = Path(".github/scripts/downstream_test_ref.py")
WORKFLOW = ROOT / ".github/workflows/Test Downstream.yml"
BASH = shutil.which("bash") or next(
    (str(path) for path in (Path(r"C:\Program Files\Git\bin\bash.exe"),) if path.is_file()),
    None,
)
ACTION = "SkylineCommunications/_ReusableWorkflows/.github/actions/example"
DEPENDENCY = f"{ACTION}-helper"
LOCK = ".github/workflows/example.lock.yml"
SOURCE = ".github/workflows/example.md"
PLAIN_WORKFLOW = ".github/workflows/Ordinary workflow.yml"
ACTION_FILE = ".github/actions/example/action.yml"
METADATA = '# gh-aw-metadata: {"frontmatter_hash":"example-hash"}'
OLD_SHA = "1" * 40
OTHER_SHA = "2" * 40
MANIFEST = {
    "version": 1,
    "actions": [
        {"repo": ACTION, "version": "main", "sha": OLD_SHA},
        {"repo": "actions/checkout", "version": "v7", "sha": OTHER_SHA},
    ],
    "threat_detection": {"mode": "enabled"},
}


def tag_step(job, step_id):
    steps = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))["jobs"][job]["steps"]
    return next(step["run"] for step in steps if step.get("id") == step_id)


def lock_yaml(manifest):
    return f"""{METADATA}
# gh-aw-manifest: {json.dumps(manifest, separators=(",", ":"))}
#   - {ACTION}@{OLD_SHA} # main
on: workflow_call
jobs:
  agent:
    runs-on: ubuntu-latest
    steps:
      - uses: {ACTION}@{OLD_SHA} # main
      - uses: actions/checkout@{OTHER_SHA} # v7
      - run: |
          echo Reference example: {ACTION}@main
"""


class DownstreamTestRefTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.repo = Path(temporary.name) / "source"
        self.repo.mkdir()
        self.remote = Path(temporary.name) / "origin.git"
        self.git("init", "--quiet")
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "fixture@example.com")
        self.git("config", "commit.gpgsign", "false")
        self.git("config", "core.autocrlf", "false")
        self.git("config", "core.hooksPath", str(Path(temporary.name) / "no-hooks"))
        self.git("init", "--quiet", "--bare", str(self.remote))
        self.git("remote", "add", "origin", str(self.remote))
        self.write(SCRIPT, (ROOT / SCRIPT).read_text(encoding="utf-8"))
        self.write(LOCK, lock_yaml(MANIFEST))
        self.write(SOURCE, "---\non: workflow_call\n---\nAgent prompt.\n")
        self.write(PLAIN_WORKFLOW, f"uses: {ACTION}@main\n")
        self.write(ACTION_FILE, f"uses: {DEPENDENCY}@main\n")
        self.write(".github/actions/example-helper/action.yml", "name: Nested helper\n")
        self.base = self.commit()

    def write(self, path, text):
        path = self.repo / path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.repo, encoding="utf-8").strip()

    def commit(self):
        self.git("add", "--all")
        self.git("commit", "--quiet", "-m", "Fixture")
        return self.git("rev-parse", "HEAD")

    def run_tag_step(self, job, step_id, **env):
        return subprocess.run(
            [BASH, "--noprofile", "--norc", "-e", "-o", "pipefail"],
            input=tag_step(job, step_id),
            cwd=self.repo,
            env=os.environ | env,
            capture_output=True,
            encoding="utf-8",
        )

    def run_builder(self, job, head):
        output = self.repo.parent / "github-output"
        output.write_text("", encoding="utf-8")
        result = self.run_tag_step(
            job, "build-tag", HEAD_SHA=head, PR_NUMBER="123", GITHUB_OUTPUT="../github-output"
        )
        return result, output.read_text(encoding="utf-8")

    @unittest.skipUnless(BASH and shutil.which("python3"), "tag builders require Bash and python3")
    def test_both_tag_builders_pin_test_actions_without_checking_out_pr_files(self):
        self.write(SCRIPT, "raise SystemExit('Use the trusted orchestrator script')\n")
        approved_head = self.commit()
        self.git("switch", "--detach", self.base)
        original_tree = self.git("write-tree")

        for job, test_ref in (
            ("prepare-manual-test-ref", "test-pr-123"),
            ("test-downstream", "test-downstream"),
        ):
            with self.subTest(test_ref=test_ref):
                result, output = self.run_builder(job, approved_head)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                outputs = dict(line.split("=", 1) for line in output.splitlines())
                if job == "prepare-manual-test-ref":
                    self.assertEqual(outputs["test_ref"], test_ref)

                tag_sha = outputs["tag_sha"]
                push = self.run_tag_step(job, "publish-tag", TAG_SHA=tag_sha, TEST_REF=test_ref)
                self.assertEqual(push.returncode, 0, push.stdout + push.stderr)
                self.assertEqual(self.git("ls-remote", "--tags", "origin", test_ref), f"{tag_sha}\trefs/tags/{test_ref}")
                self.assertEqual(self.git("rev-parse", "HEAD"), self.base)
                self.assertEqual(self.git("write-tree"), original_tree)
                self.assertEqual(self.git("status", "--porcelain"), "")

                snapshot = self.git("rev-parse", f"{tag_sha}^")
                self.assertEqual(self.git("rev-parse", f"{snapshot}^"), approved_head)
                self.assertEqual(self.git("show", f"{snapshot}:{PLAIN_WORKFLOW}"), f"uses: {ACTION}@{test_ref}")
                self.assertEqual(self.git("show", f"{snapshot}:{ACTION_FILE}"), f"uses: {DEPENDENCY}@{test_ref}")
                self.assertEqual(self.git("show", f"{tag_sha}:{PLAIN_WORKFLOW}"), f"uses: {ACTION}@{test_ref}")

                published = self.git("show", f"{tag_sha}:{LOCK}")
                manifest = json.loads(published.splitlines()[1].removeprefix("# gh-aw-manifest: "))
                expected_manifest = MANIFEST | {
                    "actions": [MANIFEST["actions"][0] | {"sha": snapshot}, MANIFEST["actions"][1]],
                }
                self.assertEqual(manifest, expected_manifest)
                self.assertEqual(
                    published,
                    lock_yaml(expected_manifest).replace(f"{ACTION}@{OLD_SHA}", f"{ACTION}@{snapshot}").strip(),
                )
                self.assertEqual(
                    self.git("show", f"{tag_sha}:{SOURCE}"), self.git("show", f"{approved_head}:{SOURCE}")
                )

    @unittest.skipUnless(BASH and shutil.which("python3"), "tag builders require Bash and python3")
    def test_inconsistent_manifest_blocks_tag_publication(self):
        wrong_manifest = MANIFEST | {
            "actions": [MANIFEST["actions"][0] | {"sha": OTHER_SHA}, MANIFEST["actions"][1]],
        }
        self.write(LOCK, lock_yaml(wrong_manifest))
        approved_head = self.commit()
        self.git("switch", "--detach", self.base)
        result, output = self.run_builder("test-downstream", approved_head)

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("action refs do not match the gh-aw manifest", result.stderr)
        self.assertNotIn("tag_sha=", output)
        self.assertEqual(self.git("ls-remote", "--tags", "origin"), "")

    def test_affected_workflows_include_compiled_source_and_action_consumers(self):
        self.write(SOURCE, "---\non: workflow_call\n---\nUpdated prompt.\n")
        self.write(".github/workflows/notes.md", "Not a workflow source.\n")
        source_head = self.commit()
        self.write(".github/actions/example/test.txt", "Example change.\n")
        action_head = self.commit()

        def affected(base, head):
            return subprocess.check_output(
                [sys.executable, "-I", str(ROOT / SCRIPT), "affected", base, head],
                cwd=self.repo,
                encoding="utf-8",
            ).splitlines()

        self.assertEqual(affected(self.base, source_head), [Path(LOCK).name])
        self.assertEqual(affected(source_head, action_head), [Path(PLAIN_WORKFLOW).name, Path(LOCK).name])


if __name__ == "__main__":
    unittest.main()
