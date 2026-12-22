# Bundle history

## 2026-12-22

- **Update:** Source-sync for merged PR #242 (`0d49015`): unit-test runs now list every test result and its output when GitHub's debug logging is enabled for a re-run (`RUNNER_DEBUG=1`), covered in the [run-unit-tests](actions/run-unit-tests.md) and [unit-tests](actions/unit-tests.md) concepts and the [Connector Master](workflows/connector-master.md) unit-test step. Refreshed source pins for the affected guard, secrets, OIDC, repo-type, NuGet, SonarCloud, quality-gate, calling and build-to-release concepts. Content remains draft and unreviewed.

- **Update:** Source-sync for merged PR #241 (`19fb755`): refreshed the source pin for the [Agent Marketplace](workflows/agent-marketplace.md) concept after its Node.js setup steps moved to a newer `actions/setup-node` pin. No behavior or contract change. Content remains draft and unreviewed.

## 2026-12-18

- **Update:** Source-sync for merged PR #238 (`1c65aea`): the [workflow map](workflow-map.md#repository-only-workflows) row for Update managed dependency versions now includes the `agent-marketplace-publisher` version check, read from GitHub Packages through OIDC. Refreshed source pins for the affected guard, secrets, OIDC, calling, identity, marketplace and workflow-map concepts. Content remains draft and unreviewed.

- **Update:** Source-sync for merged PR #226 (`9b046c3`): added the callable [Agent Marketplace](workflows/agent-marketplace.md) workflow to the catalog, with its publication gates, plugin and marketplace modes and `skyline-all` pin; added its entry to the workflow map and calling guide. Content remains draft and unreviewed.

## 2026-12-16

- **Update:** Source-sync for merged PR #229 (`b100e83`): added the repository-only [Test agentic workflows](workflow-map.md#repository-only-workflows) check and the rule against hand-editing compiled agentic locks to the workflow map; refreshed source references for the calling guide and identity concepts. Content remains draft and unreviewed.
- **Update:** Source-sync for merged PR #231 (`d2e5e1d`): added the repository-only [Upgrade agentic workflows](workflow-map.md#repository-only-workflows) maintenance workflow to the workflow map and the guard-trigger caller list; added the `id-token: write` scope now requested by the compiled OKF source-sync jobs; refreshed source pins for the calling, identity and workflow concepts. Content remains draft and unreviewed.
- **Update:** Source-sync for merged PR #234 (`43625e9`): Skyline-managed organizations now skip SonarCloud analysis in [Master](workflows/master.md) and [Connector Master](workflows/connector-master.md) even when the input is set, and do not load the `sonar-token` secret; the workflows warn that the input can be removed. Refreshed source pins for the master, connector, build-to-release and calling concepts. Content remains draft and unreviewed.
- **Update:** Source-sync for merged PR #233 (`549d403`): added the callable [Create Release](workflows/create-release.md) workflow, its caller and direct `guard-trigger` use, and its tag-only scope in the workflow map, calling guide and build-to-release process. Content remains draft and unreviewed.

## 2026-12-07

- **Addition:** Added the [composite action catalog](actions/index.md) and one concept per `runs.using: composite` manifest at [source snapshot `20259e8`](https://github.com/SkylineCommunications/_ReusableWorkflows/tree/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6). Caller links distinguish direct `uses:` calls from shared scripts and smoke tests.

## 2026-12-04

- **Initialization:** Created the [workflow catalog](workflows/index.md) and four shared concepts from the public repository's [`main` snapshot at `52d9e25`](https://github.com/SkylineCommunications/_ReusableWorkflows/tree/52d9e25b01f572c3cb627858d15024050d535852). The inventory uses `on.workflow_call`, including the compiled OKF entry point, rather than assuming every YAML file is reusable.
- **Review:** Initial AI-authored draft based on static source inspection. No human sign-off or live pipeline run is implied. Open contract questions are linked from the [bundle index](index.md).
- **Clarification:** Corrected the [Master](workflows/master.md) caller examples to select a solution by file name. The maintainer clarified that [Playwright ACR](workflows/playwright-acr.md) is for Skyline repositories only; this is usage guidance, not a new runtime restriction.
