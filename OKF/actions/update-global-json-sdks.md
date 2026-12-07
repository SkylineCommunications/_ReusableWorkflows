---
type: composite-action
title: update-global-json-sdks
description: Align managed MSBuild SDK package versions in the checkout's global.json files.
status: draft
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/update-global-json-sdks/action.yml
generated: {by: "process:github-copilot", at: "2026-12-07T07:24:55Z"}
sources:
  - id: manifest
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/update-global-json-sdks/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/update-global-json-sdks/README.md
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/update-global-json-sdks/update-global-json-sdks.ps1
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Master%20Workflow.yml
---

# update-global-json-sdks

Scan from the repository root through three subdirectory levels. Matched DataMiner SDK family entries use the shared version; an exact-name override takes precedence. Unmanaged keys stay unchanged and a file without `msbuild-sdks` is skipped. This updates local files, not the .NET SDK installed on the runner.

## Step contract

- **Inputs:** None.
- **Outputs:** None.

**Direct callers:** [Master Workflow](../workflows/master.md).

[Usage and examples](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/update-global-json-sdks/README.md)
