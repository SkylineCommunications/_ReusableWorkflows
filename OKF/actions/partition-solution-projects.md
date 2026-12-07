---
type: composite-action
title: partition-solution-projects
description: Make separate solution copies for ordinary projects, WiX installers and DataMiner packages.
status: draft
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/partition-solution-projects/action.yml
generated: {by: "process:github-copilot", at: "2026-12-07T07:24:55Z"}
sources:
  - id: manifest
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/partition-solution-projects/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/partition-solution-projects/README.md
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/partition-solution-projects/partition-solution-projects.ps1
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Master%20Workflow.yml
---

# partition-solution-projects

Use a `.sln`, `.slnx` or `.slnf` after checkout and SDK setup. The `.wixproj` extension identifies WiX; an explicit true `GenerateDataMinerPackage` element selects a non-WiX package project. Everything else stays in the remaining group. Each group yields a path and a count, even when empty. The input solution and backing solution of a filter stay untouched.

## Step contract

- **Required inputs:** `solution-path`.
- **Outputs:** `remaining-solution-path`, `remaining-count`, `wix-solution-path`, `wix-count`, `dataminer-package-solution-path`, `dataminer-package-count`.

**Direct callers:** [Master Workflow](../workflows/master.md).

[Usage and examples](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/partition-solution-projects/README.md)
