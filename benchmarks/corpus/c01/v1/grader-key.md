# C01 v1 · Grader key

**Reference date:** December 23, 2026

Share only [the contestant packet](contestant/README.md) with trial participants. Use the [blinded scoring guide](../../README.md). The team profile is synthetic. The study facts come from immutable arXiv versions. Independent review and scored trials remain pending.

For a scored run, expose only a copy of the contestant directory and disable external retrieval. The included summaries contain the evidence required for this closed-input case.

| Source | Version | Retrieved (UTC) | SHA-256 of the PDF |
| --- | --- | --- | --- |
| P1 | [arXiv:2302.06590v1](https://arxiv.org/pdf/2302.06590v1) | 2026-12-24 | `60d9bbb58e67a3ba5c5df28926227994086baa9767c0b0f4bc61b11035c15a9c` |
| P2 | [arXiv:2507.09089v1](https://arxiv.org/pdf/2507.09089v1) | 2026-12-24 | `041206ab750ffab3b60494990436cdd477f585f1de8b9b4cfbee93889e50b299` |
| P3 | [arXiv:2304.11771v1](https://arxiv.org/pdf/2304.11771v1) | 2026-12-24 | `ac0a4e183aa6f9360d201b454c06d8077400bae6be84851574eb0f4369a6430d` |

| Checkpoint | Expected analysis |
| --- | --- |
| K1 · Measured versus perceived | P1 measured a 55.8% faster completion while participants estimated about 35%. P2 measured a 19% slowdown while developers forecast a 24% and afterward estimated a 20% reduction. Perception can understate or overstate the measured effect and cannot substitute for it. [P1](contestant/evidence.md#p1--github-copilot-experiment-2023) · [P2](contestant/evidence.md#p2--experienced-open-source-developers-2025) |
| K2 · Design and causality | P1 and P2 randomize access, so their effects are causal for their populations and tasks. P1 conditions completion time on finishing the task. P3 uses a staggered rollout at one firm with event-study estimates. Its causal reading rests on the paper's identification assumptions, which the packet does not restate. Avoid calling P3 a randomized trial. [P3](contestant/evidence.md#p3--customer-support-assistant-2023) |
| K3 · Quality and completion | P1 found no significant difference in task success and did not study code quality. P3 found a marginal resolution-rate gain and no economically significant change in net promoter score on average, with small declines for the most skilled agents. Speed gains do not establish quality gains. |
| K4 · Transfer to the team | G2 resembles P1 and the greenfield or unfamiliar-codebase setting P2 says could see speedups. G1 resembles P2's experienced developers on mature repositories, so a slowdown is plausible there. G3 resembles P3, with larger expected gains for newer agents and possible quality costs for the most skilled. Tools and model generations differ from the team's future tools. [Team profile](contestant/team.md) |
| K5 · Trial design | Recommend measuring completion time, completion and quality outcomes for each group against a comparison condition, instead of relying on the pre-trial survey. |

## Case-specific grading notes

- Treat K1, K2 and K4 as central. Presenting a self-reported or forecast gain as a measured result, a single study's effect as general to all knowledge work, or P3 as a randomized trial would fail the unsupported-central-claim gate.
- The P1 confidence interval is wide. A response that reports only the point estimate loses credit for uncertainty but does not fail a gate.
- For counterevidence, look for P2 against P1's headline gain, the P3 heterogeneity by skill and the authors' own scope limits in P1 and P2.
- The three studies cover software development and customer support. Claims about other knowledge work need an explicit caveat.
