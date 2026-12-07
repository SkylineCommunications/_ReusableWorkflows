---
type: composite-action
title: remove-wix-projects
description: Strip WiX projects from the runner's solution for cross-platform CI.
status: draft
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/remove-wix-projects/action.yml
generated: {by: "process:github-copilot", at: "2026-12-07T07:24:55Z"}
sources:
  - id: manifest
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/remove-wix-projects/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/remove-wix-projects/README.md
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/remove-wix-projects/remove-wix-projects.sh
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Master%20Workflow.yml
---

# remove-wix-projects

Remove installer projects and WiX custom-action projects from the **working solution**, not from disk. `removed-count` can be zero. The separate Windows packaging checkout retains the original projects; do not use the stripped solution for building the installers.

## Step contract

- **Required inputs:** `solution-path`.
- **Outputs:** `removed-count`.

**Direct callers:** [Master Workflow](../workflows/master.md).

[Usage and examples](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/remove-wix-projects/README.md)
