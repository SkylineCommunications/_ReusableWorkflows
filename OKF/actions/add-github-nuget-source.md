---
type: composite-action
title: add-github-nuget-source
description: Register or update one owner's GitHub Packages NuGet source on the runner.
status: draft
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/add-github-nuget-source/action.yml
generated: {by: "process:github-copilot", at: "2026-12-07T07:24:55Z"}
sources:
  - id: manifest
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/add-github-nuget-source/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/add-github-nuget-source/README.md
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/add-github-nuget-source/add-github-nuget-source.ps1
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/setup-nuget-sources/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/setup-skyline-nuget-sources/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Master%20Workflow.yml
---

# add-github-nuget-source

Use for restore from a single owner's feed. If `name` is empty, the action derives a name from `organization`; rerunning with the same name updates the configured source. The token must be able to read packages in that feed (`packages: read` when using `GITHUB_TOKEN`). This changes NuGet configuration, not the release publish destination.

## Step contract

- **Required inputs:** `organization`, `token`.
- **Optional inputs:** `name`.
- **Outputs:** None.

**Direct callers:** [Master Workflow](../workflows/master.md), [setup-nuget-sources](setup-nuget-sources.md) (composite), [setup-skyline-nuget-sources](setup-skyline-nuget-sources.md) (composite).

[Usage and examples](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/add-github-nuget-source/README.md)
