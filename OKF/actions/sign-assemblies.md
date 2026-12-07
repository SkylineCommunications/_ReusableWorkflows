---
type: composite-action
title: sign-assemblies
description: Preserve trusted embedded signatures and sign remaining loose build outputs once per distinct content.
status: draft
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/sign-assemblies/action.yml
generated: {by: "process:github-copilot", at: "2026-12-07T07:24:55Z"}
sources:
  - id: manifest
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/sign-assemblies/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/sign-assemblies/README.md
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/sign-assemblies/sign-assemblies.ps1
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Master%20Workflow.yml
---

# sign-assemblies

On Windows, verify existing embedded Authenticode signatures before signing DLLs or EXEs. Invalid signatures or verification errors stop the step; matching unsigned copies receive the signed representative's bytes. `dry-run` still checks trust but does not sign or copy. A real signing run needs Sign CLI and the signing identity and certificate settings in the job environment. This is not the MSI, NuGet or DataMiner package-signing step.

## Step contract

- **Optional inputs:** `root` (default `.`), `extensions` (default `dll,exe`), `path-segment` (default `bin`), `publisher-name` (default `Skyline Communications`), `description` (default `Skyline Signing`), `description-url` (default `https://www.skyline.be/`), `dry-run` (default `false`).
- **Outputs:** `files-total`, `files-signed`, `files-copied`, `files-skipped`, `batches`.

**Direct callers:** [Master Workflow](../workflows/master.md).

[Usage and examples](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/sign-assemblies/README.md)
