# \_ReusableWorkflows

Centralized GitHub Actions **reusable workflows** used by 2000+ Skyline
repositories. Caller repos reference one of the *master* workflows here so
that build, validation, packaging and publishing logic stays consistent
across the fleet and can be evolved in a single place.

## Master workflows

| Workflow                                                  | Purpose                                                                       |
| --------------------------------------------------------- | ----------------------------------------------------------------------------- |
| `Master Workflow.yml`                                     | Core CI/CD engine — build, validate, package, publish.                        |
| `Connector Master Workflow.yml`                           | SDK-style connector pipeline (validator, Sonar, packaging, Catalog).          |
| `Playwright Docker ACR Workflow.yml`                      | Skyline only: build and push Playwright .NET test images to Azure Container Registry. |
| `NuGet Solution Master Workflow.yml`                      | *(deprecated)* Thin redirect to `Master Workflow.yml` for public NuGet.       |
| `Internal NuGet Solution Master Workflow.yml`             | *(deprecated)* Thin redirect to `Master Workflow.yml` for internal NuGet.     |
| `DataMiner App Packages Master Workflow.yml`              | *(deprecated)* Thin redirect to `Master Workflow.yml` for app packages.       |
| `Update Catalog Details Workflow.yml`                     | Update Catalog metadata on release.                                           |
| `Create Prerelease Workflow.yml`                           | Admin-only `/create-prerelease` command for forked NuGet PRs.                 |
| `Create Release Workflow.yml`                             | Creates a `Release v{version}` GitHub release with generated notes for a stable version tag that has no release. |
| `okf-source-sync.lock.yml`                                | Copilot-assisted OKF updates for merged source PRs, with configurable PR reuse. |
| `okf-source-sync-review.yml`                              | Requests the original source PR author to review a generated OKF sync PR.      |
| `Agent Marketplace Workflow.yml`                          | Unified validation, staging, `skyline-all` pinning, and surgical PR publishing for Skyline AI plugins and marketplaces. |

### OKF source sync

The reusable Copilot workflow checks the changed files of a verified merged
PR, assesses the configured OKF bundle, and opens a draft update PR when
needed. `target-branch` defaults to `main` and selects the source PR base,
the source snapshot branch, and the base for new and existing sync drafts.
Use a literal branch name such as `develop` or `release/1.2`. Each segment
must start with a letter, digit, or underscore and contain only ASCII letters,
digits, underscores, dots, or hyphens. `HEAD`, `..`, segment endings of `.` or
`.lock`, consecutive hyphens, a trailing hyphen, and names longer than 128
characters are not supported.
`okf-root` defaults to `OKF` and selects the tracked bundle directory for both
detection and publication. Use a literal, case-sensitive repository-relative
path, such as `docs` or `docs/knowledge`, with no glob or dot segments.
Neither input requires Central Knowledge System registration.

Set `pr-mode` to `per-pr` (default) for one update PR per source PR,
or `single` to add changes to an existing draft update PR. Repeated runs for
the same source PR reuse its open update PR in either mode.

The workflow queues runs per repository, limits published changes to `<okf-root>/**`,
and does not force-push or fall back to another PR if an update fails. It
selects only same-repository `github-actions[bot]` drafts with the generated
branch prefix and workflow marker; ambiguous or modified identities and
drafts with changes outside the selected bundle fail closed.
Existing update PRs created with other credentials need manual
resolution before enabling this workflow. The agent reports conflicts or
insufficient evidence instead of overwriting changes. `preview` defaults to
`true`; set it to `false` to publish. The publisher blocks protected
filenames such as `README.md`, except the collection ledger at `<okf-root>/README.md`.

For example, a caller with a `docs/` bundle on `develop` can run on merged
same-repository PRs:

```yaml
on:
  pull_request:
    types: [closed]
    branches: [develop]

jobs:
  sync:
    if: github.event.pull_request.merged && github.event.pull_request.head.repo.full_name == github.repository
    uses: SkylineCommunications/_ReusableWorkflows/.github/workflows/okf-source-sync.lock.yml@main
    permissions:
      actions: read
      contents: write
      id-token: write
      issues: write
      pull-requests: write
      copilot-requests: write
    with:
      source-pr: ${{ github.event.pull_request.number }}
      okf-root: docs
      target-branch: develop
      pr-mode: single
      preview: false
```

For the default `main` + `OKF/` setup, set the trigger branch to `main` and
omit `okf-root` and `target-branch`. To cover fork PRs, use a trusted push
trigger on the target branch instead. Resolve and
verify the associated merged PR before supplying `source-pr`; do not infer it
from the merge actor. Only configure a trusted target branch. Grant Copilot
access to the caller's Actions token. Grant every permission in the
example: a caller that grants fewer than the compiled jobs request fails at
startup. `id-token: write` lets gh-aw request a short-lived OIDC token; it
grants no repository access. The generated workflow admits
actors with repository write, maintain, or admin access; other actors,
including automation identities without those permissions, are not guaranteed
to start the agent. The generated workflow uses
`GITHUB_TOKEN` by default, needs Python and network access for the pinned
front-matter parser dependency, and requires the caller to allow Actions to
create pull requests. PRs created with `GITHUB_TOKEN` do not normally trigger
other workflows. It requests review from the merged PR's eligible author;
it never assigns users. Its compiled lock file is regenerated with
`gh aw compile okf-source-sync --strict` using the gh-aw version recorded as
`compiler_version` in its first line. Do not edit the lock or its action pins
by hand; `Upgrade agentic workflows.yml` proposes upgrades weekly, and
`Test agentic workflows.yml` recompiles the lock on every PR and previews it
end to end (see [TESTING.md](TESTING.md#agentic-workflows)).

### OKF source-sync reviewer follow-up

Keep the `workflow_run` trigger in the caller repository, then delegate the
trusted reviewer request to the shared workflow:

```yaml
name: Request OKF source-sync review

on:
  workflow_run:
    workflows:
      - OKF source sync
    types:
      - completed

jobs:
  request-review:
    permissions:
      contents: read
      pull-requests: write
    uses: SkylineCommunications/_ReusableWorkflows/.github/workflows/okf-source-sync-review.yml@main
```

The called workflow only acts after a successful run, matches the generated
PR to that exact workflow run, validates the referenced merged source PR and
author, and requests review idempotently. It never assigns users. Callers must
grant `pull-requests: write`; the called workflow cannot elevate permissions
provided by the caller. If using this companion trigger with a nondefault
`target-branch`, pass the same branch as `with.base-branch`. The sync workflow's
direct reviewer call already forwards the configured branch.

## Internal / maintenance workflows

These workflows are not intended to be called from regular caller repos. They
support development of `_ReusableWorkflows` itself or run automatically from
the legacy wrappers.

| Workflow                                                  | Purpose                                                                       |
| --------------------------------------------------------- | ----------------------------------------------------------------------------- |
| `Test Downstream.yml`                                     | Repo-local: runs the downstream battery for `/test`, `/test-all`, or a manual `main` dispatch without a PR; prepares linked Copilot tasks with `/prepare-downstream-fixes`. See [TESTING.md](TESTING.md). |
| `Downstream Gate.yml`                                     | Repo-local: sets the `downstream-tests` commit status on every PR — *pending* when reusable workflows or composite actions are touched, *success (n/a)* otherwise. |
| `Wrapper Migration Workflow.yml`                          | Opens a PR migrating callers off the deprecated redirecting wrappers. Called automatically by those wrappers; can also be dispatched standalone. |
| `Update managed dependency versions.yml`                  | Checks listed stable AppPackageInstaller and DataMiner SDK releases on NuGet.org and non-deprecated stable `agent-marketplace-publisher` releases on GitHub Packages every Monday, and creates or updates one review PR. Manual dispatch defaults to dry-run mode but can opt into PR creation from the default branch. |
| `Upgrade agentic workflows.yml`                           | Upgrades compiled agentic workflows to the latest stable gh-aw release and refreshes changed composite action pins every Monday, in one review PR. Manual dispatch defaults to dry-run mode. See [TESTING.md](TESTING.md#upgrading-agentic-workflows). |
| `Test agentic workflows.yml`                              | Repo-local: recompiles agentic workflows with their recorded gh-aw version and previews the OKF source sync on PRs. |

## Using master workflows

The entry point for most caller repositories is `Master Workflow.yml`.
`Connector Master Workflow.yml` directly runs the SDK-style connector pipeline.
Automation solutions use `Master Workflow.yml` after migration to
`Skyline.DataMiner.Sdk` projects; see the [retirement guidance](#2-november-2026-workflow-retirement).

### Example: generic solution pipeline (`Master Workflow.yml`)

Project discovery, CI builds and unit tests, and Windows and Ubuntu packaging
use [`pin-dotnet-sdk`](.github/actions/pin-dotnet-sdk/README.md) to install the
SDK requested in the checkout's root `global.json`. If `sdk.version` isn't set,
the action installs and pins stable .NET 10. It does not change project target
frameworks.

If the solution is at `src/MySolution.sln`, pass just the file name to
`solution-filter-name`. The workflow searches for that name recursively.

```yaml
name: CI

on:
  pull_request:
  push:

jobs:
  ci:
    uses: SkylineCommunications/_ReusableWorkflows/.github/workflows/Master Workflow.yml@main
    with:
      solution-filter-name: MySolution.sln
      sonarcloud-project-name: my-org_my-repo
    secrets: inherit
```

### SonarCloud analysis

Setting `sonarcloud-project-name` (`sonarCloudProjectName` for Connector Master)
turns on SonarCloud analysis. Repositories owned by a
[Skyline-managed organization](.github/actions/is-skyline-managed-org/managed-orgs.txt)
always skip it, even when the input is set, and don't load the `sonar-token`
Key Vault secret. If the input is still set in those repositories, the run
shows a warning that it can be removed. Master Workflow also skips the
analysis for Dependabot runs and fork pull requests.

### Publishing NuGet packages to Azure Artifacts

For a release tag, set `nuget-push-source` to the HTTPS URL from Azure Artifacts'
**Connect to feed → dotnet** page. Pass a PAT from the feed's organization as
the existing `NUGET_API_KEY` secret:

```yaml
    with:
      nuget-push-source: https://pkgs.dev.azure.com/example/project/_packaging/feed/nuget/v3/index.json
    secrets:
      NUGET_API_KEY: ${{ secrets.AZURE_ARTIFACTS_PUBLISH_PAT }}
```

For an organization-scoped feed, omit the `project/` segment. The PAT needs
**Packaging (Read & write)** scope and its owner needs **Feed Publisher
(Contributor)** or higher on the feed. The workflow uses the PAT to authenticate
the package source; Azure's required `--api-key` is only a placeholder. No
caller-side NuGet configuration is needed, and the workflow does not fall back
to a GitHub token for `https://pkgs.dev.azure.com/` feeds. The default destination
remains the calling repository owner's GitHub Packages registry.

### Preserving already-signed assemblies

Before building WiX installers or DataMiner packages, the Windows packaging
job uses [`sign-assemblies`](.github/actions/sign-assemblies/README.md) to
preserve DLLs and EXEs with a valid **embedded Authenticode signature from any
Windows-trusted signer**, including third-party publishers. This is automatic;
no caller input is required. Unsigned outputs are still signed once per unique
file content and copied back over their duplicates. Invalid signatures and
verification errors stop the step instead of silently bypassing signing.

The action reports preserved files through `files-skipped`. This reduces
redundant Key Vault requests, but does not coordinate rate limits across runs.
MSI signing, NuGet package signing (including recursive signing inside
packages), and DataMiner package signing are unchanged.

### Prerelease from a fork PR

Install a thin `issue_comment: created` caller on the repository's default
branch. It must pass the existing release workflow filename to
`Create Prerelease Workflow.yml`, pass a repository secret named
`PRERELEASE_TAG_TOKEN`, and grant `contents: read` and `pull-requests: write`
to the job's `GITHUB_TOKEN`. Create a user-owned PAT with `Contents: write`
access only to the participating repositories. Its owner must be allowed by
every applicable tag-creation ruleset (including organization rulesets); the
PAT must be authorized for the organization. Missing credentials fail closed.
The release workflow must have a `push.tags` trigger matching the requested
tag and be available at the PR head. See the caller workflows in the CICD NuGet repositories for
the complete example and their internal GitHub Packages routing.

```yaml
name: Create prerelease from PR
on:
  issue_comment:
    types: [created]
jobs:
  create-prerelease:
    if: github.event.issue.pull_request && startsWith(github.event.comment.body, '/create-prerelease ')
    permissions:
      contents: read
      pull-requests: write
    uses: SkylineCommunications/_ReusableWorkflows/.github/workflows/Create Prerelease Workflow.yml@main
    with:
      release-workflow: release.yml
    secrets:
      PRERELEASE_TAG_TOKEN: ${{ secrets.PRERELEASE_TAG_TOKEN }}
```

Configure the existing release caller to select the GitHub Packages source
and a `packages: write` token for `-internal.` tags, keeping the normal
NuGet.org source and key for other tags. This command uses its tag-push path.
It accepts any SemVer prerelease suffix, such as `1.2.3-beta.2`. Check the
caller's tag filter and publishing destination before using another suffix:
non-internal tags may publish to NuGet.org.

An administrator comments `/create-prerelease 1.2.3-internal.4` on an open fork
PR. The command uses the **current** PR head and requires an unused version tag,
then tags that commit in the upstream repository without merging the PR. It
does not inspect PR checks; the admin is responsible for reviewing and
approving the current head before commenting. The command does not accept a
reviewed SHA. It creates the tag with the PAT so the existing tag-push release
workflow starts automatically; it does not dispatch a second run. Internal
NuGet packages go to GitHub Packages
only when the caller's release workflow routes `-internal.` tags there; the
shared Master Workflow does not infer the destination from the version.

The command does not restrict manual tags or manual dispatches. Release jobs
run code and workflow YAML from the approved fork commit using their usual
publishing credentials; other tag-only side effects, including Catalog uploads
where configured, still occur. Failed or stale requests do not move existing
tags. A tag left by a late failure must be inspected and recovered manually;
use a new version for a new request rather than retrying an already-created tag.

### GitHub release from a version tag

`Create Release Workflow.yml` creates a published release named
`Release v{version}` with GitHub-generated notes when a stable version tag has
no release yet. Grant the job `contents: write`:

```yaml
name: Create release

on:
  push:
    tags:
      - "[0-9]+.[0-9]+.[0-9]+"

jobs:
  release:
    permissions:
      contents: write
    uses: SkylineCommunications/_ReusableWorkflows/.github/workflows/Create Release Workflow.yml@main
```

To create the release only after a successful publish, add the job to the
existing tag-triggered CI caller instead, with `needs: <CI job>` and
`if: github.ref_type == 'tag'`. To backfill an existing tag, pass it as the
`tag` input, for example from a `workflow_dispatch` input.

- Only stable tags such as `1.2.3` or `v1.2.3` (two to four numeric parts)
  get a release. Tags containing `-` (prereleases, including `-internal.`) are
  skipped; other tags are skipped with a warning.
- An existing release or draft for the tag is left untouched. To write the
  notes yourself, create a draft for the tag before pushing it, or edit the
  generated release afterwards.
- The tag must already exist; the workflow never creates or moves tags.
- The release becomes **Latest** only when its version is higher than every
  published stable release, so maintenance-line tags don't take the badge.
- Generated notes follow the repository's `.github/release.yml`, if present.
- The release is created with `GITHUB_TOKEN`, so it doesn't trigger `release`
  workflows. Tags pushed with `GITHUB_TOKEN` don't trigger this workflow either.
- Master Workflow's Catalog upload uses the release notes only if the release
  exists before that job runs.

### Agent marketplace publishing

`Agent Marketplace Workflow.yml` validates a Skyline AI plugin repository on
pull requests and pushes, and opens marketplace PRs when a release is
published. Skyline-managed repositories get OIDC and Key Vault access
automatically, so callers don't pass secrets:

```yaml
name: Agent marketplace

on:
  pull_request:
  push:
    branches: [main]
  release:
    types: [published]

jobs:
  marketplace:
    permissions:
      contents: read
      id-token: write
      packages: read
    uses: SkylineCommunications/_ReusableWorkflows/.github/workflows/Agent Marketplace Workflow.yml@main
    with:
      marketplaces: internal
```

- Only `published` release events open PRs; other release actions only
  validate. Filter on `types: [published]` to avoid those extra runs.
- A `workflow_dispatch` with `confirm: publish` and `dry_run: false` must run
  from the default branch (`refs/heads/<default>`). Tags and other branches
  are rejected before any secrets are loaded.
- Fork pull requests have no Key Vault access and install the publisher with
  `github.token`. The `agent-marketplace-publisher` package must grant the
  caller repository read access under **Manage Actions access**.
- Publication jobs for the same destination branch run one at a time instead
  of racing. The last job to run wins, so check the marketplace PR when
  releases overlap or an older release is re-run.

### Example: with OIDC override and catalog identifier mappings

```yaml
jobs:
  ci:
    uses: SkylineCommunications/_ReusableWorkflows/.github/workflows/Master Workflow.yml@main
    with:
      solution-filter-name: MySolution.sln
      sonarcloud-project-name: my-org_my-repo
      oidc-client-id: ${{ vars.OIDC_CLIENT_ID }}
      oidc-tenant-id: ${{ vars.OIDC_TENANT_ID }}
      oidc-subscription-id: ${{ vars.OIDC_SUBSCRIPTION_ID }}
      override-catalog-identifiers: |
        Connector/CatalogInformation/manifest.yml=12345678-1234-1234-1234-123456789abc
    secrets: inherit
```

### Example: SDK connector pipeline (`Connector Master Workflow.yml`)

The quality gate and connector package creation jobs also use
[`pin-dotnet-sdk`](.github/actions/pin-dotnet-sdk/README.md).

```yaml
jobs:
  ci:
    uses: SkylineCommunications/_ReusableWorkflows/.github/workflows/Connector Master Workflow.yml@main
    with:
      sonarCloudProjectName: my-org_my-connector
      # Only needed when the repository contains more than one solution.
      # SDK-style connectors only; accepts a .sln or .slnx file name.
      # solution-filter-name: MyConnector.sln
    secrets: inherit
```

Existing SDK-style Connector Master callers keep the same workflow reference,
inputs, secrets, and `quality_gate` output. OIDC is resolved in the workflow
before validation, packaging, and Catalog jobs; there is no SDK/Legacy dispatch.

### SDK connector compare exception

To skip compare-based quality checks for SDK connector revisions, set the
optional `skip-connector-compare` secret in the `kv-master-cicd-secrets` Azure
Key Vault to the exact `Name:Version` from each solution's `protocol.xml`.
Separate multiple entries with `|`, for example
`My Connector:2.0.0.7|Other Connector:1.0.0.3`. A single `Name:Version` still
works. Matching is case- and whitespace-sensitive, so do not add spaces around
the separator. OIDC is required. A missing or nonmatching secret does not
change the quality gate. A Key Vault lookup error produces a warning without
granting an exception; all normal validation and compare checks remain
mandatory, so an otherwise clean build can still pass.

The validator and compare commands still run; only compare-dependent gate
failures are waived. Validation results are required, and critical issues still
fail the gate, as do major or minor issues for an initial version without a
previous revision. Unit tests and SonarCloud are unaffected. The summary
identifies the skipped compare checks and Major Change Checker. Remove the
entry when an exception is no longer needed, or remove the secret when no
exceptions remain.

### 2 November 2026 workflow retirement

The cutover removes these entry points rather than retaining redirect wrappers:

| Removed workflow | Migration |
| --- | --- |
| `Automation Master Workflow.yml` | Convert the solution to `Skyline.DataMiner.Sdk` projects and call `Master Workflow.yml`. |
| `Automation Master SDK Workflow.yml` | Convert the solution to `Skyline.DataMiner.Sdk` projects and call `Master Workflow.yml`. |
| `Automation Master Legacy Workflow.yml` | Convert the solution to `Skyline.DataMiner.Sdk` projects and call `Master Workflow.yml`. |
| `Connector Master Legacy Workflow.yml` | Convert the connector to SDK-style projects and call `Connector Master Workflow.yml`. |
| `Connector Master SDK Workflow.yml` | Call `Connector Master Workflow.yml`, which now owns the SDK pipeline directly. |

Legacy connectors are no longer supported by Connector Master. Direct callers
of the former Connector SDK entry point must remove its internal `use-oidc`
input; Connector Master resolves OIDC from the owner and optional OIDC ID inputs.

For Automation, changing only the workflow filename is not sufficient: migrate
the projects and review the [Master Workflow contract](.github/workflows/Master%20Workflow.yml).
Use `sonarcloud-project-name` instead of `sonarCloudProjectName`. When explicitly
passing secrets, use `SONAR_TOKEN`, `DATAMINER_TOKEN`, and `AZURE_TOKEN` instead
of `sonarCloudToken`, `api-key`, and `azureToken`. Remove the obsolete metadata
inputs (`referenceName`, `runNumber`, `referenceType`, `repository`, `owner`).

Example after migrating an Automation solution:

```yaml
jobs:
  ci:
    uses: SkylineCommunications/_ReusableWorkflows/.github/workflows/Master Workflow.yml@main
    with:
      sonarcloud-project-name: my-org_my-automation
    secrets: inherit
```

Before merging the removal, follow the [battery rollout order](TESTING.md#2-november-2026-retirement-rollout).

### OIDC boundary (Skyline tenant)

For Skyline-managed Azure OIDC and Key Vault access, the workflow entry point
must be a reusable workflow in this repository (`.github/workflows/*`).

- Supported: caller repo uses `SkylineCommunications/_ReusableWorkflows/.github/workflows/<workflow>.yml@<ref>`.
- Not supported: caller repo directly uses `SkylineCommunications/_ReusableWorkflows/.github/actions/<action>@<ref>` and expects Skyline tenant OIDC to succeed.

This boundary is enforced by Skyline's federated credential subject restriction
on `job_workflow_ref` and applies specifically to Skyline's tenant setup.
External callers using their own OIDC/federated credentials follow their own
subject restrictions.

For implementation details and action-level usage, see
[.github/actions/README.md](.github/actions/README.md).

## Playwright Docker ACR Workflow

**Do not use this workflow outside Skyline.** It packages .NET `LiveServiceTesting` test projects as Docker images and pushes them to Skyline's Azure Container Registry. Skyline's OIDC login does not require callers to pass registry credentials.

For Skyline caller setup, see the [quick start](https://github.com/SkylineCommunications/platform-delivery-deployments/blob/main/templates/playwright-docker-acr/README.md) and [deployment templates](https://github.com/SkylineCommunications/platform-delivery-deployments/tree/main/templates/playwright-docker-acr).

## Composite actions

The master workflows above are built on a small set of **shared composite actions** living under [`.github/actions/`](.github/actions). They handle cross-cutting concerns (trigger guarding, OIDC resolution, Key Vault secret loading, NuGet feed setup, input validation, test-runner detection, unit-test execution, catalog manifest rewriting, central-SDK version pinning). See [.github/actions/README.md](.github/actions/README.md) for the catalog and authoring conventions.

---

## Wrapper Migration — automatic on legacy redirecting wrappers

`Wrapper Migration Workflow.yml` is a reusable workflow that rewrites a
caller repo's CI wrapper file(s) from one of the **legacy redirecting**
master workflows to call `Master Workflow.yml` directly, and opens a PR
with the change.

The three legacy wrappers are thin redirects that internally just call
`Master Workflow.yml` with renamed inputs / secrets:

- `NuGet Solution Master Workflow.yml`
- `Internal NuGet Solution Master Workflow.yml`
- `DataMiner App Packages Master Workflow.yml`

Each of those wrappers now also calls `Wrapper Migration Workflow.yml`
on non-PR invocations (branch/tag push, `workflow_dispatch`, schedule)
so that any repo still using the wrapper organically discovers a
migration PR the next time CI runs on a push. The rewrite is mechanical
(rename `with:` / `secrets:` keys, swap the `uses:` reference, drop
obsolete passthrough inputs like `referenceName`/`runNumber`/...), so
the workflow performs it directly instead of delegating to the Copilot
coding agent.

### Trigger gating

The `request_wrapper_migration` job in each legacy wrapper only fires
when:

```yaml
if: github.event_name != 'pull_request'
```

This avoids opening duplicate migration PRs on every PR run and keeps
the migration limited to branch/tag pushes and manual dispatches. The
migration workflow is also idempotent as a second line of defense.

### What it does

1. The legacy wrapper workflow runs `master_workflow:` as before.
2. In parallel, `request_wrapper_migration:` calls
   `Wrapper Migration Workflow.yml` with the appropriate
   `wrapper-kind` (`nuget` / `internal-nuget` / `app-packages`).
3. The migration workflow checks for an open PR with the
   `wrapper-migration` label or a `chore/wrapper-migration-<kind>`
   branch. If one exists, it skips.
4. Otherwise it checks out the caller, rewriting any job whose `uses:` points at
   the legacy wrapper. URL-encoded `uses:` values and pinned git refs
   (`@main`, `@1.2.3`, `@<sha>`) are preserved.
5. If the rewrite produced changes, it opens a PR titled
   `chore: migrate wrapper to call Master Workflow.yml directly` on
   branch `chore/wrapper-migration-<kind>` with label
   `wrapper-migration`.

For repos in the `SkylineCommunications` organization the rewriter
also **drops `SONAR_TOKEN` and `AZURE_TOKEN`** from the migrated
`secrets:` block, because `Master Workflow.yml` already fetches those
from Azure Key Vault via OIDC for Skyline repos. Other secrets
(`NUGET_API_KEY`, `DATAMINER_TOKEN`,
`OVERRIDE_CATALOG_DOWNLOAD_TOKEN`) are kept.

### Guarantees

- **No direct writes to `main`.** Always opens a PR.
- **Idempotent.** Skips if an open PR with the `wrapper-migration`
  label, or a PR from `chore/wrapper-migration-<kind>`, already exists.
- **Scoped per-job.** Only rewrites jobs whose `uses:` references the
  legacy file for the requested kind, so files mixing multiple
  wrappers stay correct.
- **Round-trip YAML.** Uses `ruamel.yaml` so comments and (most)
  formatting in the caller's workflow are preserved.

### Required setup — migration token

The default `GITHUB_TOKEN` **cannot** push commits that modify files
under `.github/workflows/`; GitHub rejects the push unless the token
carries the `workflows` scope. The migration workflow therefore needs a
user-owned token.

The token is retrieved from **Azure Key Vault via OIDC**. The workflow
logs in to Azure and reads `reusable-workflows-token` from
`kv-master-cicd-secrets`. The secret must be a user-owned PAT (or
fine-grained token) with `contents: write`, `pull-requests: write`,
`issues: write`, and **`workflows`** scope on target repos.

For repos in the `SkylineCommunications` organization the OIDC
parameters are auto-defaulted, so no extra setup is required from
caller repos beyond `secrets: inherit`. External callers must
configure their own OIDC + Key Vault setup to provide the token.

If no token is available, the rewrite is computed and the diff is
printed in the job log but no PR is opened (a warning is emitted).
Maintainers can apply the change manually.

### Standalone use (optional)

The workflow can also be called directly (e.g. one-shot sweep across
the fleet on a schedule):

```yaml
jobs:
  Migration:
    uses: SkylineCommunications/_ReusableWorkflows/.github/workflows/Wrapper Migration Workflow.yml@main
    with:
      wrapper-kind: nuget   # or internal-nuget, or app-packages
      dry_run: true         # recommended for the initial pilot
```

### Inputs

| Input | Type | Default | Description |
| --- | --- | --- | --- |
| `wrapper-kind` | string | — | One of `nuget`, `internal-nuget`, `app-packages`. Drives the rename map. |
| `dry_run` | boolean | `false` | Log the planned diff without opening a PR. |
| `debug` | boolean | `false` | Verbose logging in the rewrite script. |
| `use-oidc` | string | `false` | When `'true'`, log in to Azure and pull the migration token from Key Vault. |
| `oidc-client-id` / `oidc-tenant-id` / `oidc-subscription-id` | string | — | Azure OIDC parameters (auto-defaulted for `SkylineCommunications`). |
