---
type: workflow
title: Master Workflow
description: Build and test a .NET solution and publish the packages its projects produce.
status: draft
tags: [active-workflow]
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/workflows/Master%20Workflow.yml
generated: {by: "process:github-copilot", at: "2026-12-04T14:21:14Z"}
sources:
  - id: workflow
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/43625e9d5dc054d8cf9655b3075a84e79e17fd11/.github/workflows/Master%20Workflow.yml
---

# Master Workflow

Use this entry point for .NET libraries, NuGet packages, DataMiner SDK applications and migrated Automation solutions, and DxM installers. One workflow discovers the project types in the selected solution; the caller does not pick a separate pipeline for each package format. [Connector Master](connector-master.md) is a separate entry point for SDK connectors.

## Caller contract

All inputs are optional. They are strings unless indicated otherwise.

| Input | Effect when called |
| --- | --- |
| `solution-filter-name` | Select a solution by file name, not by path (see the [caller example](../calling-workflows.md)). Without it, discovery requires exactly one `.sln` or `.slnx`. An explicit filter can also select a `.slnf`. |
| `configuration` | Build configuration; defaults to `Release`. |
| `runs-on` | Runner for the CI job; defaults to `ubuntu-latest`. It does not move the Windows signing or Ubuntu packaging jobs. |
| `sonarcloud-project-name` | Opt into SonarCloud analysis; the corresponding token must be available when analysis runs. Analysis is skipped for Dependabot runs, fork pull requests and Skyline-managed organizations. In a Skyline-managed organization the run warns that the input can be removed. |
| `debug` | Boolean, default `false`. Enables diagnostic detail in supporting tools. |
| `override-catalog-identifiers` | One `relative/path/to/manifest.yml=identifier` mapping per line. |
| `nuget-push-source` | Release feed URL. If empty, push to the caller owner's GitHub Packages feed, not NuGet.org. |
| `dxm-projects-ubuntu` | Comma-separated projects to package as Debian packages. Empty skips Ubuntu packaging. |
| [OIDC inputs](../identity-and-permissions.md#oidc-inputs) | Override the Azure identity. |

**Secrets:** `SONAR_TOKEN` (analysis; the `sonar-token` Key Vault secret is not loaded for Skyline-managed organizations), `DATAMINER_TOKEN` (Catalog), `AZURE_TOKEN` (feeds), `OVERRIDE_CATALOG_DOWNLOAD_TOKEN`, and `NUGET_API_KEY` are all optional in the interface. Runtime requirements depend on the path: for example, an Azure Artifacts push needs a feed-authorized PAT in `NUGET_API_KEY`; it does not fall back to `GITHUB_TOKEN`.

**Outputs:** No `workflow_call` outputs. Packages, job summaries and publication side effects are not return values. See [build to release](../build-to-release.md) for artifact names and tag conditions.

**Permissions:** The workflow default is `contents: read`, `actions: read`, `packages: write`, `id-token: write`. CI also requests `pull-requests: write` for quality feedback. The repo-type job narrows its grant to `contents: read` and `id-token: write`; DxM upload also needs `actions: read`.
