# What v4.1 includes

Answer: nothing yet. No v4.1 candidate showed a measured benefit, so all five are deferred (#17). They can be reopened when a benchmark exercises the condition each one targets.

## Evidence reviewed

- [v4.0.0 comparative campaign](../benchmarks/campaigns/2027-v4.0.0/REPORT.md): 45 trials, three closed-input cases. Light, Standard and Deep scored within a few points of each other.
- [C02 component ablation](../benchmarks/campaigns/2027-ablation/REPORT.md): 21 trials. No component removal moved quality beyond Standard's own spread.
- [Profile calibration](CALIBRATION.md): no numeric profile change supported; profiles did not differ in latency or tokens.
- [Validation matrix](VALIDATION.md): host installation, activation and delegation status.

Every campaign used fixed packets, one model and no real delegation (0 worker spawns). None tested open search, persistent state or scientific synthesis.

## Ranking

| Issue | Candidate | Demonstrated benefit | Complexity | Measured cost | Decision |
| --- | --- | --- | --- | --- | --- |
| #12 | Adaptive depth and model routing | None. Profiles tied on quality and cost, so automatic selection has nothing measured to gain; Native mode has no model routing. | High: config, profiles, `SKILL.md`, runtime detection | None | Deferred |
| #13 | Systematic reviews and assisted meta-analysis | None. No corpus case covers it. | High: new workflow, templates and specialist validation | None | Deferred |
| #14 | Persistent evidence cache and incremental updates | None. Closed-input cases have nothing to reuse. | High: cache identity, freshness, privacy | None | Deferred |
| #15 | Optional Obsidian export | None. Output format only; unrelated to research quality. | Medium: exporter and fixtures | None | Deferred |
| #16 | Benchmark dashboard | None for research quality. Two campaigns now exist to compare, which was its precondition. | Medium: importer and views over `summary-*.json` | None | Deferred |

Ranked by benefit, every candidate ties at none. Within that tie, #15 and #16 are the cheapest to build.

## Reopening conditions

- #12: a matched open-search benchmark where profiles differ in quality or measured cost, on a host with real delegation.
- #13: a frozen systematic-review case with a public reference answer.
- #14: a benchmark that reruns a dated question and measures retrieval reuse against a full rerun.
- #15 and #16: a maintainer or user need stated independently of research quality.
