#!/usr/bin/env python3
"""Upgrade compiled GitHub Agentic Workflows to the latest stable gh-aw release."""

from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import os
import platform
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence


GH_AW_REPOSITORY = "github/gh-aw"
LOCK_GLOB = "*.lock.yml"
WORKFLOWS_DIR = Path(".github/workflows")
ACTIONS_LOCK = Path(".github/aw/actions-lock.json")
METADATA_PREFIX = "# gh-aw-metadata: "
MANIFEST_PREFIX = "# gh-aw-manifest: "
VERSION_PATTERN = re.compile(r"v(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)")
PERMISSION_LEVELS = {"none": 0, "read": 1, "write": 2}

# Only gh-aw-managed workflow files are proposed. `gh aw upgrade` also creates
# optional authoring aids (agents, skills, Copilot setup steps); they are
# discarded before the final compile because the compiler records them in the lock.
ALLOWED_PATHS = (
    ".github/workflows/*.md",
    ".github/workflows/*.lock.yml",
    ".github/aw/*",
    ".github/dependabot.yml",
)

RELEASE_ASSETS = {
    ("linux", "x86_64"): "linux-amd64",
    ("linux", "amd64"): "linux-amd64",
    ("linux", "aarch64"): "linux-arm64",
    ("linux", "arm64"): "linux-arm64",
    ("darwin", "x86_64"): "darwin-amd64",
    ("darwin", "arm64"): "darwin-arm64",
    ("windows", "amd64"): "windows-amd64.exe",
    ("windows", "x86_64"): "windows-amd64.exe",
    ("windows", "arm64"): "windows-arm64.exe",
}


class UpgradeError(RuntimeError):
    """Raised when an agentic workflow upgrade cannot be completed or validated."""


@dataclass(frozen=True)
class UpgradeResult:
    stale_actions: tuple[str, ...]
    discarded_paths: tuple[str, ...]


def run(command: Sequence[str], cwd: Path, *, capture: bool = False) -> str:
    try:
        completed = subprocess.run(
            list(command),
            cwd=cwd,
            check=False,
            text=True,
            encoding="utf-8",
            stdout=subprocess.PIPE if capture else None,
            stderr=subprocess.PIPE if capture else None,
        )
    except OSError as error:
        raise UpgradeError(f"Failed to run {command[0]}: {error}") from error
    if completed.returncode != 0:
        details = (completed.stderr or "").strip() if capture else ""
        suffix = f": {details}" if details else ""
        raise UpgradeError(f"`{' '.join(command)}` exited with {completed.returncode}{suffix}")
    return completed.stdout if capture else ""


def parse_version(value: str) -> tuple[int, int, int]:
    match = VERSION_PATTERN.fullmatch(value)
    if not match:
        raise UpgradeError(f"Invalid gh-aw version: {value!r}")
    return tuple(int(part) for part in match.groups())


def read_header(lock_path: Path, line_number: int, prefix: str) -> dict:
    with lock_path.open("r", encoding="utf-8") as lock:
        lines = [lock.readline() for _ in range(line_number)]
    line = lines[-1].rstrip("\r\n")
    if not line.startswith(prefix):
        raise UpgradeError(f"{lock_path.name}: missing '{prefix.strip()}' header on line {line_number}")
    try:
        header = json.loads(line[len(prefix):])
    except ValueError as error:
        raise UpgradeError(f"{lock_path.name}: invalid header on line {line_number}: {error}") from error
    if not isinstance(header, dict):
        raise UpgradeError(f"{lock_path.name}: header on line {line_number} is not an object")
    return header


def lock_files(repo_root: Path) -> list[Path]:
    return sorted((repo_root / WORKFLOWS_DIR).glob(LOCK_GLOB))


def current_compiler_version(repo_root: Path) -> str | None:
    versions = set()
    for lock_path in lock_files(repo_root):
        version = read_header(lock_path, 1, METADATA_PREFIX).get("compiler_version")
        if not isinstance(version, str):
            raise UpgradeError(f"{lock_path.name}: compiler_version is missing")
        parse_version(version)
        versions.add(version)
    if len(versions) > 1:
        raise UpgradeError(f"Lock files were compiled with different gh-aw versions: {sorted(versions)}")
    return next(iter(versions), None)


def select_target_version(current: str, latest: str) -> str:
    """Never downgrade a lock that was deliberately compiled with a newer release."""
    return latest if parse_version(latest) > parse_version(current) else current


def fetch_latest_release(repo_root: Path) -> str:
    # The latest-release endpoint excludes drafts and prereleases.
    tag = run(
        ["gh", "api", f"repos/{GH_AW_REPOSITORY}/releases/latest", "--jq", ".tag_name"],
        repo_root,
        capture=True,
    ).strip()
    parse_version(tag)
    return tag


def release_asset_name(system: str | None = None, machine: str | None = None) -> str:
    key = ((system or platform.system()).lower(), (machine or platform.machine()).lower())
    try:
        return RELEASE_ASSETS[key]
    except KeyError as error:
        raise UpgradeError(f"No gh-aw release asset for platform {key}") from error


def verify_checksum(asset_path: Path, checksums: str, asset_name: str) -> None:
    expected = [
        match.group(1)
        for match in re.finditer(r"(?m)^([0-9a-f]{64})  (\S+)\r?$", checksums)
        if match.group(2) == asset_name
    ]
    if len(expected) != 1:
        raise UpgradeError(f"Expected one checksum for {asset_name}, found {len(expected)}")
    actual = hashlib.sha256(asset_path.read_bytes()).hexdigest()
    if actual != expected[0]:
        raise UpgradeError(f"Checksum mismatch for {asset_name}")


def download_cli(version: str, tool_dir: Path, repo_root: Path) -> Path:
    asset = release_asset_name()
    run(
        [
            "gh", "release", "download", version, "--repo", GH_AW_REPOSITORY,
            "--pattern", asset, "--pattern", "checksums.txt", "--dir", str(tool_dir), "--clobber",
        ],
        repo_root,
    )
    cli = tool_dir / asset
    verify_checksum(cli, (tool_dir / "checksums.txt").read_text(encoding="utf-8"), asset)
    cli.chmod(cli.stat().st_mode | 0o111)
    return cli


def git_status(repo_root: Path) -> list[tuple[str, str]]:
    output = run(
        ["git", "status", "--porcelain=v1", "-z", "--untracked-files=all"], repo_root, capture=True
    )
    entries = output.split("\0")
    changes = []
    index = 0
    while index < len(entries) and entries[index]:
        status, path = entries[index][:2], entries[index][3:]
        changes.append((status, path))
        # Renames and copies are followed by their original path.
        index += 2 if status[0] in "RC" else 1
    return changes


def is_allowed(path: str) -> bool:
    return any(fnmatch.fnmatchcase(path, pattern) for pattern in ALLOWED_PATHS)


def ensure_clean_worktree(repo_root: Path) -> None:
    if git_status(repo_root):
        raise UpgradeError("The working tree must be clean before upgrading agentic workflows")


def discard_disallowed(repo_root: Path) -> list[str]:
    discarded = []
    for status, path in git_status(repo_root):
        if is_allowed(path):
            continue
        if status == "??":
            target = repo_root / path
            target.unlink()
            parent = target.parent
            while parent != repo_root and not any(parent.iterdir()):
                parent.rmdir()
                parent = parent.parent
        else:
            run(["git", "restore", "--source=HEAD", "--staged", "--worktree", "--", path], repo_root)
        discarded.append(path)
    return discarded


def composite_pins(repo_root: Path, repository: str) -> dict[str, str]:
    """Return pinned commit SHAs of this repository's composite actions, keyed by action path."""
    path = repo_root / ACTIONS_LOCK
    if not path.exists():
        return {}
    try:
        entries = json.loads(path.read_text(encoding="utf-8")).get("entries", {})
    except (ValueError, AttributeError) as error:
        raise UpgradeError(f"{ACTIONS_LOCK} is malformed: {error}") from error
    prefix = f"{repository}/"
    pins = {}
    for entry in entries.values():
        repo = entry.get("repo", "") if isinstance(entry, dict) else ""
        if repo.startswith(f"{prefix}.github/actions/"):
            sha = entry.get("sha")
            if not isinstance(sha, str) or not re.fullmatch(r"[0-9a-f]{40}", sha):
                raise UpgradeError(f"{ACTIONS_LOCK}: invalid SHA for {repo}")
            pins[repo[len(prefix):]] = sha
    return pins


def tree_id(repo_root: Path, revision: str, path: str) -> str | None:
    completed = subprocess.run(
        ["git", "rev-parse", "--verify", "--quiet", f"{revision}:{path}"],
        cwd=repo_root,
        check=False,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    )
    return completed.stdout.strip() if completed.returncode == 0 else None


def stale_composite_actions(repo_root: Path, pins: dict[str, str]) -> list[str]:
    """Return pinned actions whose folder differs between the pinned commit and HEAD."""
    stale = []
    for action_path, sha in sorted(pins.items()):
        current = tree_id(repo_root, "HEAD", action_path)
        if current is None:
            raise UpgradeError(f"{action_path} is pinned but no longer exists")
        if tree_id(repo_root, sha, action_path) != current:
            stale.append(action_path)
    return stale


def snapshot(repo_root: Path) -> dict[str, tuple[str, str | None]]:
    state = {}
    for status, path in git_status(repo_root):
        file_path = repo_root / path
        digest = hashlib.sha256(file_path.read_bytes()).hexdigest() if file_path.is_file() else None
        state[path] = (status, digest)
    return state


def upgrade_repository(repo_root: Path, cli: Sequence[str], repository: str) -> UpgradeResult:
    run([*cli, "upgrade", "--no-skill", "--no-mcp"], repo_root)
    discarded = discard_disallowed(repo_root)

    pins = composite_pins(repo_root, repository)
    stale = stale_composite_actions(repo_root, pins)
    compile_command = [*cli, "compile", "--strict", "--no-check-update"]
    run(compile_command + (["--force-refresh-action-pins"] if stale else []), repo_root)

    unexpected = [path for _, path in git_status(repo_root) if not is_allowed(path)]
    if unexpected:
        raise UpgradeError(f"Compilation changed files outside the agentic workflow paths: {unexpected}")
    refreshed = composite_pins(repo_root, repository)
    unrefreshed = [path for path in stale if refreshed.get(path) == pins[path]]
    if unrefreshed:
        raise UpgradeError(f"Composite action pins were not refreshed: {unrefreshed}")

    before = snapshot(repo_root)
    run(compile_command, repo_root)
    if snapshot(repo_root) != before:
        raise UpgradeError("Recompiling the upgraded workflows is not reproducible")
    return UpgradeResult(tuple(stale), tuple(discarded))


def required_permissions(lock_path: Path) -> dict[str, str]:
    """Return the highest job-level permission per scope; callers must grant at least these."""
    lines = lock_path.read_text(encoding="utf-8").splitlines()
    try:
        start = lines.index("jobs:")
    except ValueError:
        return {}
    permissions: dict[str, str] = {}
    for index in range(start + 1, len(lines)):
        if not re.fullmatch(r"    permissions:\s*(?:#.*)?", lines[index]):
            continue
        for line in lines[index + 1:]:
            match = re.fullmatch(r"      ([a-z-]+): (read|write|none)\s*(?:#.*)?", line)
            if not match:
                break
            scope, level = match.groups()
            if PERMISSION_LEVELS[level] > PERMISSION_LEVELS[permissions.get(scope, "none")]:
                permissions[scope] = level
    return permissions


def permission_increases(before: dict, after: dict) -> list[str]:
    increases = []
    for scope, levels in sorted(after["permissions"].items()):
        new = max(levels, key=PERMISSION_LEVELS.__getitem__)
        old = max(before["permissions"].get(scope, {"none"}), key=PERMISSION_LEVELS.__getitem__)
        if PERMISSION_LEVELS[new] > PERMISSION_LEVELS[old]:
            increases.append(f"{scope}: {new}")
    return increases


def capture_inventory(repo_root: Path) -> dict[str, dict[str, set[str]]]:
    inventory: dict[str, dict[str, set[str]]] = {
        "compiler": {}, "engines": {}, "permissions": {}, "actions": {}, "containers": {},
    }

    def add(section: str, key: str, value: str) -> None:
        inventory[section].setdefault(key, set()).add(value)

    for lock_path in lock_files(repo_root):
        metadata = read_header(lock_path, 1, METADATA_PREFIX)
        manifest = read_header(lock_path, 2, MANIFEST_PREFIX)
        add("compiler", "gh-aw", str(metadata.get("compiler_version")))
        for engine, version in (metadata.get("engine_versions") or {}).items():
            add("engines", engine, str(version))
        for scope, level in required_permissions(lock_path).items():
            add("permissions", scope, level)
        for action in manifest.get("actions") or []:
            if isinstance(action, dict) and isinstance(action.get("repo"), str):
                add("actions", action["repo"], f"{action.get('version')} ({str(action.get('sha', ''))[:7]})")
        for container in manifest.get("containers") or []:
            described = describe_container(container)
            if described:
                add("containers", *described)
    return inventory


def describe_container(container: object) -> tuple[str, str] | None:
    """Return (image name, "tag (digest)") for old and new gh-aw manifest container formats."""
    if not isinstance(container, dict) or not isinstance(container.get("image"), str):
        return None
    reference, _, inline_digest = container["image"].partition("@")
    name, separator, tag = reference.rpartition(":")
    if not separator or "/" in tag:
        name, tag = reference, ""
    digest = str(container.get("digest") or inline_digest).removeprefix("sha256:")[:12]
    return name, f"{tag or 'untagged'} ({digest or 'unpinned'})"


def summary_rows(before: dict, after: dict) -> list[tuple[str, str, str]]:
    labels = {
        "compiler": "Compiler", "engines": "Engine", "permissions": "Permission",
        "actions": "Action", "containers": "Container",
    }
    rows = []
    for section, label in labels.items():
        for key in sorted(set(before[section]) | set(after[section])):
            old = ", ".join(sorted(before[section].get(key, ()))) or "none"
            new = ", ".join(sorted(after[section].get(key, ()))) or "none"
            if old != new:
                rows.append((f"{label}: `{key}`", old, new))
    return rows


def render_summary(
    current: str,
    target: str,
    rows: list[tuple[str, str, str]],
    result: UpgradeResult | None,
    increases: Sequence[str] = (),
) -> str:
    lines = ["## Agentic workflow upgrade", ""]
    if target == current:
        lines.append(f"The compiled workflows already use the latest stable gh-aw release (`{current}`).")
    else:
        lines.append(f"Upgrades the compiled workflows from gh-aw `{current}` to `{target}`.")
    if increases:
        lines += [
            "",
            "> [!WARNING]",
            "> The compiled jobs now request more permissions. Every caller, including callers in other",
            "> repositories, must grant them before this PR is merged, or its runs fail at startup:",
            ">",
        ]
        lines += [f"> - `{increase}`" for increase in increases]
    if result and result.stale_actions:
        lines += ["", "Composite action pins were refreshed because these actions changed since they were pinned:"]
        lines += [f"- `{path}`" for path in result.stale_actions]
    if rows:
        lines += ["", "| Component | Current | Proposed |", "| --- | --- | --- |"]
        lines += [f"| {name} | {old} | {new} |" for name, old, new in rows]
    elif result:
        lines += ["", "No dependency pins changed."]
    if result and result.discarded_paths:
        lines += ["", "Discarded optional files created by `gh aw upgrade`:"]
        lines += [f"- `{path}`" for path in result.discarded_paths]
    return "\n".join(lines) + "\n"


def render_pr_body(summary: str) -> str:
    return (
        "This PR was created automatically by the **Upgrade agentic workflows** workflow.\n\n"
        + summary
        + "\nThe lock files were regenerated with `gh aw upgrade` and `gh aw compile --strict`; "
        "do not edit them by hand. `Test agentic workflows.yml` recompiles them with the recorded "
        "compiler and previews the OKF source sync end to end before merge.\n"
    )


def append_github_output(path: Path, values: dict[str, str]) -> None:
    with path.open("a", encoding="utf-8", newline="\n") as output:
        for key, value in values.items():
            output.write(f"{key}={value}\n")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=Path.cwd())
    parser.add_argument("--repository", default=os.environ.get("GITHUB_REPOSITORY"))
    parser.add_argument("--github-output", type=Path)
    parser.add_argument("--step-summary", type=Path)
    parser.add_argument("--pr-body", type=Path)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    repo_root = args.repo_root.resolve()
    try:
        if not args.repository or not re.fullmatch(r"[\w.-]+/[\w.-]+", args.repository):
            raise UpgradeError("--repository or GITHUB_REPOSITORY must be set to owner/repository")
        ensure_clean_worktree(repo_root)
        current = current_compiler_version(repo_root)
        if current is None:
            print("No compiled agentic workflows found.")
            if args.github_output:
                append_github_output(args.github_output, {"changed": "false"})
            return 0

        target = select_target_version(current, fetch_latest_release(repo_root))
        before = capture_inventory(repo_root)
        with tempfile.TemporaryDirectory() as tool_dir:
            cli = download_cli(target, Path(tool_dir), repo_root)
            result = upgrade_repository(repo_root, [str(cli)], args.repository)
        changed = bool(git_status(repo_root))
        after = capture_inventory(repo_root)
        increases = permission_increases(before, after)
        summary = render_summary(current, target, summary_rows(before, after), result, increases)

        if args.github_output:
            append_github_output(
                args.github_output,
                {"changed": str(changed).lower(), "current_version": current, "target_version": target},
            )
        if args.step_summary:
            with args.step_summary.open("a", encoding="utf-8", newline="\n") as step_summary:
                step_summary.write(summary)
        if args.pr_body and changed:
            args.pr_body.write_text(render_pr_body(summary), encoding="utf-8", newline="\n")
    except UpgradeError as error:
        print(f"::error::{error}", file=sys.stderr)
        return 1

    print(summary, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
