"""Build synthetic test commits and identify workflows affected by a source PR."""

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from collections.abc import Callable, Iterable, Iterator
from pathlib import Path, PurePosixPath


WORKFLOWS = PurePosixPath(".github/workflows")
ACTIONS = PurePosixPath(".github/actions")
ACTION_PREFIX = f"SkylineCommunications/_ReusableWorkflows/{ACTIONS}/"
ACTION_NAME = r"[A-Za-z0-9._-]+"
ACTION_PATH = re.escape(ACTION_PREFIX) + ACTION_NAME
ACTION_REF = rf"(?P<action>{ACTION_PATH})@(?P<ref>[A-Za-z0-9._/-]+)"
COMPOSITE_REF = re.compile(ACTION_REF)
LOCK_REF = re.compile(
    rf"^(?P<prefix>[ \t]*(?:-[ \t]+)?uses:[ \t]*['\"]?|#   - ){ACTION_REF}"
    r"(?=['\"]?(?:[ \t]+#|[ \t]*\r?$))",
    re.MULTILINE,
)
MANIFEST = re.compile(r"^# gh-aw-manifest: ([^\r\n]*)", re.MULTILINE)
SHA = re.compile(r"[0-9a-f]{40}", re.IGNORECASE)


def git_output(
    *args: str, stdin: bytes | None = None, env: dict[str, str] | None = None
) -> str:
    return subprocess.check_output(["git", *args], input=stdin, env=env).decode("utf-8")


def git_paths(*args: str) -> list[PurePosixPath]:
    return [PurePosixPath(path) for path in git_output(*args).split("\0") if path]


def is_workflow(path: PurePosixPath) -> bool:
    return path.parent == WORKFLOWS and path.suffix in {".yml", ".yaml"}


def is_action(path: PurePosixPath) -> bool:
    return path.parent.parent == ACTIONS and path.name == "action.yml"


def affected_workflows(base: str, head: str) -> list[str]:
    paths = git_paths("diff", "--name-only", "--no-renames", "-z", f"{base}...{head}")
    affected = {path.name for path in paths if is_workflow(path)}
    sources = {
        path.with_suffix(".lock.yml")
        for path in paths
        if path.parent == WORKFLOWS and path.suffix == ".md"
    }
    if sources:
        head_workflows = git_paths("ls-tree", "-r", "--name-only", "-z", head, "--", str(WORKFLOWS))
        affected.update(path.name for path in head_workflows if path in sources)

    action_names = {
        path.parts[2]
        for path in paths
        if path.is_relative_to(ACTIONS)
        and len(path.parts) >= 4
        and re.fullmatch(ACTION_NAME, path.parts[2])
    }
    if action_names:
        names = "|".join(re.escape(name) for name in sorted(action_names))
        matches = subprocess.run(
            [
                "git", "grep", "-l", "-z", "-E", "-e", rf"""actions/({names})([@"'[:space:]]|$)""",
                head, "--", f":(glob){WORKFLOWS}/*.yml", f":(glob){WORKFLOWS}/*.yaml",
            ],
            stdout=subprocess.PIPE,
        )
        if matches.returncode != 1:  # git grep exits 1 for no matches.
            matches.check_returncode()
        affected.update(
            PurePosixPath(match.split(":", 1)[1]).name
            for match in matches.stdout.decode("utf-8").split("\0")
            if match
        )
    for name in affected:
        if "\n" in name or "\r" in name:
            raise ValueError(f"Workflow name cannot be represented in the affected workflow list: {name!r}")
    return sorted(affected)


def repin_lockfile(path: PurePosixPath, contents: str, action_sha: str, available_actions: set[str]) -> str:
    refs = list(LOCK_REF.finditer(contents))
    uses = {(ref["action"], ref["ref"]) for ref in refs if not ref["prefix"].startswith("#")}
    manifests = list(MANIFEST.finditer(contents))
    if not manifests and not uses:
        return contents
    if len(manifests) != 1:
        raise ValueError(f"{path}: expected one gh-aw action manifest. Recompile the workflow.")
    manifest_line = manifests[0]
    try:
        manifest = json.loads(manifest_line[1])
    except json.JSONDecodeError as error:
        raise ValueError(f"{path}: invalid gh-aw manifest. Recompile the workflow.") from error
    if not isinstance(manifest, dict) or manifest.get("version") != 1:
        raise ValueError(f"{path}: unsupported gh-aw manifest version.")
    actions = manifest.get("actions", [])
    if not isinstance(actions, list) or not all(isinstance(action, dict) for action in actions):
        raise ValueError(f"{path}: invalid gh-aw manifest actions.")

    pins = set()
    for action in actions:
        name = action.get("repo")
        if not isinstance(name, str) or not name.startswith(ACTION_PREFIX):
            continue
        sha = action.get("sha")
        if not isinstance(sha, str) or not SHA.fullmatch(sha):
            raise ValueError(f"{path}: gh-aw manifest has no immutable SHA for {name}.")
        if name not in available_actions:
            raise ValueError(f"{path}: {name} is missing from the test snapshot.")
        pins.add((name, sha))
        action["sha"] = action_sha
    if uses != pins:
        raise ValueError(f"{path}: same-repository action refs do not match the gh-aw manifest. Recompile the workflow.")
    if not pins:
        return contents

    # Leave the Markdown and its source hashes intact; only the synthetic action pins change.
    rewritten = contents[:manifest_line.start(1)] + json.dumps(
        manifest, separators=(",", ":"), ensure_ascii=False
    ) + contents[manifest_line.end(1):]
    return LOCK_REF.sub(
        lambda ref: f"{ref['prefix']}{ref['action']}@{action_sha}"
        if (ref["action"], ref["ref"]) in pins else ref[0],
        rewritten,
    )


def tracked_yaml_files(head: str) -> Iterator[tuple[PurePosixPath, str, str]]:
    entries = git_output("ls-tree", "-r", "-z", head, "--", str(WORKFLOWS), str(ACTIONS))
    for entry in entries.split("\0"):
        if not entry:
            continue
        info, filename = entry.split("\t", 1)
        path = PurePosixPath(filename)
        if is_workflow(path) or is_action(path):
            mode, kind, oid = info.split()
            if kind != "blob" or mode not in {"100644", "100755"}:
                raise ValueError(f"{path}: expected a regular tracked YAML file.")
            yield path, mode, oid


def rewrite_files(
    parent: str,
    files: Iterable[tuple[PurePosixPath, str, str]],
    rewrite: Callable[[PurePosixPath, str], str],
    message: str,
) -> str:
    index_entries = bytearray()
    for path, mode, oid in files:
        contents = git_output("cat-file", "blob", oid)
        rewritten = rewrite(path, contents)
        if rewritten != contents:
            oid = git_output("hash-object", "-w", "--stdin", stdin=rewritten.encode("utf-8")).strip()
            index_entries.extend(f"{mode} {oid}\t{path.as_posix()}\0".encode("utf-8"))
            print(f"Repinned {path.as_posix()!r}", file=sys.stderr, flush=True)
    if not index_entries:
        return parent

    # Update objects through a temporary index without materializing the PR tree.
    with tempfile.TemporaryDirectory() as directory:
        env = os.environ | {"GIT_INDEX_FILE": str(Path(directory) / "index")}
        subprocess.run(["git", "read-tree", parent], env=env, check=True)
        git_output("update-index", "-z", "--index-info", stdin=bytes(index_entries), env=env)
        tree = git_output("write-tree", env=env).strip()
    return git_output("commit-tree", tree, "-p", parent, "-m", message).strip()


def build_test_commit(test_ref: str, head: str) -> str:
    ordinary = []
    locks = []
    available_actions = set()
    for entry in tracked_yaml_files(head):
        path, _, _ = entry
        if is_workflow(path) and path.name.endswith(".lock.yml"):
            locks.append(entry)
        else:
            ordinary.append(entry)
        if is_action(path):
            available_actions.add(ACTION_PREFIX + path.parent.name)

    action_sha = rewrite_files(
        head,
        ordinary,
        lambda _, contents: COMPOSITE_REF.sub(rf"\g<action>@{test_ref}", contents),
        f"{test_ref}: pin composite actions to @{test_ref}",
    )
    # A lockfile cannot embed the SHA of its own commit. Pin it to the parent
    # snapshot, which already contains the rewritten nested composite refs.
    return rewrite_files(
        action_sha,
        locks,
        lambda path, contents: repin_lockfile(path, contents, action_sha, available_actions),
        f"{test_ref}: pin agentic workflow actions to {action_sha}",
    )


def parse_sha(value: str) -> str:
    if not SHA.fullmatch(value):
        raise argparse.ArgumentTypeError("expected a full 40-character commit SHA")
    return value.lower()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    affected = commands.add_parser("affected")
    affected.add_argument("base", type=parse_sha)
    affected.add_argument("head", type=parse_sha)
    build = commands.add_parser("build")
    build.add_argument("test_ref")
    build.add_argument("head", type=parse_sha)
    args = parser.parse_args()

    if args.command == "affected":
        for name in affected_workflows(args.base, args.head):
            print(name)
    else:
        if not re.fullmatch(r"test-(?:downstream|pr-[1-9][0-9]*)", args.test_ref):
            parser.error("expected test-downstream or test-pr-<number>")
        print(build_test_commit(args.test_ref, args.head))


if __name__ == "__main__":
    main()
