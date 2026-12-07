---
type: workflow
title: Create Prerelease Workflow
description: Let a repository administrator tag the current head of an open fork PR for an existing release pipeline.
status: draft
tags: [active-workflow]
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/workflows/Create%20Prerelease%20Workflow.yml
generated: {by: "process:github-copilot", at: "2026-12-04T14:08:38Z"}
sources:
  - id: workflow
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/52d9e25b01f572c3cb627858d15024050d535852/.github/workflows/Create%20Prerelease%20Workflow.yml
  - id: tag-command
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/52d9e25b01f572c3cb627858d15024050d535852/.github/scripts/create_prerelease.py
---

# Create Prerelease Workflow

A consumer can route an `issue_comment: created` event from its default branch to this [workflow](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/workflows/Create%20Prerelease%20Workflow.yml). A repository admin comments `/create-prerelease 1.2.3-beta.1` on an open fork PR **after reviewing its current head**. The command does not check CI approval or accept a reviewed SHA.

The trusted [command implementation](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/scripts/create_prerelease.py) checks the actor, PR, head, unused prerelease tag and named workflow file. It creates a new upstream tag without merging or moving an existing tag. **The tag push**, not a nested workflow call or a manual dispatch, is what can start the caller's release pipeline. Its tag filters, feed selection and other publishing side effects still apply.

## Caller contract

- **Input:** `release-workflow` (required string), the filename of the caller's existing release workflow. The file must exist at the PR head and the consumer must configure an appropriate `push.tags` trigger to get a release run.
- **Secret:** `PRERELEASE_TAG_TOKEN` (required), a user-owned token authorized to create tags under that repository's rules. It is separate from the job token.
- **Outputs:** No workflow outputs. Look for the tag, run summary and PR feedback rather than a returned release ID.
- **Permissions:** `GITHUB_TOKEN` requests `contents: read`, `pull-requests: write`; tag creation requires `Contents: write` on the separate token. The resulting release runs the tagged revision with its normal publishing permissions.
