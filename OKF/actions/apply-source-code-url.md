---
type: composite-action
title: apply-source-code-url
description: Fill empty source-code URL fields in CatalogInformation manifests.
status: draft
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/apply-source-code-url/action.yml
generated: {by: "process:github-copilot", at: "2026-12-07T07:24:55Z"}
sources:
  - id: manifest
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/apply-source-code-url/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/apply-source-code-url/README.md
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/apply-source-code-url/apply-source-code-url.ps1
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Master%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Update%20Catalog%20Details%20Workflow.yml
---

# apply-source-code-url

Use the caller's `owner/repository` as `repository`. The action fills an existing empty `source_code_url:` line with the GitHub repository URL; it leaves a populated URL alone and does not add a missing key. It edits workspace manifests rather than updating the Catalog service.

## Step contract

- **Required inputs:** `repository`.
- **Outputs:** None.

**Direct callers:** [Master Workflow](../workflows/master.md), [Update Catalog Details Workflow](../workflows/catalog-details.md).

[Usage and examples](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/apply-source-code-url/README.md)
