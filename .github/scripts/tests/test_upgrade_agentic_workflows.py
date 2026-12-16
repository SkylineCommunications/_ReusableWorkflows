import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from unittest import mock


SCRIPT_PATH = Path(__file__).parents[1] / "upgrade_agentic_workflows.py"
SPEC = importlib.util.spec_from_file_location("upgrade_agentic_workflows", SCRIPT_PATH)
UPGRADER = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
sys.modules[SPEC.name] = UPGRADER
SPEC.loader.exec_module(UPGRADER)

REPOSITORY = "example/workflows"

# Mimics the gh-aw behaviour the upgrader relies on: `upgrade` creates optional
# authoring files and compiles; the lock records whether .github/agents exists;
# --force-refresh-action-pins repins this repository's actions to HEAD.
FAKE_CLI = textwrap.dedent(
    """
    import json, os, subprocess, sys
    from pathlib import Path

    root = Path.cwd()
    args = sys.argv[1:]
    with open(os.environ["FAKE_GH_AW_LOG"], "a", encoding="utf-8") as log:
        log.write(" ".join(args) + "\\n")
    actions_lock = root / ".github/aw/actions-lock.json"

    def write(path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\\n") as handle:
            handle.write(text)

    def compile_lock(refresh):
        data = json.loads(actions_lock.read_text(encoding="utf-8"))
        if refresh and not os.environ.get("FAKE_GH_AW_IGNORE_REFRESH"):
            head = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
            for entry in data["entries"].values():
                if "/.github/actions/" in entry["repo"]:
                    entry["sha"] = head
            write(actions_lock, json.dumps(data, indent=2) + "\\n")
        version = os.environ["FAKE_GH_AW_VERSION"]
        metadata = {"compiler_version": version, "engine_versions": {"copilot": "engine-" + version}}
        manifest = {"actions": list(data["entries"].values()), "containers": []}
        body = "# agents: " + str((root / ".github/agents").exists()) + "\\n"
        if os.environ.get("FAKE_GH_AW_UNSTABLE"):
            counter = root.parent / "compile-count"
            count = int(counter.read_text()) + 1 if counter.exists() else 1
            counter.write_text(str(count))
            body += "# build: " + str(count) + "\\n"
        write(
            root / ".github/workflows/demo.lock.yml",
            "# gh-aw-metadata: " + json.dumps(metadata) + "\\n# gh-aw-manifest: " + json.dumps(manifest) + "\\n" + body,
        )

    if args[0] == "upgrade":
        write(root / ".github/agents/agentic-workflows.md", "optional agent\\n")
        write(root / ".gitattributes", "* text=auto\\n# rewritten by upgrade\\n")
        compile_lock(False)
    elif args[0] == "compile":
        compile_lock("--force-refresh-action-pins" in args)
    else:
        sys.exit(2)
    """
)


class AgenticWorkflowUpgraderTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        base = Path(self.temporary_directory.name)
        self.repo_root = base / "repo"
        self.repo_root.mkdir()
        self.fake_cli = base / "fake_gh_aw.py"
        self.fake_cli.write_text(FAKE_CLI, encoding="utf-8")
        self.log = base / "cli.log"
        self.environment = mock.patch.dict(
            os.environ, {"FAKE_GH_AW_LOG": str(self.log), "FAKE_GH_AW_VERSION": "v1.0.0"}
        )
        self.environment.start()

        self._git("init", "-q")
        self._git("config", "user.name", "Test")
        self._git("config", "user.email", "test@example.invalid")
        self._git("config", "core.autocrlf", "false")
        self._write(".gitattributes", "* text=auto\n")
        self._write(".github/actions/demo/action.yml", "name: demo\n")
        self._write(".github/workflows/demo.md", "# Demo workflow\n")
        pinned = self._commit("Add demo action")
        self._write(
            ".github/aw/actions-lock.json",
            json.dumps(
                {
                    "entries": {
                        f"{REPOSITORY}/.github/actions/demo@main": {
                            "repo": f"{REPOSITORY}/.github/actions/demo",
                            "version": "main",
                            "sha": pinned,
                        },
                        "actions/checkout@v7": {"repo": "actions/checkout", "version": "v7", "sha": "1" * 40},
                    }
                },
                indent=2,
            )
            + "\n",
        )
        self._run_cli("compile")
        self.pinned = pinned
        self._commit("Compile demo workflow")
        self._write("README.md", "Unrelated change after the action was pinned.\n")
        self._commit("Unrelated change")
        self.log.write_text("", encoding="utf-8")

    def tearDown(self):
        self.environment.stop()
        self.temporary_directory.cleanup()

    def _git(self, *args):
        return subprocess.run(
            ["git", *args], cwd=self.repo_root, check=True, capture_output=True, text=True
        ).stdout.strip()

    def _write(self, relative_path, text):
        path = self.repo_root / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)

    def _commit(self, message):
        self._git("add", "-A")
        self._git("commit", "-qm", message)
        return self._git("rev-parse", "HEAD")

    def _run_cli(self, *args):
        subprocess.run([sys.executable, str(self.fake_cli), *args], cwd=self.repo_root, check=True)

    def _upgrade(self, version="v1.1.0", **environment):
        with mock.patch.dict(os.environ, {"FAKE_GH_AW_VERSION": version, **environment}):
            return UPGRADER.upgrade_repository(
                self.repo_root, [sys.executable, str(self.fake_cli)], REPOSITORY
            )

    def _pinned_sha(self):
        return UPGRADER.composite_pins(self.repo_root, REPOSITORY)[".github/actions/demo"]

    def test_current_compiler_version_fails_closed_on_inconsistent_locks(self):
        self.assertEqual("v1.0.0", UPGRADER.current_compiler_version(self.repo_root))

        second_lock = self.repo_root / ".github/workflows/other.lock.yml"
        second_lock.write_text('# gh-aw-metadata: {"compiler_version": "v1.1.0"}\n', encoding="utf-8")
        with self.assertRaisesRegex(UPGRADER.UpgradeError, "different gh-aw versions"):
            UPGRADER.current_compiler_version(self.repo_root)

        for header in ("# corrupted\n", '# gh-aw-metadata: {"compiler_version": "1.1.0"}\n'):
            with self.subTest(header=header):
                second_lock.write_text(header, encoding="utf-8")
                with self.assertRaises(UPGRADER.UpgradeError):
                    UPGRADER.current_compiler_version(self.repo_root)

        with tempfile.TemporaryDirectory() as empty:
            self.assertIsNone(UPGRADER.current_compiler_version(Path(empty)))

    def test_target_version_never_downgrades(self):
        self.assertEqual("v1.4.8", UPGRADER.select_target_version("v1.2.2", "v1.4.8"))
        self.assertEqual("v1.10.0", UPGRADER.select_target_version("v1.9.9", "v1.10.0"))
        self.assertEqual("v1.4.13", UPGRADER.select_target_version("v1.4.13", "v1.4.8"))
        for invalid in ("1.4.8", "v1.4", "v1.4.8-rc.1"):
            with self.subTest(version=invalid), self.assertRaises(UPGRADER.UpgradeError):
                UPGRADER.select_target_version("v1.2.2", invalid)

    def test_checksum_must_match_exactly_one_entry(self):
        asset = Path(self.temporary_directory.name) / "linux-amd64"
        asset.write_bytes(b"binary")
        digest = "0" * 64
        actual = UPGRADER.hashlib.sha256(b"binary").hexdigest()
        UPGRADER.verify_checksum(asset, f"{digest}  linux-arm64\n{actual}  linux-amd64\n", "linux-amd64")
        for checksums in (f"{digest}  linux-amd64\n", f"{actual}  linux-arm64\n", f"{actual}  linux-amd64\n" * 2):
            with self.subTest(checksums=checksums), self.assertRaises(UPGRADER.UpgradeError):
                UPGRADER.verify_checksum(asset, checksums, "linux-amd64")

    def test_upgrade_discards_optional_files_before_the_final_compile(self):
        result = self._upgrade()

        self.assertEqual({".github/agents/agentic-workflows.md", ".gitattributes"}, set(result.discarded_paths))
        self.assertFalse((self.repo_root / ".github/agents").exists())
        self.assertEqual("* text=auto\n", (self.repo_root / ".gitattributes").read_text(encoding="utf-8"))
        lock = (self.repo_root / ".github/workflows/demo.lock.yml").read_text(encoding="utf-8")
        self.assertIn('"compiler_version": "v1.1.0"', lock)
        self.assertIn("# agents: False", lock)
        self.assertEqual([(" M", ".github/workflows/demo.lock.yml")], UPGRADER.git_status(self.repo_root))

    def test_composite_pins_refresh_only_when_the_action_changed(self):
        result = self._upgrade()
        self.assertEqual((), result.stale_actions)
        self.assertEqual(self.pinned, self._pinned_sha())
        self.assertNotIn("--force-refresh-action-pins", self.log.read_text(encoding="utf-8"))

        self._git("restore", "--source=HEAD", "--staged", "--worktree", ".")
        self._write(".github/actions/demo/action.yml", "name: demo\ndescription: changed\n")
        head = self._commit("Change demo action")
        result = self._upgrade(version="v1.0.0")

        self.assertEqual((".github/actions/demo",), result.stale_actions)
        self.assertEqual(head, self._pinned_sha())
        self.assertIn("--force-refresh-action-pins", self.log.read_text(encoding="utf-8"))

    def test_upgrade_fails_closed_when_pins_or_output_are_not_stable(self):
        with self.assertRaisesRegex(UPGRADER.UpgradeError, "not reproducible"):
            self._upgrade(FAKE_GH_AW_UNSTABLE="1")

        self._git("restore", "--source=HEAD", "--staged", "--worktree", ".")
        self._write(".github/actions/demo/action.yml", "name: demo\ndescription: changed\n")
        self._commit("Change demo action")
        with self.assertRaisesRegex(UPGRADER.UpgradeError, "were not refreshed"):
            self._upgrade(FAKE_GH_AW_IGNORE_REFRESH="1")

    def test_summary_lists_only_changed_components(self):
        before = UPGRADER.capture_inventory(self.repo_root)
        self._upgrade()
        rows = UPGRADER.summary_rows(before, UPGRADER.capture_inventory(self.repo_root))

        self.assertEqual(
            [
                ("Compiler: `gh-aw`", "v1.0.0", "v1.1.0"),
                ("Engine: `copilot`", "engine-v1.0.0", "engine-v1.1.0"),
            ],
            rows,
        )

    def test_new_job_permissions_are_reported_as_caller_requirements(self):
        lock = self.repo_root / ".github/workflows/demo.lock.yml"
        header = "".join(lock.read_text(encoding="utf-8").splitlines(keepends=True)[:2])

        def write_jobs(activation_permissions):
            lock.write_text(
                header
                + "permissions: {}\njobs:\n  activation:\n    runs-on: ubuntu-latest\n    permissions:\n"
                + activation_permissions
                + "    steps: []\n  conclusion:\n    permissions:\n      issues: write\n",
                encoding="utf-8",
            )

        write_jobs("      contents: read\n")
        before = UPGRADER.capture_inventory(self.repo_root)
        self.assertEqual({"contents": "read", "issues": "write"}, UPGRADER.required_permissions(lock))

        write_jobs("      contents: write\n      id-token: write # OIDC\n      actions: none\n")
        after = UPGRADER.capture_inventory(self.repo_root)

        increases = UPGRADER.permission_increases(before, after)
        self.assertEqual(["contents: write", "id-token: write"], increases)
        summary = UPGRADER.render_summary("v1.0.0", "v1.1.0", UPGRADER.summary_rows(before, after), None, increases)
        self.assertIn("must grant them before this PR is merged", summary)
        self.assertIn("| Permission: `id-token` | none | write |", summary)
        self.assertEqual([], UPGRADER.permission_increases(after, before))

    def test_containers_are_keyed_by_name_across_manifest_formats(self):
        digest = "sha256:" + "a" * 64
        for container in (
            {"image": "ghcr.io/org/agent:1.2", "digest": digest},
            {"image": f"ghcr.io/org/agent:1.2@{digest}", "digest": ""},
        ):
            with self.subTest(container=container):
                self.assertEqual(
                    ("ghcr.io/org/agent", "1.2 (aaaaaaaaaaaa)"), UPGRADER.describe_container(container)
                )
        self.assertEqual(
            ("localhost:5000/node", "untagged (unpinned)"),
            UPGRADER.describe_container({"image": "localhost:5000/node"}),
        )


if __name__ == "__main__":
    unittest.main()
