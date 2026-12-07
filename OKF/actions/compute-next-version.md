---
type: composite-action
title: compute-next-version
description: Propose the next release or prerelease version from the highest final tag.
status: draft
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/compute-next-version/action.yml
generated: {by: "process:github-copilot", at: "2026-12-07T07:24:55Z"}
sources:
  - id: manifest
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/compute-next-version/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/compute-next-version/README.md
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/compute-next-version/compute-next-version.ps1
---

# compute-next-version

Use a checkout with tags available. The base is the highest final `X.Y.Z` tag (optional `v` prefix), or `0.0.0` if none exists. Apply `Patch`, `Minor` or `Major`; prerelease mode appends a supplied nonempty suffix. No tag is created or pushed. Use [determine-version](determine-version.md) instead when the build ref already exists.

## Step contract

- **Optional inputs:** `change-type` (default `Patch`), `mode` (default `release`), `suffix`.
- **Outputs:** `version`, `latest-tag`.

**Direct callers:** None in this repository outside smoke tests.

[Usage and examples](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/compute-next-version/README.md)
