---
type: composite-action
title: notify-dataminer-dependabot
description: Notify DataMiner Dependabot of Catalog items that were successfully published.
status: draft
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/notify-dataminer-dependabot/action.yml
generated: {by: "process:github-copilot", at: "2026-12-07T07:24:55Z"}
sources:
  - id: manifest
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/notify-dataminer-dependabot/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/notify-dataminer-dependabot/README.md
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/notify-dataminer-dependabot/notify-dataminer-dependabot.ps1
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Connector%20Master%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Master%20Workflow.yml
---

# notify-dataminer-dependabot

Call only after publication. The action sends a signed notification for each distinct Catalog ID and version using a signing secret already present in the environment. The workflow loads it via [load-secrets](load-secrets.md); this action does not sign in to Azure. A delivery failure is reported as a warning, not a rollback of the release.

## Step contract

- **Required inputs:** `version`.
- **Optional inputs:** `catalog-ids`.
- **Outputs:** None.

**Direct callers:** [Connector Master Workflow](../workflows/connector-master.md), [Master Workflow](../workflows/master.md).

[Usage and examples](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/notify-dataminer-dependabot/README.md)
