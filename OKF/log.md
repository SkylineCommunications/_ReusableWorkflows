# Bundle history

## 2026-12-04

- **Initialization:** Created the [workflow catalog](workflows/index.md) and four shared concepts from the public repository's [`main` snapshot at `52d9e25`](https://github.com/SkylineCommunications/_ReusableWorkflows/tree/52d9e25b01f572c3cb627858d15024050d535852). The inventory uses `on.workflow_call`, including the compiled OKF entry point, rather than assuming every YAML file is reusable.
- **Review:** Initial AI-authored draft based on static source inspection. No human sign-off or live pipeline run is implied. Open contract questions are linked from the [bundle index](index.md).
- **Clarification:** Corrected the [Master](workflows/master.md) caller examples to select a solution by file name. The maintainer clarified that [Playwright ACR](workflows/playwright-acr.md) is for Skyline repositories only; this is usage guidance, not a new runtime restriction.
