---
type: workflow
title: Internal NuGet Solution Master Workflow
description: Deprecated compatibility entry point that leaves the NuGet destination at the Master Workflow default.
status: draft
tags: [deprecated-workflow]
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/workflows/Internal%20NuGet%20Solution%20Master%20Workflow.yml
generated: {by: "process:github-copilot", at: "2026-12-04T14:08:38Z"}
sources:
  - id: workflow
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/52d9e25b01f572c3cb627858d15024050d535852/.github/workflows/Internal%20NuGet%20Solution%20Master%20Workflow.yml
---

# Internal NuGet Solution Master Workflow

**Deprecated, still callable.** Replace it with [Master](master.md). This [wrapper](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/workflows/Internal%20NuGet%20Solution%20Master%20Workflow.yml) deliberately passes no NuGet destination: the caller owner's GitHub Packages feed is the default. Do not copy the feed override from the [public NuGet wrapper](nuget-wrapper.md). Its other call is [Wrapper Migration](wrapper-migration.md) with `wrapper-kind: internal-nuget` on events other than `pull_request`.

## Legacy caller contract

- **Inputs:** Required string `sonarCloudProjectName` maps to `sonarcloud-project-name`. Optional string `solutionFilterName` maps to `solution-filter-name`. It also accepts the optional [OIDC inputs](../identity-and-permissions.md#oidc-inputs) and obsolete [compatibility inputs](../calling-workflows.md#compatibility-inputs).
- **Secrets:** Required `nugetApiKey` maps to `NUGET_API_KEY`. Optional `sonarCloudToken` and `azureToken` map to `SONAR_TOKEN` and `AZURE_TOKEN`.
- **Outputs:** None declared. **Permissions:** Workflow-level `write-all`, subject to the caller's ceiling.
