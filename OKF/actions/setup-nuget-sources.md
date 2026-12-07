---
type: composite-action
title: setup-nuget-sources
description: Configure the caller owner's GitHub Packages feed and, when selected, the Skyline Azure feeds.
status: draft
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/setup-nuget-sources/action.yml
generated: {by: "process:github-copilot", at: "2026-12-07T07:24:55Z"}
sources:
  - id: manifest
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/setup-nuget-sources/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/setup-nuget-sources/README.md
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Connector%20Master%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/add-azure-nuget-source/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/add-github-nuget-source/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/is-skyline-managed-org/is-skyline-managed-org.sh
---

# setup-nuget-sources

The owner feed is always registered. With `include-skyline` set to `auto`, the action consults the [managed-owner script](is-skyline-managed-org.md). The Azure feeds need a nonempty Azure token and are skipped in `public-only` mode. Feed tokens need read access to their respective registries. Choose this action for owner-scoped restore, not for configuring both Skyline GitHub organizations.

## Step contract

- **Required inputs:** `repository-owner`, `github-token`.
- **Optional inputs:** `azure-token`, `include-skyline` (default `auto`), `public-only` (default `false`).
- **Outputs:** None.

**Direct callers:** [Connector Master Workflow](../workflows/connector-master.md).
**Calls:** [add-azure-nuget-source](add-azure-nuget-source.md), [add-github-nuget-source](add-github-nuget-source.md).

[Usage and examples](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/setup-nuget-sources/README.md)
