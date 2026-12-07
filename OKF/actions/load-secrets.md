---
type: composite-action
title: load-secrets
description: Load requested Key Vault values, then apply nonempty caller overrides to the job environment.
status: draft
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/load-secrets/action.yml
generated: {by: "process:github-copilot", at: "2026-12-07T07:24:55Z"}
sources:
  - id: manifest
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/load-secrets/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/load-secrets/README.md
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/load-secrets/apply-overrides.sh
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/load-secrets/load-from-keyvault.sh
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/load-secrets/verify-loaded.sh
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Connector%20Master%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Master%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Playwright%20Docker%20ACR%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Update%20Catalog%20Details%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Update%20managed%20dependency%20versions.yml
---

# load-secrets

When `use-oidc` is `true`, Azure login and vault read access must already be in place. A missing required vault value fails the fetch before overrides are applied. With `use-oidc` set to `false`, the action skips the vault but still applies nonempty overrides. Values are masked and exported through `GITHUB_ENV` for later steps in the **same job**, not returned as step outputs. See [the workflow identity boundary](../identity-and-permissions.md).

## Step contract

- **Required inputs:** `use-oidc`.
- **Optional inputs:** `vault-name` (default `kv-master-cicd-secrets`), `secret-names`, `overrides`.
- **Outputs:** None.

**Direct callers:** [Connector Master Workflow](../workflows/connector-master.md), [Master Workflow](../workflows/master.md), [Playwright Docker ACR Workflow](../workflows/playwright-acr.md), [Update Catalog Details Workflow](../workflows/catalog-details.md), [Update managed dependency versions](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Update%20managed%20dependency%20versions.yml) (repository maintenance).

[Usage and examples](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/load-secrets/README.md)
