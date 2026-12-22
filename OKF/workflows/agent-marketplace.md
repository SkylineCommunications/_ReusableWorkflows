---
type: workflow
title: Agent Marketplace Workflow
description: Validate a Skyline AI plugin or marketplace repository and, on an allowed publish trigger, open surgical PRs on marketplace repositories and the Skyline-AI skyline-all tracker.
status: draft
tags: [active-workflow]
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/workflows/Agent%20Marketplace%20Workflow.yml
generated: {by: "process:github-copilot", at: "2026-12-18T07:52:00Z"}
sources:
  - id: workflow
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/19fb755e365ba53b68456a4f701f91661e2be2e9/.github/workflows/Agent%20Marketplace%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/1c65aea17181f5020331439a80845bc04493812d/README.md
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/9b046c34ba7909df7a0e02b1a0abb47cddae8967/TESTING.md
---

# Agent Marketplace Workflow

A consumer calls this workflow from its own triggers to validate a Skyline AI plugin or marketplace repository. When publication is allowed, it stages the package and opens PRs on marketplace repositories and, for plugins, on Skyline-AI's `skyline-all` tracker. The workflow creates no tags or releases, merges no PRs, and hands off to no other reusable workflow in this repository.

The [workflow](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/workflows/Agent%20Marketplace%20Workflow.yml) is the entry point. Its first step is the [trigger guard](../actions/guard-trigger.md), which rejects `pull_request_target`.

## Caller contract

- **Inputs:** All optional. Strings: `marketplaces` (`internal` by default, or `external`, `both`, `none`), `manifest_path`, `external_plugins_path`, `plugins` (`all` by default), `version_override`, `description` and `confirm`. Booleans: `include_in_skyline_all` and `dry_run`, both `false` by default.
- **Secrets:** None declared on `workflow_call`. After Azure login the workflow loads `skylinecommunications-github-token` from Key Vault. It loads `reusable-workflows-token` only in publication jobs and in Skyline-AI multi-plugin runs on the default branch.
- **Outputs:** None declared. Publication results are PRs, not return values.
- **Permissions:** The workflow sets `permissions: {}` and each job requests its own scope. The validation job needs `contents: read`, `id-token: write` and `packages: read`. Publication jobs need `contents: read` and `id-token: write`. Marketplace and Skyline-AI PRs are written with `reusable-workflows-token`, not the job token.

## When publication runs

The caller chooses the trigger. The workflow decides whether to publish:

- `dry_run: true` validates and stages only. No PR is opened.
- A `release` event publishes only for action `published`. Other release actions validate only.
- A `workflow_dispatch` with `confirm: publish` and `dry_run: false` must run from the default branch (`refs/heads/<default>`). A `confirm: publish` dispatch from any other ref fails in **Resolve publication trust**, before any secrets are loaded.

## Modes

- **Plugin mode** (no `manifest_path`). The repository root must contain `plugin.json` with a kebab-case `name`. The version comes from `version_override`, else the release tag on a `release` event, else `plugin.json`. Publication opens a `publish/<plugin>` PR on each selected target: `agent-marketplace-internal` for `internal`, `agent-marketplace` for `external`. Before pushing, the job fails if the change touches anything outside `plugins/<plugin>/`. Validation with `none` runs against `internal`, but no marketplace PR is opened.
- **Marketplace mode** (`manifest_path` set). Allowed only in `SkylineCommunications/Skyline-AI`. The manifest's `target.repository` must be `agent-marketplace-internal` or `agent-marketplace`. `plugins` selects plugin IDs or `all`, and `external_plugins_path` optionally supplies the external tracker. Publication opens a `publish/skyline-ai-<selector>` PR on the target's default branch.

## skyline-all pin

In plugin mode, a publication run also starts `pr_skyline_ai`. It force-pushes `skyline-all/<plugin>` from Skyline-AI's `main`, updates the tracker (`skyline-all-externals.json` when present, otherwise `external-plugins.json`), and opens or updates the PR on Skyline-AI. With `include_in_skyline_all: true` it pins the caller's commit. With `false` it removes the caller. If the tracker does not change, no PR is opened.

The workflow owns its `publish/...` and `skyline-all/...` branches and force-pushes them.

## Concurrency and artifacts

Each publication destination has a concurrency group keyed by repository and plugin, with `cancel-in-progress: false`. Overlapping runs queue instead of racing, and the last job to run sets the PR's content. Staged packages are uploaded as `marketplace-stage-internal` and `marketplace-stage-external`, with seven-day retention.

## Testing

The workflow has no downstream receiver or `DOWNSTREAM_MAP` entry, because its publication jobs write to fixed production repositories. The [manual pilot](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/9b046c34ba7909df7a0e02b1a0abb47cddae8967/TESTING.md#agent-marketplace-workflow) in the testing guide describes how to exercise it safely.
