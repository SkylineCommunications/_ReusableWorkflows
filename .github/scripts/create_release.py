"""Create a GitHub release with generated notes for a stable version tag that has none."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Iterator, NamedTuple
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen


STABLE_TAG = re.compile(r"v?(\d+(?:\.\d+){1,3})")
PAGE_SIZE = 100


class Result(NamedTuple):
    created: bool
    message: str
    level: str = "notice"


class GitHubAPI:
    def __init__(self, token: str):
        self.token = token

    def request(self, method: str, path: str, data: dict | None = None) -> Any:
        request = Request(
            f"https://api.github.com{path}",
            data=None if data is None else json.dumps(data).encode("utf-8"),
            method=method,
            headers={
                "Accept": "application/vnd.github+json",
                "Authorization": f"Bearer {self.token}",
                "X-GitHub-Api-Version": "2022-11-28",
            },
        )
        try:
            with urlopen(request, timeout=30) as response:
                body = response.read()
                return json.loads(body) if body else {}
        except HTTPError as error:
            if error.code == 404:
                raise LookupError(f"GitHub returned 404 for {method} {path}") from error
            try:
                message = json.loads(error.read()).get("message", error.reason)
            except ValueError:
                message = error.reason
            raise RuntimeError(f"GitHub returned {error.code} for {method} {path}: {message}") from error

    def get(self, path: str) -> Any:
        return self.request("GET", path)

    def post(self, path: str, data: dict) -> Any:
        return self.request("POST", path, data)


def parse_stable(tag: str) -> tuple[str, tuple[int, ...]] | None:
    match = STABLE_TAG.fullmatch(tag)
    if match is None:
        return None
    parts = tuple(int(part) for part in match.group(1).split("."))
    return match.group(1), parts + (0,) * (4 - len(parts))


def resolve_tag(tag_input: str, event_name: str, ref_type: str, ref_name: str, event: dict) -> str | None:
    if tag_input:
        return tag_input
    if ref_type != "tag" or (event_name == "push" and event.get("deleted")):
        return None
    return ref_name


def list_releases(api: GitHubAPI, repository: str) -> Iterator[dict]:
    page = 1
    while True:
        releases = api.get(f"/repos/{repository}/releases?per_page={PAGE_SIZE}&page={page}")
        yield from releases
        if len(releases) < PAGE_SIZE:
            return
        page += 1


def ensure_release(api: GitHubAPI, repository: str, tag: str) -> Result:
    # Same prerelease rule as Master Workflow: any '-' in the tag.
    if "-" in tag:
        return Result(False, f"Skipped prerelease tag {tag}; only stable version tags get a release.")
    parsed = parse_stable(tag)
    if parsed is None:
        return Result(False, f"Skipped tag {tag}; expected a version tag such as 1.2.3 or v1.2.3.", "warning")
    version, key = parsed
    encoded = quote(tag, safe="")
    try:
        api.get(f"/repos/{repository}/git/ref/tags/{encoded}")
    except LookupError as error:
        raise ValueError(f"Tag {tag} does not exist; a release is never created for a missing tag") from error

    highest = None
    for release in list_releases(api, repository):
        if release["tag_name"] == tag:
            if release["draft"]:
                return Result(False, f"Draft release for {tag} already exists; left it untouched.")
            return Result(False, f"Release for {tag} already exists: {release['html_url']}")
        if not release["draft"] and not release["prerelease"]:
            existing = parse_stable(release["tag_name"])
            if existing is not None and (highest is None or existing[1] > highest):
                highest = existing[1]

    title = f"Release v{version}"
    # target_commitish is omitted: the tag exists, and GitHub requires workflow-write access
    # (unavailable to GITHUB_TOKEN) when an explicit target changes .github/workflows.
    payload = {
        "tag_name": tag,
        "name": title,
        "generate_release_notes": True,
        "make_latest": "true" if highest is None or key > highest else "false",
    }
    try:
        release = api.post(f"/repos/{repository}/releases", payload)
    except (LookupError, RuntimeError) as error:
        try:
            existing = api.get(f"/repos/{repository}/releases/tags/{encoded}")
        except LookupError:
            raise error
        return Result(False, f"Release for {tag} was created concurrently: {existing['html_url']}")
    return Result(True, f"Created release '{title}' for {tag}: {release['html_url']}")


def write_summary(message: str) -> None:
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as output:
            output.write(message + "\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--event", type=Path, required=True)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--tag", default="")
    args = parser.parse_args()
    event = json.loads(args.event.read_text(encoding="utf-8"))
    tag = resolve_tag(args.tag, os.environ.get("GITHUB_EVENT_NAME", ""), os.environ.get("GITHUB_REF_TYPE", ""),
                      os.environ.get("GITHUB_REF_NAME", ""), event)
    if tag is None:
        result = Result(False, "Skipped: the run is not for a created tag and no tag input was given.")
    else:
        try:
            result = ensure_release(GitHubAPI(os.environ["GH_TOKEN"]), args.repository, tag)
        except (ValueError, LookupError, RuntimeError) as error:
            print(f"::error::{error}", file=sys.stderr)
            write_summary(f"Release creation failed: {error}")
            return 1
    print(f"::{result.level}::{result.message}")
    write_summary(result.message)
    return 0


if __name__ == "__main__":
    sys.exit(main())
