---
type: composite-action
title: quality-gate-summary
description: Summarize test, analysis and validation outcomes and enforce the combined quality gate.
status: draft
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/quality-gate-summary/action.yml
generated: {by: "process:github-copilot", at: "2026-12-07T07:24:55Z"}
sources:
  - id: manifest
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/quality-gate-summary/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/quality-gate-summary/README.md
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/quality-gate-summary/render.sh
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Connector%20Master%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Master%20Workflow.yml
---

# quality-gate-summary

Supply the unit-test outcome and the sub-gates that actually ran. The action renders the job summary, can update a sticky PR comment, and fails on a failed aggregate. `status` is `passed` or `failed`. Commenting on a `pull_request` requires `pull-requests: write`; set `post-pr-comment` to `false` when comments are not appropriate. This step output is distinct from outputs declared by a reusable workflow.

## Step contract

- **Required inputs:** `unit-tests-outcome`.
- **Optional inputs:** `sonar-outcome`, `sonar-status`, `sonarcloud-project-name`, `validator-outcome`, `validator-state-file`, `major-change-checker-outcome`, `major-change-checker-state-file`, `dependabot-bypass` (default `false`), `comment-header` (default `skyline-quality-gate`), `post-pr-comment` (default `true`).
- **Outputs:** `status`.

**Direct callers:** [Connector Master Workflow](../workflows/connector-master.md), [Master Workflow](../workflows/master.md).

[Usage and examples](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/quality-gate-summary/README.md)
