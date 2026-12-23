---
type: composite-action
title: unit-tests
description: Detect the checkout's test platform and run its unit tests in one step.
status: draft
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/unit-tests/action.yml
generated: {by: "process:github-copilot", at: "2026-12-07T07:24:55Z"}
sources:
  - id: manifest
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/unit-tests/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/0d4901574feccf33a758b9194d0267bdfeab0ec1/.github/actions/unit-tests/README.md
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/workflows/Master%20Workflow.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/detect-test-runner/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/run-unit-tests/action.yml
---

# unit-tests

Use this wrapper after building the solution. It passes the detected mode and the caller's solution path and configuration to the test executor. Re-running a job with debug logging enabled lists every test result and its output; see [run-unit-tests](run-unit-tests.md). `test-runner-mode` reports the runner that was selected, not whether the tests passed; the step's outcome carries the test result.

## Step contract

- **Required inputs:** `solution-path`.
- **Optional inputs:** `configuration` (default `Release`).
- **Outputs:** `test-runner-mode`.

**Direct callers:** [Master Workflow](../workflows/master.md).
**Calls:** [detect-test-runner](detect-test-runner.md), [run-unit-tests](run-unit-tests.md).

[Usage and examples](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/unit-tests/README.md)
