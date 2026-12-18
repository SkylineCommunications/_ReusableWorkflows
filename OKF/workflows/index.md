# Callable workflow catalog

## Active build and release workflows

- [Master Workflow](master.md) - Build and test a .NET solution and publish the packages its projects produce.
- [Connector Master Workflow](connector-master.md) - Validate an SDK-style DataMiner connector, build its protocol package and register tagged releases.
- [Update Catalog Details Workflow](catalog-details.md) - Update metadata, independently of publishing a package version.
- [Playwright Docker ACR Workflow](playwright-acr.md) - Build and push a .NET live-service test image to ACR. For Skyline repositories only.
- [Create Prerelease Workflow](create-prerelease.md) - Create a prerelease tag from an admin-reviewed fork PR head for a consumer's release workflow.
- [Create Release Workflow](create-release.md) - Create a published GitHub release for an existing stable version tag that has no release. It does not build or publish packages.
- [Agent Marketplace Workflow](agent-marketplace.md) - Validate a Skyline AI plugin or marketplace repository and, on an allowed publish trigger, open surgical PRs on marketplace repositories and the Skyline-AI `skyline-all` tracker.

## Active supporting workflows

- [Wrapper Migration Workflow](wrapper-migration.md) - Propose a PR in a caller to replace a deprecated wrapper with a direct Master call.
- [OKF source sync](okf-source-sync.md) - Preview or propose a documentation update for a merged source PR. The callable file is the compiled lock.
- [OKF source sync review](okf-source-sync-review.md) - Request review of a generated update from the eligible source PR author.

## Deprecated wrappers

- [NuGet Solution Master Workflow](nuget-wrapper.md) - Redirect to Master with NuGet.org as the publish destination.
- [Internal NuGet Solution Master Workflow](internal-nuget-wrapper.md) - Redirect to Master with the caller owner's GitHub Packages feed as the default.
- [DataMiner App Packages Master Workflow](app-packages-wrapper.md) - Translate legacy app package inputs and secrets for Master.

The [relationship map](../workflow-map.md) lists removed entry points and repository-only workflows separately. Neither group is callable. [Back to the bundle](../index.md).
