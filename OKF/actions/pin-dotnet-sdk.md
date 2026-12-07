---
type: composite-action
title: pin-dotnet-sdk
description: Install the .NET SDK selected by the checkout and pin the fallback when no version is set.
status: draft
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/pin-dotnet-sdk/action.yml
generated: {by: "process:github-copilot", at: "2026-12-07T07:24:55Z"}
sources:
  - id: manifest
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/pin-dotnet-sdk/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/pin-dotnet-sdk/README.md
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/pin-dotnet-sdk/pin-dotnet-sdk.ps1
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Connector%20Master%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Master%20Workflow.yml
---

# pin-dotnet-sdk

Run after checkout, before invoking `dotnet`. When the root `global.json` specifies `sdk.version`, the action installs that SDK without rewriting the file. Otherwise it installs a stable .NET 10 SDK and pins the resolved version locally. It changes neither project target frameworks nor `msbuild-sdks` package versions; the latter belong to [update-global-json-sdks](update-global-json-sdks.md).

## Step contract

- **Inputs:** None.
- **Outputs:** None.

**Direct callers:** [Connector Master Workflow](../workflows/connector-master.md), [Master Workflow](../workflows/master.md).

[Usage and examples](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/pin-dotnet-sdk/README.md)
