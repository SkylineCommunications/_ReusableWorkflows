---
type: composite-action
title: package-debian
description: Build a separate Linux Debian package for each selected DxM project.
status: draft
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/package-debian/action.yml
generated: {by: "process:github-copilot", at: "2026-12-07T07:24:55Z"}
sources:
  - id: manifest
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/package-debian/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/package-debian/README.md
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/package-debian/package-debian.sh
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Master%20Workflow.yml
---

# package-debian

Each comma-separated project needs its own `packaging/Debian/content` skeleton. A Linux runner with `dotnet` and `dpkg-deb` publishes self-contained `linux-x64` output into separate staging trees. `generate-sbom` also needs the SBOM tool. The action writes `.deb` files to `output-directory` and returns their count; the enclosing job, not this step, uploads the artifact.

## Step contract

- **Required inputs:** `projects`, `version`.
- **Optional inputs:** `informational-version`, `numeric-version`, `generate-sbom` (default `false`), `configuration` (default `Release`), `output-directory` (default `output`).
- **Outputs:** `package-count`.

**Direct callers:** [Master Workflow](../workflows/master.md).

[Usage and examples](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/package-debian/README.md)
