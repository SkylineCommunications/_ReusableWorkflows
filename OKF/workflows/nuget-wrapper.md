---
type: workflow
title: NuGet Solution Master Workflow
description: Deprecated compatibility entry point that routes public NuGet releases through Master Workflow.
status: draft
tags: [deprecated-workflow]
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/workflows/NuGet%20Solution%20Master%20Workflow.yml
generated: {by: "process:github-copilot", at: "2026-12-04T14:08:38Z"}
sources:
  - id: workflow
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/52d9e25b01f572c3cb627858d15024050d535852/.github/workflows/NuGet%20Solution%20Master%20Workflow.yml
---

# NuGet Solution Master Workflow

**Deprecated, still callable.** Replace it with [Master](master.md). Unlike a default Master call, this [wrapper](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/workflows/NuGet%20Solution%20Master%20Workflow.yml) explicitly sends NuGet packages to NuGet.org. Preserve `nuget-push-source: https://api.nuget.org/v3/index.json` when migrating if public publication is intended. Its second workflow call is [Wrapper Migration](wrapper-migration.md) with `wrapper-kind: nuget`, unless the event is `pull_request`.

## Legacy caller contract

- **Inputs:** Required string `sonarCloudProjectName` maps to `sonarcloud-project-name`. Optional string `solutionName` maps to `solution-filter-name`. The optional [OIDC inputs](../identity-and-permissions.md#oidc-inputs) pass through; the [compatibility inputs](../calling-workflows.md#compatibility-inputs) are obsolete.
- **Secrets:** Required `nugetApiKey` maps to `NUGET_API_KEY`; optional `sonarCloudToken` and `azureToken` map to `SONAR_TOKEN` and `AZURE_TOKEN`. The wrapper also accepts optional `pfx` and `pfxPassword` but does not forward them to Master.
- **Outputs:** None declared. **Permissions:** Workflow-level `write-all`, inherited by its jobs subject to the caller's ceiling. This is a legacy declaration, not a template for new callers.
