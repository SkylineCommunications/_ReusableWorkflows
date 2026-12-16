---
type: workflow
title: OKF source sync
description: Preview or propose a documentation update for the verified changes of a merged source PR.
status: draft
tags: [active-workflow]
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/workflows/okf-source-sync.lock.yml
generated: {by: "process:github-copilot", at: "2026-12-04T14:08:38Z"}
sources:
  - id: workflow
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/d2e5e1d9437ce9838c553653140c5f8f692d6feb/.github/workflows/okf-source-sync.lock.yml
  - id: authoring-source
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/52d9e25b01f572c3cb627858d15024050d535852/.github/workflows/okf-source-sync.md
---

# OKF source sync

The reusable entry point is the [compiled `okf-source-sync.lock.yml`](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/workflows/okf-source-sync.lock.yml). Its [Markdown definition](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/workflows/okf-source-sync.md) is authoring source, not a second callable workflow. Merely adding an OKF bundle does not invoke either file.

A consumer supplies a verified PR merged into its own `main`. The preparation job checks its merge commit and changed-file list. The [source-drift action](../actions/okf-source-sync.md) compares declared sources; the workflow assesses the affected concepts and can propose changes only under `OKF/**`. Runs are queued by repository. Preview stages publication; outside preview, an update can create a draft PR or append to a matching managed PR. After successful publication it can call [OKF source sync review](okf-source-sync-review.md).

## Caller contract

- **Inputs:** Required positive number `source-pr`; optional string `pr-mode` (`per-pr` by default, or `single` to reuse an open update PR); optional boolean `preview` (defaults to `true`). The compiled interface also exposes optional string `aw_context` (default empty), reserved for the agentic workflow runtime.
- **Secrets:** None required by name. The lock declares optional runtime overrides `GH_AW_CI_TRIGGER_TOKEN`, `GH_AW_GITHUB_MCP_SERVER_TOKEN`, `GH_AW_GITHUB_TOKEN`, `GH_AW_DEFAULT_OTLP_ENDPOINT` and `GH_AW_DEFAULT_OTLP_HEADERS`. `GITHUB_TOKEN` is the normal job token.
- **Outputs:** `created_pr_number` and `created_pr_url` describe a created PR; `push_commit_sha` and `push_commit_url` describe an update pushed to an existing one. Do not expect publication outputs on a preview or no-change run.
- **Permissions:** The lock starts with `permissions: {}`. Across its jobs it requests `actions: read`, `contents: write`, `id-token: write`, `pull-requests: write`, `issues: write` and `copilot-requests: write`. The agent itself has `contents: read`, `pull-requests: read` and `copilot-requests: write`; publication belongs to a separate job. `preview` is not a reduced-permission interface.
