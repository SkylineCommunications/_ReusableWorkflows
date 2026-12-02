"""Select trusted downstream battery comments and validate /retest state."""

import argparse
import json
import os
import re
import sys
from typing import Any


MARKER = "<!-- sticky:test-downstream -->"
STATE_PREFIX = "<!-- state:test-downstream "
STATE_SUFFIX = " -->"


class RetryStateError(ValueError):
    """The latest battery comment cannot authorize a retry."""


def sticky_comments(pages: list[list[dict[str, Any]]]) -> list[dict[str, Any]]:
    return [
        comment
        for page in pages
        for comment in page
        if (comment.get("user") or {}).get("login") == "github-actions[bot]"
        and (comment.get("performed_via_github_app") or {}).get("slug") == "github-actions"
        and (comment.get("body") or "").partition("\n")[0] == MARKER
    ]


def retry_state(
    comments: list[dict[str, Any]], head: str, allowed_repos: set[str]
) -> dict[str, Any]:
    latest = max(comments, key=lambda comment: comment["id"], default=None)
    lines = (
        [line for line in latest["body"].splitlines() if line.startswith(STATE_PREFIX)]
        if latest is not None
        else []
    )
    if len(lines) != 1 or not lines[0].endswith(STATE_SUFFIX):
        raise RetryStateError("No verified previous battery result. Run /test or /test-all first.")

    state = json.loads(lines[0].removeprefix(STATE_PREFIX).removesuffix(STATE_SUFFIX))
    if not isinstance(state, dict) or type(state.get("version")) is not int or state["version"] != 1:
        raise RetryStateError("Previous battery result uses an older format. Run /test or /test-all again.")
    if state.get("head_sha") != head:
        raise RetryStateError("The PR head moved since the previous battery. Run /test or /test-all again.")
    tag_sha = state.get("tag_sha")
    if not isinstance(tag_sha, str) or not re.fullmatch(r"[0-9a-f]{40}", tag_sha):
        raise RetryStateError("Previous battery result has no valid test tag SHA.")
    results = state.get("results")
    if not isinstance(results, dict) or not results or any(
        repo not in allowed_repos or not isinstance(result, str) or not result
        for repo, result in results.items()
    ):
        raise RetryStateError("Previous battery result is empty or contains an invalid downstream result.")
    return state


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("ids")
    retry = commands.add_parser("retry-state")
    retry.add_argument("head")
    args = parser.parse_args()

    try:
        comments = sticky_comments(json.load(sys.stdin))
        if args.command == "ids":
            for comment in comments:
                print(comment["id"])
        else:
            allowed_repos = {entry["repo"] for entry in json.loads(os.environ["DOWNSTREAM_MAP"])}
            state = retry_state(comments, args.head, allowed_repos)
            print(json.dumps(state, separators=(",", ":")))
    except (RetryStateError, json.JSONDecodeError) as error:
        print(f"::error::{error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
