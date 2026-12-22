import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml


REPO_ROOT = Path(__file__).resolve().parents[3]
WORKFLOW = REPO_ROOT / ".github" / "workflows" / "Agent Marketplace Workflow.yml"
MANAGED_ORGS_FILE = REPO_ROOT / ".github" / "actions" / "is-skyline-managed-org" / "managed-orgs.txt"
ACTION_PREFIX = "SkylineCommunications/_ReusableWorkflows/.github/actions/"
BASH = shutil.which("bash") or next(
    (str(path) for path in (Path("C:/Program Files/Git/bin/bash.exe"),) if path.is_file()),
    None,
)


def _write_executable(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8", newline="\n")
    path.chmod(path.stat().st_mode | stat.S_IXUSR)


def _write_python_shim(bin_dir: Path, name: str, script_body: str) -> None:
    py_script = bin_dir / f"_{name}.py"
    py_script.write_text(script_body, encoding="utf-8", newline="\n")
    py_exe = Path(sys.executable).as_posix()
    py_path = py_script.as_posix()
    _write_executable(bin_dir / name, f'#!/bin/sh\nexec "{py_exe}" "{py_path}" "$@"\n')


def _make_stub_bin(directory: Path) -> Path:
    bin_dir = directory / "bin"
    bin_dir.mkdir()

    # Fake `gh` controlled by FAKE_GH_REPOS_JSON (map of lowercase full_name -> metadata dict).
    _write_python_shim(
        bin_dir,
        "gh",
        """import json, os, sys

args = sys.argv[1:]
repos = json.loads(os.environ.get("FAKE_GH_REPOS_JSON", "{}"))
log_path = os.environ.get("FAKE_GH_LOG")
if log_path:
    with open(log_path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(args) + "\\n")

if not args:
    sys.exit(2)

if args[0] == "auth":
    sys.exit(0)

if args[0] == "repo" and len(args) >= 3 and args[1] == "clone":
    repo_key = args[2].lower()
    dest = args[3]
    if repo_key not in repos or repos[repo_key].get("clone_fail"):
        sys.exit(1)
    os.makedirs(dest, exist_ok=True)
    sys.exit(0)

if args[0] == "pr" and len(args) >= 2 and args[1] == "list":
    print("")
    sys.exit(0)

if args[0] == "pr" and len(args) >= 2 and args[1] == "create":
    sys.exit(0)

if args[0] == "api":
    # Support `gh api repos/owner/repo` and `gh api -X GET repos/owner/repo/contents/... -f ref=...`
    endpoint = None
    ref = None
    i = 1
    while i < len(args):
        if args[i] in ("-X", "--method") and i + 1 < len(args):
            i += 2
        elif args[i] in ("-f", "--raw-field") and i + 1 < len(args):
            kv = args[i + 1]
            if kv.startswith("ref="):
                ref = kv[4:]
            i += 2
        elif endpoint is None and not args[i].startswith("-"):
            endpoint = args[i]
            i += 1
        else:
            i += 1

    if not endpoint:
        sys.exit(2)

    if "/contents/" in endpoint:
        repo_part, rest = endpoint.split("/contents/", 1)
        repo_key = repo_part.removeprefix("repos/").lower()
        meta = repos.get(repo_key)
        if not meta or meta.get("api_fail"):
            sys.exit(1)
        files = meta.get("files", {})
        allowed_refs = files.get(rest)
        if allowed_refs is True or (isinstance(allowed_refs, list) and ref in allowed_refs):
            print(json.dumps({"path": rest}))
            sys.exit(0)
        sys.stderr.write("HTTP 404: Not Found\\n")
        sys.exit(1)

    repo_key = endpoint.removeprefix("repos/").lower()
    meta = repos.get(repo_key)
    if not meta or meta.get("api_fail"):
        sys.stderr.write("HTTP 404: Not Found\\n")
        sys.exit(1)
    payload = {
        "full_name": meta.get("full_name", repo_key),
        "visibility": meta.get("visibility", "private"),
        "topics": meta.get("topics", []),
    }
    print(json.dumps(payload))
    sys.exit(0)

sys.exit(0)
""",
    )

    _write_python_shim(
        bin_dir,
        "skyline-publish",
        """import json, os, sys

args = sys.argv[1:]
log_path = os.environ.get("FAKE_PUBLISH_LOG")
if log_path:
    with open(log_path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(args) + "\\n")

if args and args[0] in ("build-marketplace", "package-plugin"):
    out_flag = "--staging" if args[0] == "build-marketplace" else "--output"
    if out_flag in args:
        out_dir = args[args.index(out_flag) + 1]
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "provenance.json"), "w", encoding="utf-8") as fh:
            json.dump({"manifestVersion": "1.2.3"}, fh)
elif args and args[0] == "update-marketplace":
    if "--marketplace-dir" in args:
        mdir = args[args.index("--marketplace-dir") + 1]
        os.makedirs(mdir, exist_ok=True)
        with open(os.path.join(mdir, "provenance.json"), "w", encoding="utf-8") as fh:
            json.dump({"manifestVersion": "2.0.0"}, fh)
sys.exit(0)
""",
    )

    # Provide a minimal jq fallback only on developer machines without jq installed.
    # CI (ubuntu-latest) always uses real jq.
    if shutil.which("jq") is None:
        _write_python_shim(
            bin_dir,
            "jq",
            """import json, sys

args = sys.argv[1:]
raw = False
compact = False
slurp = False
null_input = False
exit_status = False
str_vars = {}
json_vars = {}
expr = None
files = []

i = 0
while i < len(args):
    a = args[i]
    if a in ("-r", "-c", "-s", "-n", "-e") or (a.startswith("-") and not a.startswith("--") and set(a[1:]) <= set("rcsne")):
        for ch in a[1:]:
            if ch == "r": raw = True
            elif ch == "c": compact = True
            elif ch == "s": slurp = True
            elif ch == "n": null_input = True
            elif ch == "e": exit_status = True
        i += 1
    elif a == "--arg" and i + 2 < len(args):
        str_vars[args[i + 1]] = args[i + 2]
        i += 3
    elif a == "--argjson" and i + 2 < len(args):
        json_vars[args[i + 1]] = json.loads(args[i + 2])
        i += 3
    elif expr is None:
        expr = a
        i += 1
    else:
        files.append(a)
        i += 1

def read_data():
    if null_input:
        return None
    text = open(files[0], encoding="utf-8").read() if files else sys.stdin.read()
    if slurp:
        dec = json.JSONDecoder()
        items = []
        idx = 0
        n = len(text)
        while idx < n:
            while idx < n and text[idx].isspace():
                idx += 1
            if idx >= n:
                break
            val, idx = dec.raw_decode(text, idx)
            items.append(val)
        return items
    return json.loads(text) if text.strip() else None

def emit(val):
    if raw and isinstance(val, str):
        print(val)
    elif val is None:
        print("" if raw else "null")
    elif isinstance(val, bool):
        print("true" if val else "false")
    else:
        print(json.dumps(val, separators=(",", ":") if compact else None))

data = read_data()
if expr == ".":
    emit(data)
elif expr == ".full_name // empty":
    emit((data or {}).get("full_name") or "")
elif expr == ".visibility // empty":
    emit((data or {}).get("visibility") or "")
elif expr == ".target.repository // empty":
    emit(((data or {}).get("target") or {}).get("repository") or "")
elif expr == ".target.defaultBranch // empty":
    emit(((data or {}).get("target") or {}).get("defaultBranch") or "")
elif expr == ".name // empty":
    emit((data or {}).get("name") or "")
elif expr == ".version // empty":
    emit((data or {}).get("version") or "")
elif expr == ".manifestVersion":
    emit((data or {}).get("manifestVersion"))
elif expr == ".[0].number // empty":
    emit((data[0].get("number") if isinstance(data, list) and data else None) or "")
elif "index($topic | ascii_downcase) != null" in (expr or ""):
    topic = str_vars.get("topic", "").lower()
    topics = [str(t).lower() for t in ((data or {}).get("topics") or [])]
    found = topic in topics
    emit(found)
    if exit_status and not found:
        sys.exit(1)
elif expr == "{repository: $repository, owner: $owner, branch: $branch, market: $market, is_canonical: $is_canonical}":
    emit({
        "repository": str_vars["repository"],
        "owner": str_vars["owner"],
        "branch": str_vars["branch"],
        "market": str_vars["market"],
        "is_canonical": json_vars["is_canonical"],
    })
else:
    sys.stderr.write(f"jq shim unsupported expr: {expr}\\n")
    sys.exit(3)
""",
        )

    return bin_dir


def _run_bash_step(script: str, env: dict, cwd: Path, bin_dir: Path | None = None) -> subprocess.CompletedProcess:
    full_env = os.environ.copy()
    full_env.update(env)
    if bin_dir is not None:
        full_env["PATH"] = str(bin_dir) + os.pathsep + full_env.get("PATH", "")
    # Pass via stdin to avoid Windows argument re-quoting issues.
    return subprocess.run(
        [BASH],
        input=script,
        text=True,
        encoding="utf-8",
        capture_output=True,
        env=full_env,
        cwd=str(cwd),
        check=False,
    )


def _parse_github_output(path: Path) -> dict[str, str]:
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            out[k] = v
    return out


class AgentMarketplaceWorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = WORKFLOW.read_text(encoding="utf-8")
        cls.workflow = yaml.safe_load(cls.text)
        cls.jobs = cls.workflow["jobs"]
        cls.events = cls.workflow.get("on", cls.workflow.get(True))
        cls.wf_env = cls.workflow["env"]

    def _step(self, job_id: str, name: str) -> dict:
        return next(s for s in self.jobs[job_id]["steps"] if s.get("name") == name)

    def _base_repos(self) -> dict:
        return {
            "skylinecommunications/agent-marketplace-internal": {
                "full_name": "SkylineCommunications/agent-marketplace-internal",
                "visibility": "private",
                "topics": [],
            },
            "skylinecommunications/agent-marketplace": {
                "full_name": "SkylineCommunications/agent-marketplace",
                "visibility": "public",
                "topics": [],
            },
            "skylinecommunications/team-marketplace": {
                "full_name": "SkylineCommunications/team-marketplace",
                "visibility": "private",
                "topics": ["agent-marketplace"],
            },
            "skylinecommunicationscore/core-marketplace": {
                "full_name": "SkylineCommunicationsCore/core-marketplace",
                "visibility": "internal",
                "topics": [],
                "files": {".claude-plugin/marketplace.json": ["release/v1", "main"]},
            },
        }

    def test_workflow_structure_and_conventions(self):
        # guard-trigger is first step
        first_step = self.jobs["validate_trigger"]["steps"][0]
        self.assertEqual(
            first_step["uses"].split("@", 1)[0],
            ACTION_PREFIX + "guard-trigger",
        )

        # Managed org list stays in sync with is-skyline-managed-org/managed-orgs.txt
        managed_orgs = [
            line.strip()
            for line in MANAGED_ORGS_FILE.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.strip().startswith("#")
        ]
        self.assertEqual(self.wf_env["ALLOWED_MARKETPLACE_OWNERS"].split(), managed_orgs)

        # Updater regex compatibility
        self.assertRegex(
            self.text,
            r"(?m)^  VERSION_AGENT_MARKETPLACE_PUBLISHER: '(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)'\r?$",
        )

        # Unified matrix PR job replaces hardcoded internal/external jobs
        self.assertIn("pr_marketplace", self.jobs)
        self.assertNotIn("pr_internal_marketplace", self.jobs)
        self.assertNotIn("pr_external_marketplace", self.jobs)
        self.assertIn("pr_skyline_ai", self.jobs)
        self.assertEqual(
            self.jobs["pr_skyline_ai"]["if"],
            "needs.build_and_validate.outputs.should_publish == 'true' && needs.build_and_validate.outputs.mode == 'plugin'",
        )

        # No ${{ ... }} interpolation inside any run: script body
        for job_id, job in self.jobs.items():
            for step in job["steps"]:
                if "run" in step:
                    with self.subTest(job=job_id, step=step.get("name")):
                        self.assertEqual(step.get("shell"), "bash")
                        self.assertIsNone(re.search(r"\$\{\{", step["run"]))

        # pr_marketplace checks target owner via is-skyline-managed-org composite action
        owner_step = self._step("pr_marketplace", "Check target marketplace owner")
        self.assertEqual(
            owner_step["uses"].split("@", 1)[0],
            ACTION_PREFIX + "is-skyline-managed-org",
        )

    def test_gate_pat_loading_rules(self):
        self.assertIsNotNone(BASH, "bash is required")
        script = self._step("build_and_validate", "Resolve publication trust")["run"]
        cases = [
            # (name, extra_env, expected_rc, expected_publish, expected_pat)
            (
                "plugin PR validation never loads PAT",
                {"EVENT_NAME": "pull_request", "GIT_REF": "refs/pull/1/merge", "MANIFEST_REL": ""},
                0,
                "false",
                "false",
            ),
            (
                "multi-plugin PR validation never loads PAT",
                {"EVENT_NAME": "pull_request", "GIT_REF": "refs/pull/1/merge", "MANIFEST_REL": "publication.json"},
                0,
                "false",
                "false",
            ),
            (
                "multi-plugin push on default branch (non-Skyline-AI) loads PAT",
                {"EVENT_NAME": "push", "GIT_REF": "refs/heads/main", "MANIFEST_REL": "publication.json"},
                0,
                "false",
                "true",
            ),
            (
                "multi-plugin push on feature branch does not load PAT",
                {"EVENT_NAME": "push", "GIT_REF": "refs/heads/feat", "MANIFEST_REL": "publication.json"},
                0,
                "false",
                "false",
            ),
            (
                "plugin release published loads PAT",
                {"EVENT_NAME": "release", "EVENT_ACTION": "published", "MANIFEST_REL": ""},
                0,
                "true",
                "true",
            ),
            (
                "non-oidc release published does not load PAT",
                {"EVENT_NAME": "release", "EVENT_ACTION": "published", "USE_OIDC": "false", "MANIFEST_REL": ""},
                0,
                "true",
                "false",
            ),
            (
                "unmanaged org release published does not load PAT",
                {"EVENT_NAME": "release", "EVENT_ACTION": "published", "IS_SKYLINE_MANAGED": "false", "MANIFEST_REL": ""},
                0,
                "true",
                "false",
            ),
            (
                "dispatch confirm publish from non-default branch fails",
                {"EVENT_NAME": "workflow_dispatch", "CONFIRM_INPUT": "publish", "GIT_REF": "refs/heads/other"},
                1,
                None,
                None,
            ),
        ]
        for name, extra, rc, pub, pat in cases:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                tmp_path = Path(tmp)
                out_file = tmp_path / "out"
                out_file.touch()
                env = {
                    "EVENT_NAME": "push",
                    "EVENT_ACTION": "",
                    "GIT_REF": "refs/heads/main",
                    "DEFAULT_BRANCH": "main",
                    "USE_OIDC": "true",
                    "IS_SKYLINE_MANAGED": "true",
                    "MANIFEST_REL": "",
                    "VERSION_OVERRIDE": "",
                    "DRY_RUN": "false",
                    "CONFIRM_INPUT": "",
                    "GITHUB_OUTPUT": str(out_file),
                }
                env.update(extra)
                res = _run_bash_step(script, env, tmp_path)
                self.assertEqual(res.returncode, rc, f"{name}: {res.stdout}\n{res.stderr}")
                if rc == 0:
                    parsed = _parse_github_output(out_file)
                    self.assertEqual(parsed["should_publish"], pub)
                    self.assertEqual(parsed["load_publisher_pat"], pat)

    def _run_stage(
        self,
        *,
        marketplaces: str = "internal",
        should_publish: str = "true",
        manifest_rel: str = "",
        manifest_data: dict | None = None,
        caller_repo: str = "SkylineCommunications/my-plugin",
        repos: dict | None = None,
        include_in_all: str = "false",
    ) -> tuple[subprocess.CompletedProcess, dict[str, str], list[list[str]]]:
        self.assertIsNotNone(BASH, "bash is required")
        script = self._step("build_and_validate", "Validate or stage packages")["run"]
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            bin_dir = _make_stub_bin(tmp_path)
            ws = tmp_path / "ws"
            src = ws / "source-repo"
            src.mkdir(parents=True)
            subprocess.run(["git", "init", "-q"], cwd=str(src), check=True)
            subprocess.run(["git", "config", "user.email", "t@example.com"], cwd=str(src), check=True)
            subprocess.run(["git", "config", "user.name", "t"], cwd=str(src), check=True)
            (src / "plugin.json").write_text(
                json.dumps({"name": "my-plugin", "version": "1.0.0"}), encoding="utf-8"
            )
            if manifest_rel and manifest_data is not None:
                manifest_file = src / manifest_rel
                manifest_file.parent.mkdir(parents=True, exist_ok=True)
                manifest_file.write_text(json.dumps(manifest_data), encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=str(src), check=True)
            subprocess.run(["git", "commit", "-q", "-m", "init"], cwd=str(src), check=True)

            out_file = tmp_path / "gh_output"
            out_file.touch()
            summary_file = tmp_path / "summary"
            summary_file.touch()
            runner_temp = tmp_path / "runner_temp"
            runner_temp.mkdir()
            pub_log = tmp_path / "pub.log"

            env = {
                **self.wf_env,
                "GH_TOKEN": "fake-token",
                "EVENT_NAME": "release" if should_publish == "true" else "pull_request",
                "CALLER_REPO": caller_repo,
                "REF_NAME": "v1.0.0",
                "MANIFEST_REL": manifest_rel,
                "EXT_REL": "",
                "PLUGINS_INPUT": "all",
                "MARKETPLACES": marketplaces,
                "INCLUDE_IN_ALL": include_in_all,
                "VERSION_OVERRIDE": "",
                "SHOULD_PUBLISH": should_publish,
                "GITHUB_WORKSPACE": str(ws),
                "RUNNER_TEMP": str(runner_temp),
                "GITHUB_OUTPUT": str(out_file),
                "GITHUB_STEP_SUMMARY": str(summary_file),
                "FAKE_GH_REPOS_JSON": json.dumps(self._base_repos() if repos is None else repos),
                "FAKE_PUBLISH_LOG": str(pub_log),
            }
            res = _run_bash_step(script, env, tmp_path, bin_dir=bin_dir)
            parsed = _parse_github_output(out_file)
            calls = (
                [json.loads(line) for line in pub_log.read_text(encoding="utf-8").splitlines() if line]
                if pub_log.exists()
                else []
            )
            return res, parsed, calls

    def test_stage_custom_and_alias_targets(self):
        res, out, _ = self._run_stage(
            marketplaces="internal, skylinecommunications/team-marketplace, SkylineCommunicationsCore/core-marketplace@release/v1, external"
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        targets = json.loads(out["targets_json"])
        self.assertEqual(
            targets,
            [
                {
                    "repository": "SkylineCommunications/agent-marketplace-internal",
                    "owner": "SkylineCommunications",
                    "branch": "main",
                    "market": "internal",
                    "is_canonical": True,
                },
                {
                    "repository": "SkylineCommunications/team-marketplace",
                    "owner": "SkylineCommunications",
                    "branch": "main",
                    "market": "internal",
                    "is_canonical": False,
                },
                {
                    "repository": "SkylineCommunicationsCore/core-marketplace",
                    "owner": "SkylineCommunicationsCore",
                    "branch": "release/v1",
                    "market": "internal",
                    "is_canonical": False,
                },
                {
                    "repository": "SkylineCommunications/agent-marketplace",
                    "owner": "SkylineCommunications",
                    "branch": "main",
                    "market": "external",
                    "is_canonical": True,
                },
            ],
        )
        self.assertEqual(out["upload_internal_artifact"], "true")
        self.assertEqual(out["upload_external_artifact"], "true")

    def test_stage_deduplicates_alias_and_explicit_canonical(self):
        res, out, _ = self._run_stage(
            marketplaces="internal, skylinecommunications/agent-marketplace-internal"
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        targets = json.loads(out["targets_json"])
        self.assertEqual(len(targets), 1)
        self.assertEqual(targets[0]["repository"], "SkylineCommunications/agent-marketplace-internal")

    def test_stage_none_sets_empty_targets(self):
        res, out, _ = self._run_stage(marketplaces="none", should_publish="false")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertEqual(json.loads(out["targets_json"]), [])

    def test_stage_rejects_invalid_marketplace_specs(self):
        bad_specs = [
            "none,internal",
            "internal,",
            "internal, ,external",
            "SkylineCommunications/team-marketplace@main,skylinecommunications/team-marketplace@dev",
            "OtherOrg/team-marketplace",
            "SkylineCommunications/team@a@b",
            "https://github.com/SkylineCommunications/team-marketplace",
            "SkylineCommunications/team-marketplace@bad..branch",
            "SkylineCommunications/team-marketplace@-bad",
            "SkylineCommunications/team-marketplace@bad.lock",
        ]
        for spec in bad_specs:
            with self.subTest(spec=spec):
                res, _, _ = self._run_stage(marketplaces=spec)
                self.assertNotEqual(res.returncode, 0, f"Expected failure for {spec}: {res.stdout}")

    def test_stage_rejects_public_non_canonical_even_on_validation(self):
        repos = self._base_repos()
        repos["skylinecommunications/public-team"] = {
            "full_name": "SkylineCommunications/public-team",
            "visibility": "public",
            "topics": ["agent-marketplace"],
        }
        for should_publish in ("true", "false"):
            with self.subTest(should_publish=should_publish):
                res, _, _ = self._run_stage(
                    marketplaces="SkylineCommunications/public-team",
                    should_publish=should_publish,
                    repos=repos,
                )
                self.assertNotEqual(res.returncode, 0)
                self.assertIn("Public marketplace rejected", res.stdout + res.stderr)

    def test_stage_rejects_missing_marker_strict_and_warns_non_strict(self):
        repos = self._base_repos()
        repos["skylinecommunications/unmarked-repo"] = {
            "full_name": "SkylineCommunications/unmarked-repo",
            "visibility": "private",
            "topics": [],
            "files": {},
        }
        strict_res, _, _ = self._run_stage(
            marketplaces="SkylineCommunications/unmarked-repo",
            should_publish="true",
            repos=repos,
        )
        self.assertNotEqual(strict_res.returncode, 0)
        self.assertIn("Marketplace marker missing", strict_res.stdout)

        soft_res, _, _ = self._run_stage(
            marketplaces="SkylineCommunications/unmarked-repo",
            should_publish="false",
            repos=repos,
        )
        self.assertEqual(soft_res.returncode, 0, soft_res.stdout + soft_res.stderr)
        self.assertIn("::warning title=Marketplace marker missing::", soft_res.stdout)

    def test_stage_api_failure_fails_closed_on_publish_and_warns_on_pr(self):
        repos = {}
        strict_res, _, _ = self._run_stage(
            marketplaces="SkylineCommunications/team-marketplace",
            should_publish="true",
            repos=repos,
        )
        self.assertNotEqual(strict_res.returncode, 0)
        self.assertIn("Marketplace verification failed", strict_res.stdout)

        soft_res, _, _ = self._run_stage(
            marketplaces="SkylineCommunications/team-marketplace",
            should_publish="false",
            repos=repos,
        )
        self.assertEqual(soft_res.returncode, 0, soft_res.stdout + soft_res.stderr)
        self.assertIn("Marketplace verification deferred", soft_res.stdout)

    def test_stage_multi_plugin_allows_non_skyline_ai_team_marketplace(self):
        res, out, calls = self._run_stage(
            manifest_rel="publication.json",
            manifest_data={
                "target": {
                    "repository": "SkylineCommunicationsCore/core-marketplace",
                    "defaultBranch": "release/v1",
                }
            },
            caller_repo="SkylineCommunicationsCore/team-agents",
            should_publish="true",
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertEqual(out["mode"], "marketplace")
        self.assertEqual(out["upload_internal_artifact"], "true")
        self.assertEqual(out["upload_external_artifact"], "false")
        targets = json.loads(out["targets_json"])
        self.assertEqual(
            targets,
            [
                {
                    "repository": "SkylineCommunicationsCore/core-marketplace",
                    "owner": "SkylineCommunicationsCore",
                    "branch": "release/v1",
                    "market": "internal",
                    "is_canonical": False,
                }
            ],
        )
        self.assertTrue(any(c and c[0] == "build-marketplace" for c in calls))

    def test_stage_multi_plugin_rejects_public_team_marketplace(self):
        repos = self._base_repos()
        repos["skylinecommunications/public-team"] = {
            "full_name": "SkylineCommunications/public-team",
            "visibility": "public",
            "topics": ["agent-marketplace"],
        }
        res, _, _ = self._run_stage(
            manifest_rel="publication.json",
            manifest_data={
                "target": {
                    "repository": "SkylineCommunications/public-team",
                    "defaultBranch": "main",
                }
            },
            caller_repo="SkylineCommunications/team-agents",
            should_publish="true",
            repos=repos,
        )
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("Public marketplace rejected", res.stdout)

    def test_pr_marketplace_policy_guard(self):
        self.assertIsNotNone(BASH, "bash is required")
        script = self._step("pr_marketplace", "Verify target marketplace policy")["run"]
        repos = self._base_repos()
        repos["skylinecommunications/public-team"] = {
            "full_name": "SkylineCommunications/public-team",
            "visibility": "public",
            "topics": ["agent-marketplace"],
        }
        repos["skylinecommunications/renamed-team"] = {
            "full_name": "SkylineCommunications/different-name",
            "visibility": "private",
            "topics": ["agent-marketplace"],
        }
        repos["skylinecommunications/unmarked-team"] = {
            "full_name": "SkylineCommunications/unmarked-team",
            "visibility": "private",
            "topics": [],
        }

        cases = [
            ("private team with topic ok", "SkylineCommunications/team-marketplace", "main", "internal", "true", "tok", 0),
            ("internal team with manifest ok", "SkylineCommunicationsCore/core-marketplace", "release/v1", "internal", "true", "tok", 0),
            ("canonical external public ok", "SkylineCommunications/agent-marketplace", "main", "external", "true", "tok", 0),
            ("non-canonical external profile rejected", "SkylineCommunications/team-marketplace", "main", "external", "true", "tok", 1),
            ("public team rejected", "SkylineCommunications/public-team", "main", "internal", "true", "tok", 1),
            ("redirected repo rejected", "SkylineCommunications/renamed-team", "main", "internal", "true", "tok", 1),
            ("unmarked team rejected", "SkylineCommunications/unmarked-team", "main", "internal", "true", "tok", 1),
            ("unmanaged owner rejected", "SkylineCommunications/team-marketplace", "main", "internal", "false", "tok", 1),
            ("missing token rejected", "SkylineCommunications/team-marketplace", "main", "internal", "true", "", 1),
        ]
        for name, repo, branch, market, managed, tok, expected_rc in cases:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                tmp_path = Path(tmp)
                bin_dir = _make_stub_bin(tmp_path)
                rt = tmp_path / "rt"
                rt.mkdir()
                env = {
                    **self.wf_env,
                    "GH_TOKEN": tok,
                    "TARGET_REPO": repo,
                    "TARGET_BRANCH": branch,
                    "TARGET_MARKET": market,
                    "IS_OWNER_MANAGED": managed,
                    "RUNNER_TEMP": str(rt),
                    "FAKE_GH_REPOS_JSON": json.dumps(repos),
                }
                res = _run_bash_step(script, env, tmp_path, bin_dir=bin_dir)
                self.assertEqual(res.returncode, expected_rc, f"{name}: {res.stdout}\n{res.stderr}")


    def test_pr_marketplace_multi_plugin_branch_and_title(self):
        self.assertIsNotNone(BASH, "bash is required")
        script = self._step("pr_marketplace", "Apply surgical update & open/update PR on target marketplace")["run"]
        for caller_repo, expected_branch, expected_title_part in (
            ("SkylineCommunications/Skyline-AI", "publish/skyline-ai-all", "Release Skyline-AI plugins (all)"),
            ("SkylineCommunicationsCore/My_Team.Agents", "publish/my-team-agents-all", "Release My_Team.Agents plugins (all)"),
        ):
            with self.subTest(caller_repo=caller_repo), tempfile.TemporaryDirectory() as tmp:
                tmp_path = Path(tmp)
                bin_dir = _make_stub_bin(tmp_path)
                ws = tmp_path / "ws"
                mp = ws / "marketplace"
                origin = tmp_path / "origin.git"
                mp.mkdir(parents=True)
                subprocess.run(["git", "init", "--bare", "-q", str(origin)], check=True)
                subprocess.run(["git", "init", "-q", "-b", "main"], cwd=str(mp), check=True)
                subprocess.run(["git", "config", "user.email", "t@example.com"], cwd=str(mp), check=True)
                subprocess.run(["git", "config", "user.name", "t"], cwd=str(mp), check=True)
                subprocess.run(["git", "remote", "add", "origin", str(origin)], cwd=str(mp), check=True)
                (mp / "README.md").write_text("init\n", encoding="utf-8")
                subprocess.run(["git", "add", "."], cwd=str(mp), check=True)
                subprocess.run(["git", "commit", "-q", "-m", "init"], cwd=str(mp), check=True)
                subprocess.run(["git", "push", "-q", "-u", "origin", "main"], cwd=str(mp), check=True)
                gh_log = tmp_path / "gh.log"
                rt = tmp_path / "rt"
                rt.mkdir()
                env = {
                    **self.wf_env,
                    "GH_TOKEN": "tok",
                    "TARGET_REPO": "SkylineCommunications/team-marketplace",
                    "TARGET_BRANCH": "main",
                    "TARGET_MARKET": "internal",
                    "MODE": "marketplace",
                    "PLUGIN_ID": "",
                    "VERSION": "2.0.0",
                    "COMMIT_SHA": "abcdef1234567890",
                    "RELEASE_REF": "v2.0.0",
                    "PLUGINS_INPUT": "all",
                    "VERSION_OVERRIDE": "",
                    "DESCRIPTION_NOTES": "",
                    "CALLER_REPO": caller_repo,
                    "GITHUB_WORKSPACE": str(ws),
                    "RUNNER_TEMP": str(rt),
                    "FAKE_GH_REPOS_JSON": json.dumps(self._base_repos()),
                    "FAKE_GH_LOG": str(gh_log),
                }
                res = _run_bash_step(script, env, tmp_path, bin_dir=bin_dir)
                self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
                branches = subprocess.run(
                    ["git", f"--git-dir={origin}", "for-each-ref", "--format=%(refname:short)", "refs/heads"],
                    text=True,
                    capture_output=True,
                    check=True,
                ).stdout.splitlines()
                self.assertIn(expected_branch, branches)
                gh_calls = [json.loads(line) for line in gh_log.read_text(encoding="utf-8").splitlines()]
                create_call = next(c for c in gh_calls if c[:2] == ["pr", "create"])
                self.assertIn(expected_title_part, create_call[create_call.index("--title") + 1])


if __name__ == "__main__":
    unittest.main()
