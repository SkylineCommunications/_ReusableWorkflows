---
type: composite-action
title: detect-test-runner
description: Read the root global.json and return the test runner to use.
status: draft
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/detect-test-runner/action.yml
generated: {by: "process:github-copilot", at: "2026-12-07T07:24:55Z"}
sources:
  - id: manifest
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/detect-test-runner/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/detect-test-runner/README.md
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/detect-test-runner/detect-test-runner.ps1
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/unit-tests/action.yml
---

# detect-test-runner

When `test.runner` is `Microsoft.Testing.Platform`, `mode` is `mtp`. If the file or setting is absent, `mode` is `vstest`. This step only reads configuration; it does not install a test platform, build the solution or run tests.

## Step contract

- **Inputs:** None.
- **Outputs:** `mode`.

**Direct callers:** [unit-tests](unit-tests.md) (composite).

[Usage and examples](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/detect-test-runner/README.md)
