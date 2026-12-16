---
type: process
title: From a solution build to a published release
description: Trace validation, package construction, signing, artifact handoffs and tag-only publication in the two master pipelines.
status: draft
generated: {by: "process:github-copilot", at: "2026-12-04T14:08:38Z"}
sources:
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/43625e9d5dc054d8cf9655b3075a84e79e17fd11/.github/workflows/Master%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/43625e9d5dc054d8cf9655b3075a84e79e17fd11/.github/workflows/Connector%20Master%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/52d9e25b01f572c3cb627858d15024050d535852/.github/actions/determine-version/README.md
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/52d9e25b01f572c3cb627858d15024050d535852/.github/actions/pin-dotnet-sdk/README.md
---

# From a solution build to a published release

**Producing an Actions artifact is not publishing a release.** Both master workflows can build packages before a tag exists. Their publication jobs have separate prerequisites.

## General solutions

1. **Discover and version.** [Master](workflows/master.md) resolves one solution and inspects its projects for DataMiner SDK, WiX and NuGet packaging properties. It also checks whether the caller opted into Ubuntu packaging. Build jobs use the [repository SDK pin](actions/pin-dotnet-sdk.md). [Version determination](actions/determine-version.md) gives branch builds `0.0.<run-number>` and tagged builds the tag version, with separate assembly and MSI representations.
2. **Validate.** CI restores/builds the solution, runs unit tests and aggregates the quality result. NuGet validation, SonarCloud and DataMiner publish-token checks have different conditions. For example, Master skips Sonar analysis for fork PRs, Dependabot runs and Skyline-managed organizations, and validates the Catalog token for tagged DataMiner solutions.
3. **Package alongside CI.** Except on fork PRs and Dependabot runs, Windows builds ordinary projects first, signs eligible assemblies when OIDC is available, builds WiX installers, stages/verifies them, and then builds DataMiner package projects. Later stages suppress project-reference rebuilds so they do not overwrite signed inputs. Packages can include a software bill of materials (SBOM). When requested, Ubuntu separately builds one Debian package per listed project.
4. **Publish from the staged artifacts.** A tag alone is insufficient: consumers of Windows artifacts also depend on CI, Windows packaging and the relevant artifact being present.

| Actions artifact | Destination or use |
| --- | --- |
| `SignedNugetPackages` | Tag job pushes `.nupkg` files to the effective NuGet feed. |
| `SignedDataMinerPackages` | Tag job restores packaged outputs and publishes DataMiner projects to Catalog. |
| `SignedInstallers` | With MSI output and OIDC, DxM Storage publication targets `dev` and `qa` for prerelease tags and adds `prod` for stable tags. |
| `debian-package` | Contains the Ubuntu `.deb` files. It is not the MSI input to the DxM Storage job. |

`Signed` in an artifact name is a handoff convention, **not proof of a signature**: the Windows workflow has unsigned staging paths when OIDC is unavailable. The [workflow YAML](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/workflows/Master%20Workflow.yml) defines the actual checks.

## Connector releases

[Connector Master](workflows/connector-master.md) takes two paths after identity resolution. The quality job builds, tests, validates the protocol and compares revisions (`validatorResults`). In parallel, the package job produces `Connector Package`: non-tag builds use the protocol version plus `_B<run-number>`; tags use the tag name.

On branch events other than PRs, a separate job can generate and push Catalog metadata. On a tag, the quality job produces `SBOM`. Registration waits for both quality and package creation, downloads both artifacts, adds the SBOM to the `.dmprotocol`, conditionally signs it and uploads it to Catalog. This is separate from the independently callable [Catalog metadata updater](workflows/catalog-details.md).

## Other publishing paths

[Playwright ACR](workflows/playwright-acr.md) pushes an image when invoked; it has no built-in tag gate. [Create Prerelease](workflows/create-prerelease.md) creates a tag and leaves the build, destination and publishing permissions to the consumer's release workflow. Do not infer either behavior from Master's release rules. [Create Release](workflows/create-release.md) only records a GitHub release for an existing stable tag; it builds and publishes nothing.
