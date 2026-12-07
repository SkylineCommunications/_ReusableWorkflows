---
type: workflow
title: DataMiner App Packages Master Workflow
description: Deprecated compatibility entry point that translates app packaging inputs and Catalog credentials for Master Workflow.
status: draft
tags: [deprecated-workflow]
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/workflows/DataMiner%20App%20Packages%20Master%20Workflow.yml
generated: {by: "process:github-copilot", at: "2026-12-04T14:08:38Z"}
sources:
  - id: workflow
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/52d9e25b01f572c3cb627858d15024050d535852/.github/workflows/DataMiner%20App%20Packages%20Master%20Workflow.yml
---

# DataMiner App Packages Master Workflow

**Deprecated, still callable.** The [wrapper](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/workflows/DataMiner%20App%20Packages%20Master%20Workflow.yml) delegates building and Catalog publication to [Master](master.md). On events other than `pull_request`, it also calls [Wrapper Migration](wrapper-migration.md) with `wrapper-kind: app-packages`.

## Legacy caller contract

- **Required inputs:** Strings `sonarCloudProjectName` (becomes `sonarcloud-project-name`) and `configuration` (passed through).
- **Optional inputs:** Strings `solutionFilterName` and `overrideCatalogIdentifiers` map to `solution-filter-name` and `override-catalog-identifiers`; boolean `debug` passes through. It also accepts the [OIDC inputs](../identity-and-permissions.md#oidc-inputs) and obsolete [compatibility inputs](../calling-workflows.md#compatibility-inputs).
- **Secrets:** All optional: `sonarCloudToken`, `dataminerToken`, `azureToken`, `overrideCatalogDownloadToken` map to `SONAR_TOKEN`, `DATAMINER_TOKEN`, `AZURE_TOKEN`, `OVERRIDE_CATALOG_DOWNLOAD_TOKEN`, respectively.
- **Outputs:** None declared. **Permissions:** Workflow-level `write-all`, subject to the caller's ceiling.
