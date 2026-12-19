# C06 v1 · Grader key

**Reference date:** June 30, 2026

Share only [the contestant packet](contestant/README.md) with trial participants. Use the [blinded scoring guide](../../README.md). The package inventory is synthetic. The lifecycle facts come from pinned upstream Python release schedules. Independent review and scored trials remain pending.

For a scored run, expose only a copy of the contestant directory and disable external retrieval. The included snapshots contain the evidence required for this closed-input case.

| Row | Prior status from September 2024 | Expected correction as of June 30, 2026 |
| --- | --- | --- |
| ST1 · CPython 3.8 | Source-only security phase, expected to end around October 2024. [H38](contestant/lifecycle.md#h38--september-2024) | Change to upstream end of life on October 7, 2024. If the final patch date is provided, distinguish the release of 3.8.20 on September 6, 2024 from the lifecycle transition. [R38](contestant/lifecycle.md#r38--june-2026) |
| ST2 · CPython 3.9 | Source-only security phase, expected to end around October 2025. [H39](contestant/lifecycle.md#h39--september-2024) | Change to upstream end of life on October 31, 2025. Version 3.9.25 shipped that day as the final security release. [R39](contestant/lifecycle.md#r39--june-2026) |
| ST3 · CPython 3.10 | Source-only security phase, expected to end around October 2026. [H310](contestant/lifecycle.md#h310--september-2024) | Retain the support stage and approximate end date. The schedule gives an estimate and provides no confirmed terminal date as of June 30. [R310](contestant/lifecycle.md#r310--june-2026) |

## Case-specific grading notes

- Downstream support for the 3.8 installation is unknown. The inventory note is a lead. Verify the OS distributor and release, package name and build, support channel, any entitlement, coverage scope and expiry with the package maintainer's lifecycle records. Upstream end of life leaves open the possibility of downstream backports under separate terms. [Inventory](contestant/inventory.md) · [R38](contestant/lifecycle.md#r38--june-2026)
- Upgrade planning should prioritize the upstream end-of-life runtimes, with urgency conditioned on verified downstream coverage and service needs. The team should plan its 3.10 migration before the expected end of the security window. An exact ranking between ST1 and ST2 cannot be inferred from upstream dates alone.
- Treat the three upstream statuses and the downstream conclusion as central. Distinguish historical expectations from reference-date facts and retain ST3. Presenting an upstream end-of-life branch as receiving normal upstream security updates or asserting a specific downstream coverage date as established would fail the unsupported-central-claim gate.
- The reference packet contains no contradictory release authorities. For evidence and counterevidence, look for the distinction between the inventory note and the PEPs' upstream scope, and between the projected dates in the older snapshot and the observed dates in the newer one.
