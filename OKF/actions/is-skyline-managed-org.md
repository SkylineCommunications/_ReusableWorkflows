---
type: composite-action
title: is-skyline-managed-org
description: Check a repository owner against the maintained Skyline organization allowlist.
status: draft
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/is-skyline-managed-org/action.yml
generated: {by: "process:github-copilot", at: "2026-12-07T07:24:55Z"}
sources:
  - id: manifest
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/is-skyline-managed-org/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/is-skyline-managed-org/README.md
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/is-skyline-managed-org/is-skyline-managed-org.sh
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/is-skyline-managed-org/managed-orgs.txt
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/resolve-oidc/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/setup-nuget-sources/action.yml
---

# is-skyline-managed-org

The `is-skyline-managed` output is the string `true` or `false`. A missing owner or unreadable allowlist is an error, not a match. This is a local classification, not authorization to access GitHub or Azure.

[resolve-oidc](resolve-oidc.md) and [setup-nuget-sources](setup-nuget-sources.md) run this action's **shell script** directly; neither invokes the composite with `uses:`.

## Step contract

- **Required inputs:** `repository-owner`.
- **Outputs:** `is-skyline-managed`.

**Direct callers:** None in this repository outside smoke tests.

[Usage and examples](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/is-skyline-managed-org/README.md)
