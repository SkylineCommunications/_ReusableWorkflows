---
type: composite-action
title: validate-inputs
description: Fail early when an enabled SonarCloud or Catalog check is missing a prerequisite.
status: draft
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/validate-inputs/action.yml
generated: {by: "process:github-copilot", at: "2026-12-07T07:24:55Z"}
sources:
  - id: manifest
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/validate-inputs/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/validate-inputs/README.md
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/validate-inputs/validate-dataminer-token.sh
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/validate-inputs/validate-sonar-name.sh
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/validate-inputs/validate-sonar-token.sh
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Master%20Workflow.yml
---

# validate-inputs

Enable Sonar and DataMiner checks independently. The Sonar check requires both the project name and token; the DataMiner check requires a Catalog token. `repository` supplies context for diagnostics. These are presence checks, not a login or proof of publish permission.

**Human review:** The manifest defaults `has-dataminer-projects` to `false`; the action README lists `true`. The contract below follows the manifest. `check-dataminer`, not `has-dataminer-projects`, enables the Catalog token check.

## Step contract

- **Required inputs:** `repository`.
- **Optional inputs:** `sonarcloud-project-name`, `sonarcloud-token`, `dataminer-token`, `has-dataminer-projects` (default `false`), `check-sonar` (default `true`), `check-dataminer` (default `false`).
- **Outputs:** None.

**Direct callers:** [Master Workflow](../workflows/master.md).

[Usage and examples](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/validate-inputs/README.md)
