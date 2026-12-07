# Composite action catalog

These actions run as **steps inside a job**. For a consumer pipeline that needs Skyline tenant access, choose a [reusable workflow](../workflows/index.md); invoking a composite directly does not grant the workflow's permissions or Azure identity.

For example, after checking out a repository, a job can inspect its test configuration without building or running tests:

```yaml
steps:
  - uses: actions/checkout@v7
  - id: runner
    uses: SkylineCommunications/_ReusableWorkflows/.github/actions/detect-test-runner@main
  - if: steps.runner.outputs.mode == 'mtp'
    run: echo 'Microsoft.Testing.Platform selected'
    shell: bash
```

Each concept lists manifest inputs and step outputs. Optional inputs without a displayed default are empty. **Direct callers** are `uses:` references in this repository, excluding the [composite smoke-test workflow](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Test%20composite%20actions.yml); script reuse is noted separately. An absent local caller does not establish that an action is deprecated or unused elsewhere. Follow the caller's actual ref for the version it executes.

## Trust and configuration

- [guard-trigger](guard-trigger.md) - Reject the pull_request_target event before privileged work starts.
- [is-skyline-managed-org](is-skyline-managed-org.md) - Check a repository owner against the maintained Skyline organization allowlist.
- [resolve-oidc](resolve-oidc.md) - Select Azure identity parameters and tell the caller whether to attempt OIDC login.
- [load-secrets](load-secrets.md) - Load requested Key Vault values, then apply nonempty caller overrides to the job environment.
- [validate-inputs](validate-inputs.md) - Fail early when an enabled SonarCloud or Catalog check is missing a prerequisite.

## NuGet feed setup

- [add-github-nuget-source](add-github-nuget-source.md) - Register or update one owner's GitHub Packages NuGet source on the runner.
- [add-azure-nuget-source](add-azure-nuget-source.md) - Register or update one Azure Artifacts NuGet source on the runner.
- [setup-nuget-sources](setup-nuget-sources.md) - Configure the caller owner's GitHub Packages feed and, when selected, the Skyline Azure feeds.
- [setup-skyline-nuget-sources](setup-skyline-nuget-sources.md) - Configure restore across the two Skyline GitHub Packages feeds and the Skyline Azure feeds.

## Build and test

- [pin-dotnet-sdk](pin-dotnet-sdk.md) - Install the .NET SDK selected by the checkout and pin the fallback when no version is set.
- [update-global-json-sdks](update-global-json-sdks.md) - Align managed MSBuild SDK package versions in the checkout's global.json files.
- [detect-test-runner](detect-test-runner.md) - Read the root global.json and return the test runner to use.
- [run-unit-tests](run-unit-tests.md) - Run the already-built unit test projects in a solution with the selected test runner.
- [unit-tests](unit-tests.md) - Detect the checkout's test platform and run its unit tests in one step.
- [sonarcloud-status](sonarcloud-status.md) - Decide whether a project and branch need an initial SonarCloud analysis.
- [quality-gate-summary](quality-gate-summary.md) - Summarize test, analysis and validation outcomes and enforce the combined quality gate.

## Versioning and packaging

- [compute-next-version](compute-next-version.md) - Propose the next release or prerelease version from the highest final tag.
- [determine-version](determine-version.md) - Derive package, assembly and MSI version forms from the current Git ref.
- [remove-wix-projects](remove-wix-projects.md) - Strip WiX projects from the runner's solution for cross-platform CI.
- [partition-solution-projects](partition-solution-projects.md) - Make separate solution copies for ordinary projects, WiX installers and DataMiner packages.
- [sign-assemblies](sign-assemblies.md) - Preserve trusted embedded signatures and sign remaining loose build outputs once per distinct content.
- [package-debian](package-debian.md) - Build a separate Linux Debian package for each selected DxM project.

## Catalog and release administration

- [apply-catalog-identifiers](apply-catalog-identifiers.md) - Set Catalog item IDs in the package manifests selected by the caller.
- [apply-source-code-url](apply-source-code-url.md) - Fill empty source-code URL fields in CatalogInformation manifests.
- [notify-dataminer-dependabot](notify-dataminer-dependabot.md) - Notify DataMiner Dependabot of Catalog items that were successfully published.
- [references-parser](references-parser.md) - Validate the References line and change-type labels and render a review summary.
- [set-repo-type](set-repo-type.md) - Keep the repository's workflow-type custom property in sync with what it builds.

## Knowledge maintenance

- [okf-source-sync](okf-source-sync.md) - Detect source drift in an existing OKF bundle without generating or publishing documentation.

[Back to the bundle](../index.md).
