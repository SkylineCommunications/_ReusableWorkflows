# Downstream integration-test battery

How changes to the reusable workflows in this repository are integration-tested
against real consumer repositories before they reach the fleet.

## What a green battery means

> When the complete battery passes for a PR, existing consumers, supported
> inputs, the important execution contexts (branch, stable and prerelease
> tags, pull_request), failure behavior, and the critical side effects
> (packages, artifacts, catalog registrations) of the reusable workflows
> still work.

## Architecture

```mermaid
flowchart TD
    PR[PR in _ReusableWorkflows] -->|on: pull_request| Gate["Downstream Gate.yml<br/>posts commit status 'downstream-tests'<br/>pending (mapped consumers affected) or success (n/a)"]
    PR -->|maintainer comments /test| TD["Test Downstream.yml (runs from main)"]
      MAIN["manual workflow_dispatch on main"] -->|test-all, no source PR| TD
      PR -->|maintainer comments /prepare-test| MANUAL["Create/update per-PR tag<br/>test-pr-&lt;number&gt;<br/>with self-consistent action refs"]
    TD -->|1. map changed workflows, agentic sources and composite actions| MAP[DOWNSTREAM_MAP]
      TD -->|2. force-push tag from PR head or main| TAG[(test-downstream tag)]
    TD -->|3. repository_dispatch<br/>pr_number, head_sha, tag_sha, correlation_id| RCV[pr-regression.yml receivers]
    RCV -->|verify-tag: ls-remote vs tag_sha| TAG
    RCV --> REG["BOOST-DailyRegression<br/>regression.yml (BRANCH + RELEASE)<br/>run-and-monitor.yml (single run)"]
    REG -->|gh workflow run -f correlation-id| CALLERS["scenario callers @test-downstream<br/>+ verify jobs"]
    TD -->|4. poll by correlation, ≤90 min| RCV
    TD -->|5. sticky PR comment + final commit status| PR
   TD -->|5. Actions summary for manual runs| SUMMARY[Actions run summary]
```

- **Gating**: `downstream-tests` is a commit status on the PR head SHA. Every
  push resets it (the gate re-runs), so a stale green can never carry over.
  Configured as a required check, a PR touching `.github/workflows/**` or
  `.github/actions/**` cannot merge without a passing `/test` battery.
- **Correlation**: the orchestrator's `correlation_id` flows into every
  dispatched run's `run-name`. Monitors locate runs by that id — never "the
  most recent run" — so concurrent activity cannot cross-attribute results.
- **Serialization**: `Test Downstream.yml` uses a queued concurrency group and
  holds it for the full battery, keeping the mutable `test-downstream` tag
  stable. Receivers additionally verify the tag SHA against the dispatch
  payload and fail closed if another battery overwrote it.
- **Fork PRs** remain blocked until a write-access maintainer reviews the exact
   head and comments `/test <40-character-head-sha>` or
   `/test-all <40-character-head-sha>`. The command fetches the server-side PR
   ref and fails unless the supplied, API, and fetched SHAs all match.

## Preparing a ref for manual testing

Comment `/prepare-test` on an internal PR to create or update a persistent
`test-pr-<number>` tag without starting the downstream battery. For a fork PR,
review the exact head and comment `/prepare-test <40-character-head-sha>`.
The command requires write access to the repository.

The tag points to a synthetic commit based on the verified PR head. The
orchestrator builds it directly from Git objects without checking out PR
files. Ordinary workflows and composite actions use `@test-pr-<number>` for
same-repository composite actions instead of loading them from `main`.
Compiled GitHub Agentic Workflows (`*.lock.yml`) keep those actions pinned to an immutable SHA: the
test snapshot containing the repinned nested actions. Their `uses:` entries
and gh-aw action manifest are updated together. The Markdown source, source
hashes, third-party pins, and production refs are unchanged.

Use the generated ref from a manual caller, for example:

```yaml
jobs:
   CI:
      uses: SkylineCommunications/_ReusableWorkflows/.github/workflows/Master Workflow.yml@test-pr-123
```

The workflow posts the exact ref and commit SHA on the PR. Run `/prepare-test`
again after an internal PR changes, or review the new fork head and run
`/prepare-test <new-head-sha>`; this force-updates that PR's tag. Each PR has
its own tag, so preparing a manual ref does not move or interfere with the
shared `test-downstream` tag used by the integration-test battery.

For an agentic workflow, call its compiled `*.lock.yml` at `@test-pr-<number>`
from a manual caller in an approved test repository. For OKF source sync in
this repository, `Test agentic workflows.yml` already runs a preview on the PR
(see [Agentic workflows](#agentic-workflows)); use a test ref only to preview
it from another repository, with a merged fixture PR and `preview: true` so
the workflow does not publish.
Compile the Markdown with `gh aw compile` and commit the generated lock before
requesting a test ref. Tag preparation validates the action pins; it does not
recompile the workflow, bypass gh-aw freshness checks, or run the agent.

## Preparing downstream fix pull requests

When a reusable-workflow change requires edits to one or more battery repos,
a maintainer with write access can comment on the source PR:

```text
/prepare-downstream-fixes
### SkylineCommunications/BOOST-DailyRegression-SharedLibrary
- Assert the added signing output in the SharedLibrary verify job.
- Preserve the existing unsigned-file deduplication assertions.
### SkylineCommunications/BOOST-DailyRegression-MasterWorkflow
- Assert the expected installer contents in the WiX and mixed scenarios.
- Retain the existing artifact assertions.
```

The first line must match exactly. Add one level-3 heading (`###`) containing
the full `owner/repository` name for each repository that needs edits, followed
by its own nonempty acceptance criteria. Use only repositories needing actual
changes, not every consumer of the same workflow or repositories needing only
compatibility validation; use `/test` for that validation. Repository names
mentioned inside acceptance criteria do not select additional targets.

The command validates every selected repository against `DOWNSTREAM_MAP` and
the PR's affected workflows, including compiled agentic workflows whose
Markdown source or composite actions changed. Missing or malformed
sections, duplicate targets, unknown repositories, and repositories unaffected
by the PR fail the entire plan before downstream changes. The old unscoped
bullet-list format is rejected rather than broadcast to all mapped consumers.
Each selected repository receives only its own acceptance criteria in a linked
`downstream-fix` issue, assigned to `copilot-swe-agent[bot]`. Each assignment
starts an independent Copilot session; review and merge the resulting pull
requests separately.

Task identity combines the source PR, downstream repository, and normalized
per-repository criteria. Retrying identical criteria reuses the matching open
task without restarting an existing Copilot assignment. If an earlier
assignment failed and the task is still unassigned, assignment is retried.
If that task is closed, the command reports it as closed without reopening or
reassigning it. New criteria create a separate task, even at the same source
head SHA or when an earlier task is still open. Keep criteria unchanged when
retrying a request; change them only when intentionally requesting new work.
Completed earlier fixes therefore do not block later fixes on the same PR.

The command never pushes to a downstream branch, merges a pull request, or
executes content from the source PR. The source PR title is not copied into
Copilot's task; only maintainer-authored per-repository criteria and allowlisted
workflow names are forwarded. Every run appends an audit summary to the source
PR. A partial failure leaves successfully created tasks intact and fails the run.

Configure `DOWNSTREAM_ISSUES_TOKEN` in `_ReusableWorkflows` before enabling the
command. Copilot issue assignment requires a user-to-server token. Use a
fine-grained user PAT scoped only to the repositories in `DOWNSTREAM_MAP`, with
metadata read and **Actions, Contents, Issues, and Pull requests: read and
write**. A GitHub App installation token is not supported for this operation.
Keep this credential separate from `DOWNSTREAM_PAT` and do not grant
administration access.

Copilot coding agent must be enabled and assignable in every target repository.
If assignment is unavailable, the downstream issue remains as an auditable
manual task and the orchestration run reports a failure. Because
`issue_comment` loads the workflow and script from the default branch, format
and retry changes take effect only after merging there, not by pushing them to
the source PR. Do not use the new format while the default branch still runs
the old broadcast implementation.

## Downstream repositories

| Repository | Exercises | Key assertions |
| --- | --- | --- |
| `BOOST-DailyRegression-Connector-SDK` | SDK-only Connector Master, BRANCH + RELEASE | `Connector Package` + `validatorResults` artifacts; on tags `SBOM` + catalog registration job |
| `BOOST-DailyRegression-InternalNuGet` | Internal NuGet wrapper → Master Workflow; Wrapper Migration (dry run) | `SignedNugetPackages` artifact; on tags `Push NuGet Packages` job; migration rewrite/idempotency matches repo state |
| `BOOST-DailyRegression-Skyline.DataMiner.Sdk` | App Packages wrapper → Master Workflow; Update Catalog Details | `SignedDataMinerPackages`; on tags `Upload to Catalog` job; `Catalog Details` artifact contains manifests |
| `BOOST-DailyRegression-SharedLibrary` | Master Workflow direct (modern inputs), ProjectReference build order, signing dedup | `SignedDataMinerPackages`; signing dedup summary present with duplicates > 0 (Azure 429 guard); on tags catalog upload |
| `BOOST-DailyRegression-MasterWorkflow` | Master Workflow feature matrix: NuGet path, multi-package + `override-catalog-identifiers`, `.slnf` filtering, `dxm-projects-ubuntu` (.deb), WiX branch and prerelease, mixed DataMiner/NuGet/WiX `.slnx`, recursive `global.json` SDK updates, `pull_request` event (synthetic PR), no-filter negative | deep assertions incl. nupkg names, manifest ids, `.deb`, mixed package artifacts, prerelease `dev`/`qa` publication with no `prod` or stable-only WiX SBOM steps, and zero/one/two `global.json` behavior |
| `BOOST-DailyRegression-NegativePaths` | Expected failures: broken build, invalid catalog mapping, validator criticals, missing validator results, `pull_request_target` rejection; plus the connector `solution-filter-name` positive control | run must fail **at the expected job** (`expected-failed-job` in run-and-monitor) |

Scenario callers in the two purpose-built repos are `workflow_dispatch`-only:
release flows dispatch *at* tag refs instead of using tag-push triggers, so tag
pushes fan out zero redundant runs.

`BOOST-DailyRegression-ExternalDependencies` is a separate daily/manual smoke
repository, not a mapped battery consumer. Its own `external-services.yml`
builds a small protocol, performs a volatile Catalog upload, and independently
deploys an already-published test item to a sandbox agent without running the
entire Master or Connector pipeline. See its README for the isolated
`external-smoke` environment, keys, variables, and activation steps. The
disabled Connector SDK schedule stays disabled; deprecated pipelines are not
new daily hosts.

### 2 November 2026 retirement rollout

The retired `BOOST-DailyRegression-Connector-Legacy`,
`BOOST-DailyRegression-Automation-SDK`, and
`BOOST-DailyRegression-Automation-Legacy` receivers are no longer mapped.
Connector coverage remains in `BOOST-DailyRegression-Connector-SDK` and
`BOOST-DailyRegression-NegativePaths`, both through `Connector Master Workflow.yml`.

**Stage the orchestrator change first.** `/test` loads `Test Downstream.yml`
from `main`, not from the PR head. In a preparatory PR, remove the three retired
repository entries from `DOWNSTREAM_MAP` while retaining the Connector SDK
workflow dependency in the two surviving connector entries. Merge that pruning
before running `/test` on the workflow-removal PR. The removal PR then drops
the redundant SDK workflow dependency as it folds that file into Connector
Master. Merely changing the map in the removal PR would still dispatch the
retired receivers against missing workflows.

Before merging that preparatory pruning, a maintainer can post this on the
workflow-removal PR to prepare the separate downstream changes. The old
default-branch map must still include the retired repositories for
`/prepare-downstream-fixes` to create their linked issues:

```text
/prepare-downstream-fixes
### SkylineCommunications/BOOST-DailyRegression-Connector-Legacy
- Remove the retired legacy-connector scenarios' daily schedules, tag-push/manual callers, and receiver.
- Preserve repository history; do not substitute no-op successful tests.
### SkylineCommunications/BOOST-DailyRegression-Automation-SDK
- Remove the retired SDK-automation scenarios' daily schedules, tag-push/manual callers, and receiver.
- Preserve repository history; do not substitute no-op successful tests.
### SkylineCommunications/BOOST-DailyRegression-Automation-Legacy
- Remove the retired legacy-automation scenarios' daily schedules, tag-push/manual callers, and receiver.
- Preserve repository history; do not substitute no-op successful tests.
```

The affected retirement repositories are
`SkylineCommunications/BOOST-DailyRegression-Connector-Legacy`,
`SkylineCommunications/BOOST-DailyRegression-Automation-SDK`, and
`SkylineCommunications/BOOST-DailyRegression-Automation-Legacy`. Retained
Connector SDK and NegativePaths repositories need compatibility validation,
not new issues unless their callers or assertions actually need edits. Review
the linked downstream PRs separately: merge the map pruning first, then retire
the old callers and schedules before releasing the workflow removal. Removing
an entry from the map does not stop its independent daily regression schedule.

For the cutover, verify:

- Connector SDK BRANCH and RELEASE scenarios succeed, with `Connector Package`
  and `validatorResults`; tag runs also produce `SBOM` and complete
  `Artifact Registration and Upload`.
- The NegativePaths connector positive control selects the requested `.slnx`.
  Critical-validator and missing-results scenarios still fail at
  `SDK Skyline Quality Gate`, not at workflow loading or OIDC resolution.
- SDK jobs run directly under the caller (for example,
  `CI / SDK Skyline Quality Gate`), without the former `CI_SDK` nesting.
  The existing retained receivers use display-name substrings, so their
  selectors remain compatible. Consumers matching full job paths must update.

The retirement does not archive downstream repositories or rewrite their
standalone callers. Disable any remaining retired-pipeline schedules or
migrate those callers separately; the source change only removes them from
the supported battery.

## Running and interpreting the battery

1. Open a PR. The gate sets `downstream-tests` to *pending* if reusable
   workflows or composite actions are touched that a mapped repository
   depends on (composite-action-only changes are mapped to their consuming
   workflows automatically). If nothing mapped is affected (for example an
   agentic workflow with no receiver), the gate sets it to *success* right
   away, and again after every push, so no `/test` is needed to merge. If the
   mapping cannot be computed, the status stays *pending*.
2. A user with write access comments `/test` (affected repos only) or
   `/test-all` (every mapped repo). For a fork, the maintainer must first review
   the exact head and append its full SHA to the command. This is privileged
   approval: the promoted workflow code runs in trusted battery repositories
   with their configured OIDC, signing, Catalog, package, and test credentials.
   If `/test` omits the SHA on a fork PR, the workflow replies on the PR with
   the command to run after review and does not start the battery.
3. The orchestrator posts progress to a sticky PR comment (always reposted as
   the newest comment; processed command comments are collapsed as resolved)
   and finishes by setting the commit status. ❌ any receiver failed / no run
   found / timeout; ✅ all receivers green.
4. On transient failures (e.g. an Azure hiccup in one repo), comment `/retest`:
   only the repos that failed in the previous battery are re-dispatched, and
   the earlier successes carry over into the final result. `/retest` only
   accepts a GitHub Actions-authored result for the unchanged PR head. If
   the head moved, the prior result is missing, or it predates retry-state
   verification, run `/test` or `/test-all` again first.
5. Merging is possible only with the status green (when configured as a
   required check).

`/test`, `/test-all`, `/retest`, and manual test-all use the same test-ref
preparation as `/prepare-test`. Changes to an agentic Markdown source count
as changes to its compiled workflow. If `/test` detects an affected
`*.lock.yml` but no mapped receivers, it prepares `test-downstream` and
reports the battery as not applicable; no agent runs and there is nothing to
retry. OKF has no mapped receiver; `Test agentic workflows.yml` previews it
on the PR instead (see [Agentic workflows](#agentic-workflows)).

## Admin prerelease command

`Create Prerelease Workflow.yml` runs from an `issue_comment` caller on the
target repository's default branch. Its script tests run with the maintenance
test workflow. Before enabling it in another NuGet repository, check that the
existing release workflow has a matching `push.tags` trigger, internal tags
select the GitHub Packages feed and credentials, and `PRERELEASE_TAG_TOKEN`
is a user-owned PAT permitted by all tag-creation rulesets. The admin comment
is the release approval; the command does not query PR checks or branch protection.

Pilot against an open fork PR using `/create-prerelease 1.2.3-internal.4` with
an unused version: confirm the upstream tag points at the PR head, the PR
remains open, exactly one tag-push release starts (no explicit dispatch), and
packages land only in GitHub Packages. A failed or missing PR check must not block a valid admin
command. A missing PAT, write-only/non-admin commenter, version reuse, or a
changed PR head must not create a release tag.
For other suffixes, such as `-beta.2`, check the caller's `push.tags` trigger
and package destination first; non-internal tags may publish to NuGet.org.
The command deliberately retains any existing release-workflow tag side
effects. A `GITHUB_TOKEN`-created tag would not trigger the release; verify
the PAT-created tag does.

## Tag release workflow

`Create Release Workflow.yml` runs its script from `_ReusableWorkflows@main`,
so `/prepare-test` tags don't change the script under test. Its script tests
run with the maintenance test workflow and have no downstream receiver. Pilot
a script change after merge in a NuGet repository: push an unused stable tag
and confirm one `Release v{version}` release with generated notes. Re-running
the job, or pushing a prerelease tag, must not create another release.

## Agent Marketplace Workflow

`Agent Marketplace Workflow.yml` has no downstream receiver or
`DOWNSTREAM_MAP` entry, so `Downstream Gate.yml` reports changes to it as not
applicable. Its publication jobs write to Skyline-managed marketplace
repositories (defaulting to `agent-marketplace-internal` / `agent-marketplace`
and syncing `Skyline-AI` in plugin mode). Pilot changes manually from a test
plugin repository in the `SkylineCommunications` organization:

1. Comment `/prepare-test` on the PR (`/prepare-test <head-sha>` for a fork
   PR) and point the test repository's caller at `@test-pr-<number>`.
2. Open a pull request in the test repository. Validation must pass without
   opening marketplace PRs.
3. Dispatch the caller from the default branch with `dry_run: true` and check
   the `marketplace-stage-*` artifacts.
4. Dispatch with `confirm: publish` from a tag or another branch. The run must
   fail in **Resolve publication trust**, before any secrets are loaded.
5. Target a **public** non-canonical repository (e.g., via `marketplaces`) and
   confirm the run fails with **Public marketplace rejected** before staging
   or opening any PR.
6. Only when the publication jobs changed: coordinate with the marketplace
   owners (or use a private test marketplace carrying the `agent-marketplace`
   topic or a manifest file), dispatch with `confirm: publish` from the
   default branch, and check the `publish/<plugin>` and `skyline-all/<plugin>`
   PRs. Close those PRs and delete their branches afterwards.

## Manual test-all on main (no PR)

In this repository, open **Actions → Test Downstream → Run workflow** and
select `main`. No inputs or PR are required. The workflow rejects other refs
and checks that the checkout still matches the current `main` head. It then
uses the same serialized `test-downstream` tag, all repos in `DOWNSTREAM_MAP`,
SHA-verified receivers, and exact correlation-based polling as `/test-all`.
The Actions run summary contains links and conclusions; no PR comment or
`downstream-tests` commit status is posted. A failed/no-run/timeout receiver
fails the manual run. Re-run manually after an infrastructure failure instead
of using `/retest`. This uses `DOWNSTREAM_PAT` and trusted downstream
credentials, and the mapped receiver still tests its *downstream* synthetic
pull-request case. It does not substitute for the required check on a source
PR. Do not start it while another battery is preparing or using the shared tag.

For a targeted runner check, open **Actions → Master Workflow Runner Trial**
in `BOOST-DailyRegression-MasterWorkflow` and run it from `main` with an
`ubuntu-latest` or `ubuntu-YY.MM` hosted label. It calls Master Workflow
`@main` against the mixed solution and asserts the three artifact families.
Only the reusable workflow's CI job accepts the requested `runs-on` value;
Windows packaging and other support jobs use their normal runners. This
trial is manual-only and does not run as part of `/test` or the daily smoke.

## Diagnosing a failure

1. Open the sticky comment → follow the failing repository's run link.
2. In the receiver run, the failing job names the scenario (e.g.
   `c1-validator-critical / run-workflow`).
3. run-and-monitor's log links the dispatched scenario run (`run_url`) and
   lists its failed jobs/steps. Expected-failure scenarios distinguish "did not
   fail" from "failed at the wrong job" in the error message.
4. Scenario run names embed the correlation id
   (`… [<orchestrator-run>-<attempt>-BRANCH]`), so runs belonging to one
   battery are greppable across repos.

## Adding coverage

**New scenario in an existing repo**
1. Add a `workflow_dispatch` caller pinned `@test-downstream` with the
   `correlation-id` input + `run-name` pattern (copy an existing one).
2. Assert side effects in a `verify` job (`needs: CI`, `if: always()`, treat
   skip/cancel as failure). For expected failures, no verify job — set
   `expected-conclusion: failure` and `expected-failed-job` in the receiver.
3. Wire it into `pr-regression.yml` (parallel, or chained if it mutates shared
   state such as the auto-committed catalog YAML or the same catalog item).

**New downstream repository** — justified only for a new *pipeline shape* that
existing repos cannot host (auto-detection conflicts, incompatible repo-level
conventions). Checklist:
1. Fixtures + receiver + callers (copy the structure of
   `BOOST-DailyRegression-MasterWorkflow`).
2. Secrets: `TEAMS_WEBHOOK`; `SYNTHETIC_PR_PAT` only if synthetic PRs are
   needed (fine-grained, that repo only, contents + pull-requests write —
   `GITHUB_TOKEN`-created PRs do not trigger `pull_request` workflows).
3. Repo topic (e.g. `connector`) when the pipeline runs
   `github-to-catalog-yaml`, which infers the artifact type from topics.
4. Add the repo to `DOWNSTREAM_MAP` in `Test Downstream.yml`, listing every
   workflow file (including transitive sub-pipelines) whose change should
   dispatch it.
5. Validate fixtures locally first (build; for connectors run
   `dataminer-validator validate protocol-solution` — the initial-version gate
   requires 0 critical/major/minor).

## Composite actions

`Test composite actions.yml` (in-repo, on push/PR touching
`.github/actions/**`) remains the first line of defense with per-action smoke
tests and idempotency assertions. The battery complements it: `/test` maps
changed actions to the workflows that consume them and dispatches those repos.

## Agentic workflows

`Test agentic workflows.yml` runs on PRs and `main` pushes that touch an
agentic Markdown source, a compiled `*.lock.yml`,
`okf-source-sync-review.yml`, or `.github/aw/**`:

- **Lock freshness** reads `compiler_version` from each lock's
  `gh-aw-metadata` header, downloads that exact gh-aw release
  (checksum-verified), runs `gh aw compile --strict`, and fails on any
  difference. The `github/gh-aw-actions/*` pins and the generated steps are
  version-locked to the compiler, so never edit a lock or its pins by hand.
  Dependabot excludes `*.lock.yml`; upgrades come from
  `Upgrade agentic workflows.yml` (see below).
- **OKF preview** calls the PR's `okf-source-sync.lock.yml` with
  `preview: true` against merged fixture PR #219. Safe outputs are staged,
  so nothing is published, but the agent and threat detection run end to end
  and consume Copilot requests (about 5–10 minutes). It runs for same-repo,
  non-Dependabot PRs; dispatch the workflow on a branch to preview another
  merged PR. Composite actions inside the lock stay pinned to the SHA recorded
  in `.github/aw/actions-lock.json`, so the preview does not exercise
  unreleased changes to those actions; `Test composite actions.yml` covers
  them.

To reproduce the freshness check locally, install the recorded compiler
(`gh extension install github/gh-aw --pin <compiler_version>`), run
`gh aw compile --strict`, and check that `git status` is clean.

### Upgrading agentic workflows

`Upgrade agentic workflows.yml` runs every Monday and maintains one PR from
`automation/upgrade-agentic-workflows`. Its script
(`.github/scripts/upgrade_agentic_workflows.py`):

1. Selects the latest *stable* gh-aw release, never older than the recorded
   `compiler_version`, and downloads it (checksum-verified).
2. Runs `gh aw upgrade --no-skill --no-mcp` for codemods, action pins,
   engine and container versions. Optional authoring files the upgrade
   creates (for example `.github/agents/agentic-workflows.md`) are discarded
   before the final compile, because the compiler records them in the lock.
3. Recompiles with `--force-refresh-action-pins` only when a pinned
   `.github/actions/<name>` folder differs between its pinned commit and
   `main`. This publishes merged composite changes to the compiled workflow
   without a PR for every unrelated `main` commit.
4. Fails closed if files outside the agentic paths change, a stale pin is not
   refreshed, or a second compile differs.

When the upgraded jobs request a permission scope or level they did not
before, the PR summary starts with a warning listing it. Callers must grant
it before merge, or their runs fail at startup. That includes callers in
other repositories that use `okf-source-sync.lock.yml@main`, so update them
first; granting a scope early is harmless. The OKF preview grants exactly the
caller permissions documented in README.md and fails at startup in the same
way.

The PR is created with `reusable-workflows-token`, so the checks above run on
it, including the OKF preview of the new runtime. Review compiler release
notes and changed defaults before merging. Manual dispatch defaults to a dry
run; set `dry-run` to `false` from `main` to create or update the PR. To
upgrade by hand instead, run the script from a clean checkout:
`python .github/scripts/upgrade_agentic_workflows.py --repository SkylineCommunications/_ReusableWorkflows`.

## Known limitations

- **Fork status initialization**: the `pull_request` token cannot post a commit
   status on a fork head. The required check remains expected until the trusted
   `/test <head-sha>` or `/test-all <head-sha>` run posts its pending status.
- **PR commands run `main`'s orchestrator** (`issue_comment` semantics): fixes
  to `Test Downstream.yml` or its scripts only take effect after merge.
- **WiX stable release and debian release flows**: not in the battery.
   Date-based release tags exceed MSI's ProductVersion major limit; a separate
   SemVer prerelease exercises WiX MSI publishing only to `dev` and `qa`.
   The `.deb` release path still publishes to shared infrastructure.
- **Missing-compare-results gate path (N8)**: no deterministic way to force it;
   uncovered in the downstream battery. The approved Key Vault compare exception
   is exercised with isolated workflow-script tests and a summary smoke test;
   the shared, single-value Key Vault secret is not a stable downstream fixture.
- **Missing-secret behavior**: not testable in Skyline-managed repos — OIDC/Key
  Vault always supplies secrets.
- **Already-signed assembly preservation**: covered by the Windows
  `sign-assemblies` composite smoke test, but not yet asserted by downstream
  verify jobs. Extend `BOOST-DailyRegression-SharedLibrary` to verify preserved
  trusted dependency bytes and a nonzero skipped count while retaining its
  unsigned deduplication assertion. Exercise preservation in the WiX and mixed
  package scenarios in `BOOST-DailyRegression-MasterWorkflow` as well.
- **Automation and Connector-Legacy pipelines**: frozen at run-conclusion
  coverage (both deprecating).
- **SonarCloud paths**: excluded (org is moving away from SonarCloud).
- **Playwright Docker ACR Workflow** and the public **NuGet Solution wrapper**:
  out of scope.
- **Agent Marketplace Workflow**: no downstream scenario because publication
  targets fixed production repositories. Use the
  [manual pilot](#agent-marketplace-workflow).

## Deployment-order constraint

When changing the dispatch inputs between `run-and-monitor.yml` and the
scenario callers: merge the callers (new optional inputs) **before**
`BOOST-DailyRegression` starts passing them, or `gh workflow run` fails on
unexpected inputs. Orchestrator changes here are safe in any order — receivers
tolerate missing payload fields (legacy dispatch path).
Publish the MasterWorkflow fixture callers and receiver before using a manual
`main` battery to claim prerelease/mixed coverage. The new daily repository
requires sandbox credentials, an existing test Catalog item, and a first
manual smoke run before its schedule can be treated as operational.
