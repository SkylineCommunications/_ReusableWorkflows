---
type: architecture
title: Identity and permissions at the workflow boundary
description: Distinguish the caller's GitHub token, Azure federation, Key Vault secrets and external publishing credentials.
status: draft
generated: {by: "process:github-copilot", at: "2026-12-04T14:08:38Z"}
sources:
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/52d9e25b01f572c3cb627858d15024050d535852/.github/actions/guard-trigger/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/52d9e25b01f572c3cb627858d15024050d535852/.github/actions/resolve-oidc/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/52d9e25b01f572c3cb627858d15024050d535852/.github/actions/load-secrets/README.md
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/52d9e25b01f572c3cb627858d15024050d535852/.github/instructions/reusable-workflows.instructions.md
---

# Identity and permissions at the workflow boundary

Three grants answer different questions: **what GitHub lets the job do**, **whether Azure trusts the job**, and **what the destination lets a publishing credential do**. A GitHub `packages: write` grant, for example, does not give a job permission to publish to Azure Artifacts.

## GitHub job token

The consumer sets the permission ceiling. Each [workflow contract](workflows/index.md) describes the actual YAML declarations, not a blanket grant to copy into every caller. `contents: read` supports checkout; a job posting PR feedback can need `pull-requests: write`; `id-token: write` allows requesting an identity token, not reading a vault by itself. A separate PAT is not an output of the GitHub permission system.

The repository's [authoring conventions](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/instructions/reusable-workflows.instructions.md) call for job-scoped least privilege and the [trigger guard](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/guard-trigger/action.yml). The guard rejects `pull_request_target`. Use `pull_request` for PR CI, not an elevated alternative. The deprecated wrappers' broad declarations are compatibility behavior, not the current design.

## OIDC inputs

`oidc-client-id`, `oidc-tenant-id` and `oidc-subscription-id` are the three optional **string** inputs referred to as *OIDC inputs* in this bundle. Supply the set for a caller-managed Azure identity. The [common resolver](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/resolve-oidc/action.yml) selects it when a client ID is provided; otherwise it selects Skyline defaults for a managed owner or disables OIDC. When a workflow reports a fork PR to the resolver, fork handling takes precedence and disables OIDC.

[Master](workflows/master.md) and [Connector Master](workflows/connector-master.md) explicitly detect fork PRs. Do not assume every utility supplies that signal or uses the same identity: [Catalog Details](workflows/catalog-details.md) is intended for trusted metadata updates, [Wrapper Migration](workflows/wrapper-migration.md) implements its own resolution, and [Playwright ACR](workflows/playwright-acr.md) separates restore and registry identities.

## Secrets and publication

For Skyline's tenant the federated credential checks the `job_workflow_ref` of the reusable workflow. Calling a composite action directly from a consumer does not establish that trust. External tenants set their own federation rules.

After Azure login, [load-secrets](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/load-secrets/README.md) fetches requested values from Key Vault, masks them, then applies nonempty caller overrides to the job environment. Disabling OIDC skips the vault fetch, not the override stage. Optional workflow secrets can still be required by a particular destination. For example, [Create Prerelease](workflows/create-prerelease.md) deliberately uses a separate tag-writing credential; it does not give the command's job token general write access.
