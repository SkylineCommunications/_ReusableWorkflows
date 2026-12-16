---
type: workflow
title: Create Release Workflow
description: Create a published GitHub release, with generated notes, for an existing stable version tag that has no release.
status: draft
tags: [active-workflow]
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/workflows/Create%20Release%20Workflow.yml
generated: {by: "process:github-copilot", at: "2026-12-16T12:43:14Z"}
sources:
  - id: workflow
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/549d403a43ec8e998269125896ec51a2663899/.github/workflows/Create%20Release%20Workflow.yml
  - id: release-script
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/549d403a43ec8e998269125896ec51a2663899/.github/scripts/create_release.py
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/549d403a43ec8e998269125896ec51a2663899/TESTING.md
---

# Create Release Workflow

A consumer can call this from a tag-triggered job to create a published GitHub release for an existing stable version tag, such as `1.2.3` or `v1.2.3`. The [workflow](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/workflows/Create%20Release%20Workflow.yml) records only the release. It does not build, sign or publish packages, and it never creates or moves a tag.

The job checks out `_ReusableWorkflows@main` and runs its [release script](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/scripts/create_release.py) from there, so the script comes from `main`, not from the caller's pinned ref. The first step is the [trigger guard](../actions/guard-trigger.md), which rejects `pull_request_target`.

## Caller contract

- **Input:** `tag` (optional string). Defaults to the tag that triggered the caller. Pass it to backfill an existing tag, for example from a `workflow_dispatch` input.
- **Secrets:** None declared. The job uses the caller's `GITHUB_TOKEN`.
- **Outputs:** None. Read the run summary or the release page.
- **Permissions:** The job requests `contents: write`. The caller job must grant it; the workflow does not request `id-token: write`.

## Behavior

- Only stable tags with two to four numeric parts get a release. Tags containing `-` are skipped as prereleases. Other tags are skipped with a warning.
- The tag must already exist. A missing tag fails the run.
- The release is titled `Release v{version}` and uses GitHub-generated notes, which follow the caller's `.github/release.yml` when present.
- An existing release or draft for the tag is left untouched, so re-running the job does not create a second release.
- The release is marked **Latest** only when its version is higher than every published stable release.
- Concurrency is grouped by repository and tag, with `cancel-in-progress: false`.
- The release is created with `GITHUB_TOKEN`, so it does not trigger `release` workflows. A tag pushed with `GITHUB_TOKEN` does not trigger this workflow either.
- [Master](master.md) reads release notes for its Catalog upload only if the release exists before that job runs.

## Testing

The release script's unit tests run in the maintenance-script test workflow, and the workflow has no downstream receiver. Pilot a script change after merge in a NuGet repository, as described in [TESTING.md](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/549d403a43ec8e998269125896ec51a2663899/TESTING.md).
