---
type: composite-action
title: set-repo-type
description: Keep the repository's workflow-type custom property in sync with what it builds.
status: draft
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/set-repo-type/action.yml
generated: {by: "process:github-copilot", at: "2026-12-07T07:24:55Z"}
sources:
  - id: manifest
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/set-repo-type/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/set-repo-type/README.md
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/set-repo-type/set-repo-type.ps1
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Connector%20Master%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Master%20Workflow.yml
---

# set-repo-type

Accept a JSON array or comma-separated list of repository types. Read the current property first, write only when the set differs, and leave the value alone for an empty set. This changes GitHub repository metadata, not build outputs. The documented setup requires a token authorized to write the organization property; the default `GITHUB_TOKEN` is not sufficient.

## Step contract

- **Required inputs:** `repo-types`, `token`.
- **Optional inputs:** `property-name` (default `Workflow-Repo-Type`).
- **Outputs:** None.

**Direct callers:** [Connector Master Workflow](../workflows/connector-master.md), [Master Workflow](../workflows/master.md).

[Usage and examples](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/set-repo-type/README.md)
