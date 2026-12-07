---
type: workflow
title: Wrapper Migration Workflow
description: Propose a caller-side change from a deprecated wrapper to a direct Master Workflow call.
status: draft
tags: [active-workflow]
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/workflows/Wrapper%20Migration%20Workflow.yml
generated: {by: "process:github-copilot", at: "2026-12-04T14:08:38Z"}
sources:
  - id: workflow
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/52d9e25b01f572c3cb627858d15024050d535852/.github/workflows/Wrapper%20Migration%20Workflow.yml
---

# Wrapper Migration Workflow

This is the active migration helper, **not** a deprecated build pipeline. The [NuGet](nuget-wrapper.md), [Internal NuGet](internal-nuget-wrapper.md) and [App Packages](app-packages-wrapper.md) wrappers each call it on non-PR runs alongside their call to [Master](master.md). It can also be called directly from a consumer job; the [source](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/workflows/Wrapper%20Migration%20Workflow.yml) declares `workflow_call` only, not `workflow_dispatch`.

The helper changes only caller jobs that reference the selected wrapper. It renames inputs and secrets, preserves the selected Git ref, and checks for an existing migration PR before proposing another. A dry run shows the change without publishing it. A write run with a usable token opens a PR on the caller; it does not push directly to the default branch. If the migration token is unavailable, no PR is opened.

## Caller contract

| Input | Type | Meaning |
| --- | --- | --- |
| `wrapper-kind` | string, required | One of `nuget`, `internal-nuget`, `app-packages`. |
| `dry_run` | boolean | Default `false`; set to `true` to inspect the proposed rewrite. The underscore is part of the name. |
| `debug` | boolean | Default `false`. |
| `use-oidc` | string | Default `'false'`, not a boolean. With `'true'` and a supplied client ID, use the caller's identity. Otherwise this helper supplies defaults specifically for `SkylineCommunications`. |
| [OIDC inputs](../identity-and-permissions.md#oidc-inputs) | strings | Identity values forwarded by the legacy wrapper or direct caller. |

**Secrets and outputs:** No named `workflow_call` secrets or outputs. The PR-writing token is obtained via OIDC and Key Vault, not a workflow input. It needs authority to modify workflow files; the default job token cannot do that rewrite.

**Permissions:** Top level `permissions: {}`. The migration job requests `contents: read`, `pull-requests: read`, `id-token: write` and `issues: write`. Those job scopes are distinct from the user-owned token used to push changes and open the PR.
