---
type: composite-action
title: resolve-oidc
description: Select Azure identity parameters and tell the caller whether to attempt OIDC login.
status: draft
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/resolve-oidc/action.yml
generated: {by: "process:github-copilot", at: "2026-12-07T07:24:55Z"}
sources:
  - id: manifest
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/resolve-oidc/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/resolve-oidc/README.md
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Connector%20Master%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Master%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Playwright%20Docker%20ACR%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Update%20Catalog%20Details%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Update%20managed%20dependency%20versions.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/is-skyline-managed-org/is-skyline-managed-org.sh
---

# resolve-oidc

A declared fork PR disables OIDC before any identity is selected. Otherwise a supplied client ID selects the caller's parameters; without it, only a managed owner gets Skyline defaults. The step reuses the [managed-owner check](is-skyline-managed-org.md) script. It does **not** sign in to Azure. A later login needs the job's `id-token: write` grant and a matching federation policy.

## Step contract

- **Required inputs:** `repository-owner`.
- **Optional inputs:** `client-id`, `tenant-id`, `subscription-id`, `is-fork` (default `false`).
- **Outputs:** `client-id`, `tenant-id`, `subscription-id`, `use-oidc`, `is-skyline-managed`.

**Direct callers:** [Connector Master Workflow](../workflows/connector-master.md), [Master Workflow](../workflows/master.md), [Playwright Docker ACR Workflow](../workflows/playwright-acr.md), [Update Catalog Details Workflow](../workflows/catalog-details.md), [Update managed dependency versions](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Update%20managed%20dependency%20versions.yml) (repository maintenance).

[Usage and examples](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/resolve-oidc/README.md)
