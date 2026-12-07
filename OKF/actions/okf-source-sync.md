---
type: composite-action
title: okf-source-sync
description: Detect source drift in an existing OKF bundle without generating or publishing documentation.
status: draft
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/okf-source-sync/action.yml
generated: {by: "process:github-copilot", at: "2026-12-07T07:24:55Z"}
sources:
  - id: manifest
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/okf-source-sync/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/okf-source-sync/README.md
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/okf-source-sync/okf-source-sync.ps1
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/okf-source-sync/parse-frontmatter.py
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/okf-source-sync/requirements.txt
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/okf-source-sync.lock.yml
---

# okf-source-sync

Compare immutable same-repository source references with the candidate checkout. A supplied changed-file list limits the scan; include both paths for a rename. Both `dry-run` values write the JSON report, so choose a `report-path` outside the inputs. `status` distinguishes `no-change`, `changes-detected` and `blocked`. The job needs read access and the referenced commits. This is the detector, not the similarly named workflow that can propose a PR.

## Step contract

- **Optional inputs:** `okf-root` (default `OKF`), `source-repository` (default `${{ github.repository }}`), `dry-run` (default `true`), `report-path` (default `okf-source-sync-report.json`), `changed-files`, `candidate-commit`.
- **Outputs:** `status`, `affected-concepts`, `report-path`, `changed-files`.

**Direct callers:** [OKF source sync](../workflows/okf-source-sync.md).

[Usage and examples](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/okf-source-sync/README.md)
