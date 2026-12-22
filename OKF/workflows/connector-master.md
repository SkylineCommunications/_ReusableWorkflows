---
type: workflow
title: Connector Master Workflow
description: Validate an SDK-style DataMiner connector, build its protocol package and register tagged releases.
status: draft
tags: [active-workflow]
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/workflows/Connector%20Master%20Workflow.yml
generated: {by: "process:github-copilot", at: "2026-12-04T14:08:38Z"}
sources:
  - id: workflow
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/0d4901574feccf33a758b9194d0267bdfeab0ec1/.github/workflows/Connector%20Master%20Workflow.yml
  - id: gate-interface
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/52d9e25b01f572c3cb627858d15024050d535852/.github/actions/quality-gate-summary/action.yml
---

# Connector Master Workflow

Call this workflow for an SDK-style connector. It owns validation, package creation and Catalog registration directly; it neither calls [Master](master.md) nor dispatches to an SDK/legacy sub-workflow.

The Windows quality job builds, runs unit tests and optional SonarCloud analysis, validates the protocol and compares it with its previous revision. With GitHub's debug logging enabled for a re-run, the unit-test step also lists every test result and its output. An approved revision-specific compare exception waives compare-dependent checks, not missing validation results or critical issues. On an initial version the major/minor checks still apply. The package job can run alongside validation; **tag registration waits for both**. See [build to release](../build-to-release.md#connector-releases) for the artifact handoff.

## Caller contract

- **Inputs:** Optional strings `solution-filter-name` (one `.sln` or `.slnx` file name) and `sonarCloudProjectName`, optional boolean `debug` (defaults to `false`), the [OIDC inputs](../identity-and-permissions.md#oidc-inputs), and the five obsolete [compatibility inputs](../calling-workflows.md#compatibility-inputs). Note the different spelling of the Sonar input from Master. In Skyline-managed organizations analysis is skipped even when this input is set, and the run warns that the input can be removed.
- **Secrets:** Optional `api-key` (Catalog), `sonarCloudToken` (analysis; the `sonar-token` Key Vault secret is not loaded for Skyline-managed organizations) and `azureToken` (feeds).
- **Output:** `quality_gate` is the declared caller output. The gate job also enforces failure independently of this output.
- **Permissions:** Trigger, compatibility and OIDC checks use `contents: read`. The gate adds `packages: read`, `id-token: write` and `pull-requests: write`. Artifact creation/registration request `contents: read`, `packages: read`, `id-token: write`; the branch Catalog-generation job requests `contents: write` instead of read. The managed default-branch repo-type job uses `contents: read` and `id-token: write`.

**Human review:** The [workflow YAML](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/workflows/Connector%20Master%20Workflow.yml) maps `quality_gate` through `steps.quality-step.outputs.results`, but the [quality-gate action](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/quality-gate-summary/action.yml) declares `status`, not `results`. Do not rely on a nonempty output or a particular string until maintainers verify the caller-visible value.
