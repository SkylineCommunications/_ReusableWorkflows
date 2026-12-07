---
okf_version: "0.3"
title: Skyline reusable workflows and composite actions
description: Use this bundle to select a workflow for a consumer repository or trace the composite actions behind its build and release jobs.
---

# Skyline reusable workflows and composite actions

## Find an answer

- [Workflow catalog](workflows/index.md) - All 11 workflows with `on.workflow_call`, grouped by purpose and lifecycle. Start here for an input, output or permission.
- [Composite action catalog](actions/index.md) - All 28 repository-owned composite actions, with step inputs, outputs, effects and direct callers.
- [Calling a reusable workflow](calling-workflows.md) - A consumer job with the declared solution selector, permissions and secret mapping.
- [Workflow relationships](workflow-map.md) - Which workflows call one another, which hand off through events, and which are repository-only.
- [Build to release](build-to-release.md) - Follow a package from validation to an Actions artifact and on to a publishing destination.
- [Identity and permissions](identity-and-permissions.md) - Understand the difference between the job token, Azure federation and publish credentials.

## Authority and review

This is a documentation-only [OKF v0.3](https://github.com/open-knowledge-format/open-knowledge-format/blob/527e81aff55992be21507e97004286789126f88c/SPEC.md) bundle. Each workflow or action concept's `resource` opens the current YAML on `main`; its `sources` pin the evidence used for that draft. The YAML at the ref a consumer actually calls is authoritative. The [bundle log](log.md) records the source snapshots.

All concepts are **drafts**, not human-verified policy. The `active-workflow` and `deprecated-workflow` tags classify the **workflow**, not the review status of its documentation. Active means callable and not deprecated, not that any consumer has enabled it.

Open for human review: the [Connector Master quality-gate output](workflows/connector-master.md) and a [default that differs between the input-validation action and its guide](actions/validate-inputs.md). No workflow, trigger, scheduled sync or publication is configured by this bundle.
