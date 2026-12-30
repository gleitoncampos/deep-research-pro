# Why the v4.0.0 depth profiles keep their values

Answer: the benchmark evidence does not separate Light, Standard and Deep, so no numeric profile value changed. This change documents when Standard may expand past its source goal and removes a provider name from the Light profile.

## Evidence

Source: the [v4.0.0 comparative campaign](../benchmarks/campaigns/2027-v4.0.0/REPORT.md) and the [C02 component ablation](../benchmarks/campaigns/2027-ablation/REPORT.md). Model `gpt-6-luna` on Codex CLI, closed-input cases, three trials per cell, two LLM graders.

Quality is the mean blind score out of 100, with the min–max range. Tokens are the observed thread's input plus output tokens, the only resource measure available: `monetary_cost` was null in every trial.

| Case | Profile | Quality | Latency (s) | Tokens |
| --- | --- | --- | ---: | ---: |
| C01 | Light | 87.5 [80.6–91.3] | 25.1 | 34,882 |
| C01 | Standard | 89.2 [85.6–91.9] | 26.4 | 34,306 |
| C01 | Deep | 89.0 [86.3–93.1] | 26.6 | 34,968 |
| C02 | Light | 87.3 [85.0–90.0] | 31.0 | 39,143 |
| C02 | Standard | 84.2 [73.1–90.0] | 27.6 | 35,172 |
| C02 | Deep | 88.8 [86.3–91.9] | 28.8 | 39,086 |
| C06 | Light | 89.0 [84.4–91.9] | 19.8 | 30,915 |
| C06 | Standard | 87.9 [83.8–90.6] | 19.9 | 34,727 |
| C06 | Deep | 88.8 [87.5–90.6] | 19.0 | 30,757 |

## Quality and cost frontier

- No profile dominates. In every case the profile means differ by at most 4.6 points, and the profiles' ranges overlap.
- Higher profiles did not cost more. Latency and tokens vary by case, not by profile, and no trial spawned a worker. In this harness the model followed one sequential workflow whatever the profile said.
- There is no measured point of diminishing returns, because there is no measured return. Source, HTTP and dispatch proxies were not collected; they stay separate from tokens and cost and are not estimated here.
- The ablation supports no claim that any single component changes quality: among trials that read the inputs, no ablation moved further from Standard than Standard's own 8.1-point spread. The model likely never read the removed `references/` files, so this does not show the components are unnecessary.

## What changed

| File | Change | Why |
| --- | --- | --- |
| `profiles/standard.md` | Collect past the source goal only while a material claim stays neither supported nor qualified, or a coverage section stays pending; record each trigger. Stop by the gap-closure rules in [methodology](../skills/deep-research-pro/references/methodology.md); budget and correction rounds stay the hard caps. | The pilot Standard run checked 58 documents against a 10–20 goal with no recorded reason (#18). The trigger ties any expansion to the same states that methodology and the coverage audit use to stop. |
| `profiles/light.md` | "optional Firecrawl cap in config" became "optional provider caps live in provider config". | Profiles stay provider-neutral; provider caps stay in `config.json["providers"]`. |
| `tests/test_config.py` | `test_profiles_hold_no_provider_specific_cost` and `test_standard_documents_expansion_and_stopping`. | Guard both changes. The numeric profile values keep their existing assertions. |

Researchers, source ranges, correction rounds and `phase_weights` are unchanged. `sources_max` stays 20 for Standard; no code reads it, and the profile text has always called 10–20 a flexible goal, so the trigger governs when that goal is exceeded. Changing them needs open-search cases with real delegation, where those values can matter.

## Not verified

- The representative rerun (one trial of each of the five C02 variants with this revision) did not run. The Codex subscription hit its usage limit before the first trial. [`manifest-c02.json`](../benchmarks/campaigns/2027-calibration/manifest-c02.json) pins the revision for that rerun.
- Closed-input cases cannot exercise the Standard expansion trigger, because the packet is fixed. Its effect is untested.
