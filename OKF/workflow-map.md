---
type: architecture
title: Workflow relationships and maintenance boundaries
description: Separate direct reusable-workflow calls from event handoffs, composite actions and repository-only checks.
status: draft
generated: {by: "process:github-copilot", at: "2026-12-07T07:24:55Z"}
sources:
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/1c65aea17181f5020331439a80845bc04493812d/.github/instructions/reusable-workflows.instructions.md
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/1c65aea17181f5020331439a80845bc04493812d/README.md
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/d2e5e1d9437ce9838c553653140c5f8f692d6feb/TESTING.md
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/52d9e25b01f572c3cb627858d15024050d535852/.github/workflows/okf-source-sync.md
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/52d9e25b01f572c3cb627858d15024050d535852/.github/workflows/NuGet%20Solution%20Master%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/52d9e25b01f572c3cb627858d15024050d535852/.github/workflows/Internal%20NuGet%20Solution%20Master%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/52d9e25b01f572c3cb627858d15024050d535852/.github/workflows/DataMiner%20App%20Packages%20Master%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/d2e5e1d9437ce9838c553653140c5f8f692d6feb/.github/workflows/Test%20agentic%20workflows.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/d2e5e1d9437ce9838c553653140c5f8f692d6feb/.github/workflows/Upgrade%20agentic%20workflows.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/1c65aea17181f5020331439a80845bc04493812d/.github/workflows/Update%20managed%20dependency%20versions.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Master%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/unit-tests/action.yml
---

# Workflow relationships and maintenance boundaries

## Direct calls inside this repository

These are **job-level `uses` relationships** in the [callable inventory](workflows/index.md). They are not inferred from similar job names or shared tools.

| Caller | Callee | When |
| --- | --- | --- |
| [NuGet](workflows/nuget-wrapper.md), [Internal NuGet](workflows/internal-nuget-wrapper.md), [App Packages](workflows/app-packages-wrapper.md) | [Master](workflows/master.md) | Each wrapper adapts its old contract and delegates the build. |
| The same three wrappers | [Wrapper Migration](workflows/wrapper-migration.md) | Separate job on events other than `pull_request`; not a build stage. |
| [OKF source sync](workflows/okf-source-sync.md) | [OKF source sync review](workflows/okf-source-sync-review.md) | After a non-preview publication that creates or updates a PR. |

These calls use relative workflow paths so the callee comes from the same commit. Other dependencies are different:

- [Connector Master](workflows/connector-master.md) owns its SDK pipeline; it is not a wrapper around Master. Both publish packages to Catalog without calling [Update Catalog Details](workflows/catalog-details.md).
- [Create Prerelease](workflows/create-prerelease.md) creates a tag in the **consumer**. A matching consumer `push.tags` workflow can then run. This is an event handoff, not another `uses` edge.
- [Create Release](workflows/create-release.md) is a `uses` entry point that a consumer's tag trigger calls. It creates only a GitHub release for an existing stable tag. [Master](workflows/master.md) reads release notes for its Catalog upload only if that release exists before the job runs.
- [Agent Marketplace](workflows/agent-marketplace.md) is a `uses` entry point with no caller in this repository. It calls only composite actions as steps and dispatches no workflow; its only handoffs are PRs on marketplace repositories and Skyline-AI. It creates only a GitHub release for an existing stable tag. [Master](workflows/master.md) reads release notes for its Catalog upload only if that release exists before the job runs.
- [Composite actions](actions/index.md) are called by **steps** inside jobs. They share logic such as SDK pinning, identity resolution, test-runner selection and quality summaries, not workflow-level permissions. For example, Master calls [unit-tests](actions/unit-tests.md), which calls [detect-test-runner](actions/detect-test-runner.md) and [run-unit-tests](actions/run-unit-tests.md). Ordinary production references in this repository use `@main`; the compiled agentic workflow records immutable action pins.

## Extension and retirement decisions

Add a new general solution scenario to Master, not a fourth redirect. Keep caller rewriting in the migration helper. The three deprecated wrappers still have callable YAML; a **retired** entry point does not.

The [2 November 2026 retirement guide](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/README.md#2-november-2026-workflow-retirement) names five removed files. `Automation Master Workflow.yml`, `Automation Master SDK Workflow.yml` and `Automation Master Legacy Workflow.yml` require SDK project migration and a move to Master. `Connector Master Legacy Workflow.yml` requires SDK conversion; direct users of `Connector Master SDK Workflow.yml` move to Connector Master and drop the internal `use-oidc` input.

## Repository-only workflows

These do not declare `workflow_call`; they are not consumer entry points.

| Workflow | Role |
| --- | --- |
| [Downstream Gate](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/workflows/Downstream%20Gate.yml) | Sets the PR's downstream test status according to the paths changed, subject to fork token restrictions. |
| [Test Downstream](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/workflows/Test%20Downstream.yml) | Coordinates consumer integration runs on maintainer commands or manual dispatch. The [testing guide](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/TESTING.md) owns the protocol. |
| [Test composite actions](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/workflows/Test%20composite%20actions.yml) | Smoke-tests the checked-out actions and their outputs, including idempotency where appropriate. |
| [Test maintenance scripts](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/workflows/Test%20maintenance%20scripts.yml) | Runs the Python maintenance-script tests on relevant changes. |
| [Test agentic workflows](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/workflows/Test%20agentic%20workflows.yml) | Recompiles each compiled agentic workflow with the gh-aw version recorded in its lock and fails on any difference. On same-repo, non-Dependabot PRs it also previews [OKF source sync](workflows/okf-source-sync.md) against a merged fixture PR with `preview: true`. Never hand-edit a `*.lock.yml` or its `github/gh-aw-actions/*` pins; regenerate it with the compiler. |
| [Update managed dependency versions](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/workflows/Update%20managed%20dependency%20versions.yml) | Every Monday proposes reviewed version bumps for listed stable AppPackageInstaller and DataMiner SDK releases (NuGet.org) and the non-deprecated stable `agent-marketplace-publisher` (GitHub Packages, read through OIDC). Manual runs default to a dry run. |
| [Upgrade agentic workflows](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/workflows/Upgrade%20agentic%20workflows.yml) | Weekly, upgrades compiled agentic workflows to the latest stable gh-aw release and refreshes changed composite action pins, in one review PR. Manual dispatch defaults to a dry run. The [testing guide](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/TESTING.md#upgrading-agentic-workflows) describes the script. |

Artifact and job names can be assertions in downstream tests. Treat renaming a published artifact as an interface change even when no `workflow_call` output changes.
