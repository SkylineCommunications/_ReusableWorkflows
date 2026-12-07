---
type: workflow
title: OKF source sync review
description: Request review of a generated OKF update from the eligible author of the merged source PR.
status: draft
tags: [active-workflow]
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/workflows/okf-source-sync-review.yml
generated: {by: "process:github-copilot", at: "2026-12-04T14:08:38Z"}
sources:
  - id: workflow
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/52d9e25b01f572c3cb627858d15024050d535852/.github/workflows/okf-source-sync-review.yml
---

# OKF source sync review

This [workflow](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/workflows/okf-source-sync-review.yml) requests a **review**, not assignment or approval. It supports two invocation paths:

1. [OKF source sync](okf-source-sync.md) calls it after publication with both PR numbers. This path verifies the generated PR's bot author, branch, base and workflow marker.
2. A consumer's `workflow_run: completed` caller can omit both numbers. The helper requires a successful triggering run and looks for a unique open PR matching its run marker and branch. No match or an ambiguous match does not request a review.

Both paths check the merged source PR and reviewer eligibility. They avoid repeat requests for an outstanding reviewer or someone who has already reviewed the current head.

## Caller contract

All inputs are optional:

| Input | Type and default | Role |
| --- | --- | --- |
| `generated-pr-number`, `source-pr-number` | number, `0` each | Omit both for run matching; supply two positive integers for a direct call. |
| `generated-branch-prefix` | string, `automation/okf-source-sync-pr` | Limits which generated branches can match. |
| `workflow-id` | string, `okf-source-sync` | Identifies the expected workflow marker. |
| `source-pr-pattern` | string, `Source-sync for merged PR #(\d+)` | Extracts the source PR number from the generated PR body in run-matching mode. |
| `base-branch` | string, `main` | Expected base of the source and generated PRs. |

**Secrets and outputs:** None declared. **Permissions:** Top level `permissions: {}`; the review job requests `contents: read` and `pull-requests: write`.
