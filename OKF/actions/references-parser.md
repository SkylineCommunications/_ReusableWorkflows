---
type: composite-action
title: references-parser
description: Validate the References line and change-type labels and render a review summary.
status: draft
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/references-parser/action.yml
generated: {by: "process:github-copilot", at: "2026-12-07T07:24:55Z"}
sources:
  - id: manifest
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/references-parser/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/references-parser/README.md
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/references-parser/references-parser.ps1
---

# references-parser

Parse the PR body or a supplied body file into normalized release-note and task ID lists. Normal changes need both; the documented exemptions still require a release-note ID. On a validation failure the action emits `status=failed` so the caller can post `comment-file` before enforcing the gate. The parser does not post a comment or edit a PR.

## Step contract

- **Required inputs:** `actor`, `labels-json`.
- **Optional inputs:** `pr-body`, `pr-body-file`, `exempt` (default `false`).
- **Outputs:** `status`, `rns`, `tasks`, `change-type`, `comment-file`.

**Direct callers:** None in this repository outside smoke tests.

[Usage and examples](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/references-parser/README.md)
