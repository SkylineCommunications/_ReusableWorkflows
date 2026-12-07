---
type: composite-action
title: setup-skyline-nuget-sources
description: Configure restore across the two Skyline GitHub Packages feeds and the Skyline Azure feeds.
status: draft
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/setup-skyline-nuget-sources/action.yml
generated: {by: "process:github-copilot", at: "2026-12-07T07:24:55Z"}
sources:
  - id: manifest
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/setup-skyline-nuget-sources/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/setup-skyline-nuget-sources/README.md
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Connector%20Master%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Master%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Playwright%20Docker%20ACR%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/add-azure-nuget-source/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/add-github-nuget-source/action.yml
---

# setup-skyline-nuget-sources

Each GitHub token registers its corresponding organization's feed; the Azure token enables the Azure feeds. An empty token skips its feeds rather than registering unusable credentials. Pass tokens authorized to read each target. For a single caller owner's GitHub feed, see [setup-nuget-sources](setup-nuget-sources.md).

## Step contract

- **Optional inputs:** `skylinecommunications-github-token`, `skylinecommunicationscore-github-token`, `azure-token`.
- **Outputs:** None.

**Direct callers:** [Connector Master Workflow](../workflows/connector-master.md), [Master Workflow](../workflows/master.md), [Playwright Docker ACR Workflow](../workflows/playwright-acr.md).
**Calls:** [add-azure-nuget-source](add-azure-nuget-source.md), [add-github-nuget-source](add-github-nuget-source.md).

[Usage and examples](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/setup-skyline-nuget-sources/README.md)
