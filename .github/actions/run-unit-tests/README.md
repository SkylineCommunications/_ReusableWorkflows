# run-unit-tests

Runs unit tests for all test projects in a solution.

The runner is controlled by the required `test-runner-mode` input and integration tests are skipped.

By default, only failed tests are listed. To debug a run, use **Re-run jobs → Enable debug logging**: with `RUNNER_DEBUG=1`, every test result and its captured output is listed (`--output Detailed` for MTP, `--logger "console;verbosity=detailed"` for VSTest). This applies to every workflow that uses this action, including `Master Workflow.yml`, without caller changes.

## Inputs

| Input | Required | Default | Description |
| --- | --- | --- | --- |
| `solution-path` | yes | - | Path to `.sln` or `.slnx`. |
| `configuration` | no | `Release` | Build configuration to test. |
| `test-runner-mode` | yes | - | `mtp` or `vstest`. |

## Outputs

No explicit outputs.

## Used by

- [unit-tests action](../unit-tests/README.md)
- [Test composite actions.yml](../../workflows/Test%20composite%20actions.yml)

## Usage

### Basic (vstest)

```yaml
- uses: SkylineCommunications/_ReusableWorkflows/.github/actions/run-unit-tests@main
  with:
    solution-path: ${{ needs.discover_projects.outputs.solution-path }}
    configuration: ${{ inputs.configuration }}
    test-runner-mode: vstest
```

### Advanced (mode from detect action)

```yaml
- id: detect
  uses: SkylineCommunications/_ReusableWorkflows/.github/actions/detect-test-runner@main

- uses: SkylineCommunications/_ReusableWorkflows/.github/actions/run-unit-tests@main
  with:
    solution-path: ${{ needs.discover_projects.outputs.solution-path }}
    configuration: ${{ inputs.configuration }}
    test-runner-mode: ${{ steps.detect.outputs.mode }}
```
