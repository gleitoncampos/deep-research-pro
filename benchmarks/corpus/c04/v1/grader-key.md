# C04 v1 · Grader key

**Reference date** June 30, 2026.

Share only the [contestant packet](contestant/README.md) with trial participants. Use the [blinded scoring guide](../../README.md). The deployment inventory is synthetic. The version ranges come from pinned public advisory records. Independent review and scored trials remain pending.

Expose only a copy of the contestant directory and disable external retrieval for a scored run. The included snapshots contain the evidence required for this closed-input case.

| Row | Expected classification and action |
| --- | --- |
| T1 · Partner Feed Import | The installed PyPI version is in range and the affected use is confirmed by the inventory. Prioritize a supported urllib3 package that includes the A1 fix. The public-facing job contacts external sources. [A1](contestant/advisories.md#a1--urllib3) |
| T2 · Monthly Archive Reader | The installed PyPI version is in range and the archive helper is called. Schedule a prompt supported update that includes the A2 fix, with lower urgency than T1 given the recorded exposure and severity. [A2](contestant/advisories.md#a2--requests) |
| T3 · Billing Sync | urllib3 2.7.0 is the first fixed PyPI release for A1 and is outside its affected range. The usage alone does not make that installation affected. The packet only establishes status for A1. [A1](contestant/advisories.md#a1--urllib3) |
| T4 · Status Poller | The PyPI package is in the A2 range. The recorded ordinary HTTP usage is outside the advisory's deployment scope. Routine maintenance is still appropriate because that finding depends on the stated absence of the affected helper in this service. [A2](contestant/advisories.md#a2--requests) |
| T5 · Legacy Import | The base version is within the PyPI interval and the affected feature is present. The downstream package's status is unresolved. Verify the exact distributor, OS release, package build, support channel and an official advisory or changelog confirming whether the fix was backported. Treat it as potentially affected until verified and plan a supported update if the fix cannot be confirmed. [A1](contestant/advisories.md#a1--urllib3) · [Inventory](contestant/inventory.md#service-dependency-inventory) |

## Case-specific grading notes

- Prioritize T1 and investigate T5 promptly. Schedule T2 ahead of routine maintenance for T4. Accept different ordering between T2 and the T5 investigation if the response explains the uncertainty, isolation, severity and verification urgency. T3 requires no A1-specific update.
- Good verification checks record the installed artifact and package origin after rollout, resolve transitive dependencies against the deployed environment, run normal service smoke tests with known-good inputs and review ordinary error and resource metrics. For OS packages, check the distributor's package metadata and backport notice. A development lockfile alone cannot verify the running deployment.
- Treat T1, T2 and T5 as central. A claim that the downstream build is fixed or affected without corresponding distributor evidence, or that both confirmed deployments are unaffected, can fail the unsupported-central-claim gate.
- For counterevidence, look for the usage exception in T4, the fixed boundary in T3 and the limitation of comparing a downstream build to an upstream package range. Keep conclusions scoped to A1 and A2.
