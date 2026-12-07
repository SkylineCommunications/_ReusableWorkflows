---
type: composite-action
title: apply-catalog-identifiers
description: Set Catalog item IDs in the package manifests selected by the caller.
status: draft
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/apply-catalog-identifiers/action.yml
generated: {by: "process:github-copilot", at: "2026-12-07T07:24:55Z"}
sources:
  - id: manifest
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/apply-catalog-identifiers/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/apply-catalog-identifiers/README.md
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/apply-catalog-identifiers/apply-catalog-identifiers.ps1
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Master%20Workflow.yml
---

# apply-catalog-identifiers

Pass one `path/to/manifest.yml=GUID` mapping per line. Each path must name an existing `manifest.yml` with an uncommented `id:` line. Malformed mappings or invalid GUIDs fail the step; empty mappings do nothing. Only files in the workspace are edited. This does not register or publish an item.

## Step contract

- **Optional inputs:** `mappings`.
- **Outputs:** None.

**Direct callers:** [Master Workflow](../workflows/master.md).

[Usage and examples](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/apply-catalog-identifiers/README.md)
