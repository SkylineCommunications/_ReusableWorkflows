---
type: composite-action
title: guard-trigger
description: Reject the pull_request_target event before privileged work starts.
status: draft
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/guard-trigger/action.yml
generated: {by: "process:github-copilot", at: "2026-12-07T07:24:55Z"}
sources:
  - id: manifest
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/guard-trigger/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/guard-trigger/README.md
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/0d4901574feccf33a758b9194d0267bdfeab0ec1/.github/workflows/Connector%20Master%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Create%20Prerelease%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/549d403a43ec8e998269125896ec51a2663899/.github/workflows/Create%20Release%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/DataMiner%20App%20Packages%20Master%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Internal%20NuGet%20Solution%20Master%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Master%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/NuGet%20Solution%20Master%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/okf-source-sync-review.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/d2e5e1d9437ce9838c553653140c5f8f692d6feb/.github/workflows/okf-source-sync.lock.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/d2e5e1d9437ce9838c553653140c5f8f692d6feb/.github/workflows/Upgrade%20agentic%20workflows.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Playwright%20Docker%20ACR%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Update%20Catalog%20Details%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/1c65aea17181f5020331439a80845bc04493812d/.github/workflows/Update%20managed%20dependency%20versions.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Wrapper%20Migration%20Workflow.yml
---

# guard-trigger

Use this as the first step of a reusable workflow's trigger check. On `pull_request_target` it fails the step; on other events there is nothing to export. The guard checks the event, not the actor, and does not grant job permissions.

## Step contract

- **Inputs:** None.
- **Outputs:** None.

**Direct callers:** [Connector Master Workflow](../workflows/connector-master.md), [Create Prerelease Workflow](../workflows/create-prerelease.md), [Create Release Workflow](../workflows/create-release.md), [DataMiner App Packages Master Workflow](../workflows/app-packages-wrapper.md), [Internal NuGet Solution Master Workflow](../workflows/internal-nuget-wrapper.md), [Master Workflow](../workflows/master.md), [NuGet Solution Master Workflow](../workflows/nuget-wrapper.md), [Playwright Docker ACR Workflow](../workflows/playwright-acr.md), [Update Catalog Details Workflow](../workflows/catalog-details.md), [Update managed dependency versions](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/1c65aea17181f5020331439a80845bc04493812d/.github/workflows/Update%20managed%20dependency%20versions.yml) (repository maintenance), [Upgrade agentic workflows](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/d2e5e1d9437ce9838c553653140c5f8f692d6feb/.github/workflows/Upgrade%20agentic%20workflows.yml) (repository maintenance), [Wrapper Migration Workflow](../workflows/wrapper-migration.md), [OKF source sync review](../workflows/okf-source-sync-review.md), [OKF source sync](../workflows/okf-source-sync.md).

[Usage and examples](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/guard-trigger/README.md)
