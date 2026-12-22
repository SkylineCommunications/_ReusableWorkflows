---
type: guide
title: Calling a reusable workflow
description: Select an entry point and pass events, typed inputs, secrets and token permissions from a consumer repository.
status: draft
generated: {by: "process:github-copilot", at: "2026-12-04T14:08:38Z"}
sources:
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/43625e9d5dc054d8cf9655b3075a84e79e17fd11/.github/workflows/Master%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/0d4901574feccf33a758b9194d0267bdfeab0ec1/.github/workflows/Connector%20Master%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/1c65aea17181f5020331439a80845bc04493812d/README.md
---

# Calling a reusable workflow

The consuming repository owns **when** a workflow runs. The reusable workflow owns **what** the called job does. Start with [Master](workflows/master.md) for a .NET solution or [Connector Master](workflows/connector-master.md) for an SDK-style connector. Use the [workflow catalog](workflows/index.md) for narrower tasks such as updating Catalog metadata without republishing a package.

## Example: validate a solution on PRs and pushes to main

This is an example for a *consumer* repository, not a workflow installed by this bundle. The example uses a file name, not a repository-relative `solution-path`.

```yaml
name: Solution CI
on:
  pull_request:
  push:
    branches: [main]

jobs:
  ci:
    uses: SkylineCommunications/_ReusableWorkflows/.github/workflows/Master Workflow.yml@main
    permissions:
      contents: read
      actions: read
      packages: write
      id-token: write
      pull-requests: write
    with:
      solution-filter-name: Example.sln
      sonarcloud-project-name: ${{ vars.SONAR_NAME }}
    secrets:
      SONAR_TOKEN: ${{ secrets.SONAR_TOKEN }}
```

- Put `uses` on the **job**, not in `steps`. The caller does not set `runs-on` or check out this repository in that job. Keep literal spaces in the filename. `@main` follows the fleet convention. A different ref selects a different entry-point revision; it does not rewrite nested action references to `@main`.
- Pass declared inputs under `with` with their declared types. Pass named secrets under `secrets`, or use `secrets: inherit` for a supported same-organization/enterprise caller where appropriate. Each hop in a chain must pass secrets to the next. Do not put secret values in inputs or examples.
- Grant the token scopes the called jobs declare, rather than copying the legacy wrappers' `write-all`. A nested workflow cannot elevate the caller's permissions. See [identity and permissions](identity-and-permissions.md) and GitHub's [reusable workflow reference](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows).
- This example does **not** select tag pushes. To release, configure the consumer's matching tag trigger and the intended publish destination. See [build to release](build-to-release.md) before enabling a publishing path.
- `sonarcloud-project-name` (`sonarCloudProjectName` on Connector Master) turns on SonarCloud analysis. Skyline-managed organizations skip it even when the input is set, do not load the `sonar-token` Key Vault secret, and the run warns that the input can be removed. The README's SonarCloud analysis section describes the skip conditions.
- To create only the GitHub release record for a stable tag, call [Create Release](workflows/create-release.md) from a tag-triggered job with `contents: write`. It does not build or publish packages.
- To validate a Skyline AI plugin or marketplace repository and open marketplace PRs, call [Agent Marketplace](workflows/agent-marketplace.md) with `contents: read`, `id-token: write` and `packages: read`. Publication runs only on a `published` release or a default-branch `confirm: publish` dispatch.
- Read declared return values from a dependent job, for example `needs.metadata.outputs.catalog-links` after a job named `metadata` calls [Update Catalog Details](workflows/catalog-details.md). An internal job output, an uploaded artifact and a `workflow_call` output are different interfaces.

## Compatibility inputs

`referenceName`, `runNumber`, `referenceType`, `repository` and `owner` are optional **strings** on Connector Master and the three [deprecated wrappers](workflows/index.md#deprecated-wrappers). They predate use of the caller's `github` context. Omit them in new callers; they are not inputs to Master.
