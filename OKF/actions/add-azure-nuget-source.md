---
type: composite-action
title: add-azure-nuget-source
description: Register or update one Azure Artifacts NuGet source on the runner.
status: draft
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/add-azure-nuget-source/action.yml
generated: {by: "process:github-copilot", at: "2026-12-07T07:24:55Z"}
sources:
  - id: manifest
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/add-azure-nuget-source/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/add-azure-nuget-source/README.md
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/add-azure-nuget-source/add-azure-nuget-source.ps1
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/setup-nuget-sources/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/setup-skyline-nuget-sources/action.yml
---

# add-azure-nuget-source

Supply the feed URL and a credential that can read that feed. An omitted name is derived from the URL; reusing the name updates the source rather than adding a second entry. This configures restore on the runner. GitHub package permissions do not authorize an Azure feed or publish a package.

## Step contract

- **Required inputs:** `url`, `token`.
- **Optional inputs:** `name`.
- **Outputs:** None.

**Direct callers:** [setup-nuget-sources](setup-nuget-sources.md) (composite), [setup-skyline-nuget-sources](setup-skyline-nuget-sources.md) (composite).

[Usage and examples](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/add-azure-nuget-source/README.md)
