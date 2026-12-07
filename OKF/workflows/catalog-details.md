---
type: workflow
title: Update Catalog Details Workflow
description: Update existing Catalog item metadata from SDK manifests or a legacy root catalog file.
status: draft
tags: [active-workflow]
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/workflows/Update%20Catalog%20Details%20Workflow.yml
generated: {by: "process:github-copilot", at: "2026-12-04T14:08:38Z"}
sources:
  - id: workflow
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/52d9e25b01f572c3cb627858d15024050d535852/.github/workflows/Update%20Catalog%20Details%20Workflow.yml
---

# Update Catalog Details Workflow

Call this when Catalog metadata needs updating. This is **not** the tag-only package upload job in [Master](master.md) or [Connector Master](connector-master.md). Neither invokes it. The caller chooses the event; the update job itself has no tag condition.

| Caller repository contents | What gets updated |
| --- | --- |
| Any `.csproj` contains a `DataMinerType` element | Fill missing source URLs and process each `CatalogInformation/manifest.yml`. No legacy Catalog YAML generation, commit or push. |
| No such project | Generate/extend legacy metadata, prefer root `catalog.yml` over root `manifest.yml`, and perform the generated-file commit/push steps. |

The job fails if it cannot find a valid detail file. It archives the selected files as `Catalog Details` and calls the Catalog updater for each.

## Caller contract

- **Inputs:** The optional [OIDC inputs](../identity-and-permissions.md#oidc-inputs) and optional boolean `debug` (defaults to `false`).
- **Secrets:** Optional `api-key` supplies the Catalog token if it is not otherwise available.
- **Output:** `catalog-links` is a multiline Markdown list of updated items with resolvable IDs, not the artifact. It can be empty if no links can be generated. A downstream caller job can read `needs.metadata.outputs.catalog-links` when the calling job is named `metadata`.
- **Permissions:** Workflow default `contents: read`; the update job requests `contents: write` and `id-token: write`. The legacy push can use a Key Vault token, otherwise `GITHUB_TOKEN`.

[Workflow YAML](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/workflows/Update%20Catalog%20Details%20Workflow.yml)
