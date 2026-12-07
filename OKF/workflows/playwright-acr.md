---
type: workflow
title: Playwright Docker ACR Workflow
description: Package a .NET live-service test project and push the image to Azure Container Registry for Skyline repositories only.
status: draft
tags: [active-workflow]
resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/.github/workflows/Playwright%20Docker%20ACR%20Workflow.yml
generated: {by: "process:github-copilot", at: "2026-12-04T14:21:14Z"}
sources:
  - id: workflow
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/52d9e25b01f572c3cb627858d15024050d535852/.github/workflows/Playwright%20Docker%20ACR%20Workflow.yml
  - id: resolver
    resource: https://github.com/SkylineCommunications/_ReusableWorkflows/blob/52d9e25b01f572c3cb627858d15024050d535852/.github/actions/resolve-oidc/action.yml
---

# Playwright Docker ACR Workflow

**Skyline repositories only.** Do not call this workflow from outside Skyline. The supported [caller setup](https://github.com/SkylineCommunications/_ReusableWorkflows/blob/main/README.md#playwright-docker-acr-workflow) uses Skyline's LiveService OIDC identity to push images.

Call this to **build an image**, not to run the browser tests. The first job that builds caller code runs `dotnet publish` in Release mode and uploads `playwright-tests-publish`. The image job downloads those files, builds with the caller's Dockerfile and pushes to Azure Container Registry (ACR). It does not wait for a release tag: choose a caller trigger on which pushing an image is appropriate.

## Caller contract

| Input | Type | Meaning |
| --- | --- | --- |
| `csproj-path` | string, required | Repository-relative path to the test project. |
| `image-name` | string, required | Lowercase image name without the registry. |
| `dockerfile-path` | string | Defaults to `Dockerfile` at the repository root. |
| `image-tag` | string | Defaults to `latest`. |
| `include-sha-tag` | boolean | Defaults to `false`; when true, push a second tag for the commit SHA. |

**Secrets:** The workflow declares three optional secrets for non-OIDC login: `LIVESERVICETESTS_ACR_LOGIN_SERVER`, `LIVESERVICETESTS_ACR_USERNAME` and `LIVESERVICETESTS_ACR_PASSWORD`. They are not needed for Skyline OIDC and do not provide a supported path for external callers. The workflow exposes no caller-supplied OIDC ID inputs.

**Outputs:** No workflow outputs. The published image is the result; the intermediate Actions artifact is retained for one day.

**Permissions:** No workflow-level override. The .NET publish job requests `contents: read`, `packages: read`, `id-token: write`; the Docker job requests `contents: read`, `id-token: write`. CI feed access and ACR push use distinct identities.
