---
type: composite-action
title: sonarcloud-status
description: Decide whether a project and branch need an initial SonarCloud analysis.
status: draft
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/sonarcloud-status/action.yml
generated: {by: "process:github-copilot", at: "2026-12-07T07:24:55Z"}
sources:
  - id: manifest
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/sonarcloud-status/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/sonarcloud-status/README.md
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/sonarcloud-status/get-status.sh
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Connector%20Master%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Master%20Workflow.yml
---

# sonarcloud-status

The token must be usable with the SonarCloud project status API. A status of `NONE` or a JSON response with `errors` requests initial analysis; an empty or non-JSON response fails the step. `needs-initial-analysis` is a setup signal, **not** a passed quality gate.

## Step contract

- **Required inputs:** `project-key`, `branch`, `token`, `repository`.
- **Outputs:** `needs-initial-analysis`.

**Direct callers:** [Connector Master Workflow](../workflows/connector-master.md), [Master Workflow](../workflows/master.md).

[Usage and examples](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/sonarcloud-status/README.md)
