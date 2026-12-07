---
type: composite-action
title: determine-version
description: Derive package, assembly and MSI version forms from the current Git ref.
status: draft
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/determine-version/action.yml
generated: {by: "process:github-copilot", at: "2026-12-07T07:24:55Z"}
sources:
  - id: manifest
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/determine-version/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/determine-version/README.md
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/determine-version/determine-version.ps1
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Master%20Workflow.yml
---

# determine-version

A tag supplies the package and informational version; a branch uses `0.0.<run-number>`. Numeric assembly/file versions have four fields. The MSI representation uses three for a stable three-part tag and retains four for prereleases; `product-version-valid` separately reports the MSI limits. This action neither selects the next release nor creates a tag.

## Step contract

- **Required inputs:** `ref-type`, `ref-name`, `run-number`.
- **Outputs:** `version`, `informational-version`, `numeric-version`, `product-version`, `product-version-valid`.

**Direct callers:** [Master Workflow](../workflows/master.md).

[Usage and examples](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/determine-version/README.md)
