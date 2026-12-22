---
type: composite-action
title: run-unit-tests
description: Run the already-built unit test projects in a solution with the selected test runner.
status: draft
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/run-unit-tests/action.yml
generated: {by: "process:github-copilot", at: "2026-12-07T07:24:55Z"}
sources:
  - id: manifest
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/run-unit-tests/action.yml
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/0d4901574feccf33a758b9194d0267bdfeab0ec1/.github/actions/run-unit-tests/README.md
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/0d4901574feccf33a758b9194d0267bdfeab0ec1/.github/actions/run-unit-tests/run-unit-tests.sh
  - resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/20259e8a8b815ebd3a24ce46b9ae445f98f8f2e6/.github/actions/unit-tests/action.yml
---

# run-unit-tests

The configuration must match the preceding build: both modes call `dotnet test --no-build`. The script selects test projects from the solution by name, skips integration-test projects and filters out integration categories. It writes test results and coverage on disk; it does not upload an artifact. `test-runner-mode` must be `mtp` or `vstest`. Normally only failed tests are listed. When GitHub's debug logging is enabled for a re-run (`RUNNER_DEBUG=1`), every test result and its captured output is listed as well.

## Step contract

- **Required inputs:** `solution-path`, `test-runner-mode`.
- **Optional inputs:** `configuration` (default `Release`).
- **Outputs:** None.

**Direct callers:** [unit-tests](unit-tests.md) (composite).

[Usage and examples](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/actions/run-unit-tests/README.md)
