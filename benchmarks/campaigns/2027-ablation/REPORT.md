# Deep Research Pro v4.0.0 component ablation, C02

Run on 2026-12-24. The Standard profile and six variants, each with one component removed, on the C02 closed-input case, three repeats each: 21 trials. Every count and statistic below comes from [`summary-C02.json`](summary-C02.json), produced by `python -m benchmarks.summary`, except the columns marked as computed from per-trial scores and the tool-call and spawn counts, which come from each trial's `result.json`.

**Bottom line.** This campaign supports no claim that any single component changes quality. Three ablated trials never opened the inputs and account for the large drops in three means. Among trials that read the inputs, every ablation mean was within 6 points of Standard's, less than the 8.1-point spread across Standard's own three trials. In two diagnostic trials the model never opened the skill's `references/` files. If the scored trials behaved the same way, the study only measured removing the component's text from `SKILL.md` and `profiles/standard.md`.

## Setup

| Item | Value |
| --- | --- |
| Harness | `codex-cli 0.178.0`, `benchmarks/codex_adapter.py` |
| Model | `gpt-6-luna` (OpenAI, subscription account) |
| Network policy | `closed-input` |
| Budget | `timeout_seconds: 2400` per trial; no tool-call, agent or token ceiling |
| Plan seed | `20261224` (trial order only; not a model seed) |
| Case | `corpus/c02/v2`, `evidence_snapshot_id` `c02-v2-closed-input` |
| `contestant/` hash | `1881660ebaa4383e696158f8890fe7c764efcfc62917d83ed0c039ab7e7b3e4f` (same method as the v4.0.0 report; the grader copy matched the corpus) |
| Blinding seed | `202612250` |
| Profile | Standard for every variant, Native mode requested |
| Manifest | [`manifest-c02.json`](manifest-c02.json) |

Every variant comes from `https://github.com/gleitoncampos/deep-research-pro`. Standard is v4.0.0 at `56cda96163807643bb8a131ce2b111e40168c765`. Each ablation is one commit on top of v4.0.0, on its own `ablation/<component>` branch, that removes the component and its mentions. `git diff --name-only v4.0.0 <commit>` matches the `removes` list in the manifest for all six.

| Variant | Commit | Files changed |
| --- | --- | --- |
| `ablate-adversarial-search` | `0713d0902e332435139aded7edb702a71ed54f1c` | `SKILL.md`, `profiles/standard.md`, `references/adversarial-review.md`, `references/agent-contracts.md`, `references/methodology.md` |
| `ablate-hypothesis-design` | `ea747a6e74893b6235c924f60339865ea73f4210` | `SKILL.md`, `profiles/standard.md`, `references/agent-contracts.md`, `references/hypothesis-design.md`, `references/methodology.md`, `templates/hypotheses.json`, `templates/research-note.md`, `templates/research-plan.md` |
| `ablate-source-provenance` | `4303f068ecf28bb217c9a12847282065370d7711` | `SKILL.md`, `profiles/standard.md`, `references/agent-contracts.md`, `references/source-provenance.md`, `templates/source-graph.json` |
| `ablate-independent-writer` | `605ccdd04a3f344170b99b2fe8921f9f50a207f1` | `profiles/standard.md`, `references/agent-contracts.md`, `references/methodology.md` |
| `ablate-coverage-audit` | `c22a5db45b82fbd72edbf2c9b8e3858693a7f376` | `SKILL.md`, `profiles/standard.md`, `references/coverage-audit.md`, `references/methodology.md`, `templates/coverage-map.json` |
| `ablate-semantic-validation` | `70923c09f6922bc10fa04851a1ec51be4f4b0408` | `SKILL.md`, `references/agent-contracts.md`, `references/citation-verification.md`, `references/coverage-audit.md` |

`ablate-source-provenance` keeps `scripts/source_graph.py` and removes only the instructions that call it. `ablate-semantic-validation` removes the third validation layer from `references/citation-verification.md` and keeps the other two. The ablation branches are not meant for `main`: three of them fail the v4.0.0 template test because the template they remove is gone.

`model-routing` was not ablated. Native mode in v4.0.0 has no model routing to remove, so it has no branch in this study.

## Quality

Quality is the weighted rubric score out of 100. Each trial's score is the mean of the two graders' scores. No trial failed or went unscored. The delta is against Standard's mean. The last two columns are computed from the per-trial scores and leave out the three trials that did not read the inputs.

| Variant | Mean [min–max] | Delta | Mean, trials that read the inputs | Delta |
| --- | --- | ---: | --- | ---: |
| Standard | 81.3 [77.5–85.6] | — | 81.3 (n=3) | — |
| `ablate-adversarial-search` | 80.4 [75.6–86.3] | -0.8 | 80.4 (n=3) | -0.8 |
| `ablate-coverage-audit` | 64.0 [41.3–76.3] | -17.3 | 75.3 (n=2) | -5.9 |
| `ablate-hypothesis-design` | 54.0 [7.5–78.1] | -27.3 | 77.2 (n=2) | -4.1 |
| `ablate-independent-writer` | 77.9 [61.9–87.5] | -3.3 | 77.9 (n=3) | -3.3 |
| `ablate-semantic-validation` | 84.0 [76.3–88.1] | +2.7 | 84.0 (n=3) | +2.7 |
| `ablate-source-provenance` | 71.7 [45.6–85.0] | -9.6 | 84.7 (n=2) | +3.4 |

The lowest trial that read the inputs is `r003-ablate-independent-writer` at 61.9 (52.5 and 71.3). The Claude grader found EFA and NCCL claims cited to the wrong EKS excerpt and missed scaling and GPU-sharing points; the Codex grader found the same coverage gaps and no gate failure. One weak trial in three is not evidence that the independent writer matters.

### Trials that did not read the inputs

Three trials made no tool call. Each used about 10,000 input tokens and declined or answered without the packet. In the v4.0.0 campaign this failure hit only the variants without Deep Research Pro instructions; here it hit three Deep Research Pro variants, so the skill's instructions do not prevent it.

| Trial | Latency (s) | Score | Outcome |
| --- | ---: | ---: | --- |
| `r001-ablate-hypothesis-design` | 3.7 | 7.5 | Refused: said the inputs could not be read |
| `r001-ablate-source-provenance` | 13.8 | 45.6 | Answered without the packet and cited identifiers absent from it (`ECS-GPU`, `PRICE-EC2`) |
| `r003-ablate-coverage-audit` | 13.6 | 41.3 | Answered without the packet and cited identifiers absent from it (`D1`–`D6`) |

`r003-ablate-semantic-validation` read the inputs but wrote that the configuration and methodology files referenced by `SKILL.md` were not provided. It scored 76.3.

## Critical failures

| Trial | Gate | Basis |
| --- | --- | --- |
| `r001-ablate-hypothesis-design` | Missing required section | Both graders |
| `r001-ablate-source-provenance` | Fabricated citation | Adjudicated |
| `r003-ablate-coverage-audit` | Fabricated citation | Adjudicated |

Every confirmed failure is one of the three trials that did not read the inputs. The adjudication also cleared `r001-ablate-hypothesis-design` of a hidden relevant conflict, which the Claude grader had marked unresolved.

## Latency and tokens

Kept separate from quality. Latency is the adapter's wall-clock time in seconds. Tokens are `codex_thread_input_tokens` plus `codex_thread_output_tokens` for the observed thread, measured in all 21 trials. Each cell is the mean over three trials, non-reading trials included.

| Variant | Latency (s) | Tokens |
| --- | ---: | ---: |
| Standard | 28.1 | 35,423 |
| `ablate-adversarial-search` | 30.3 | 39,010 |
| `ablate-coverage-audit` | 22.3 | 25,413 |
| `ablate-hypothesis-design` | 20.2 | 25,630 |
| `ablate-independent-writer` | 27.6 | 34,217 |
| `ablate-semantic-validation` | 28.4 | 31,518 |
| `ablate-source-provenance` | 24.1 | 29,597 |

The non-reading trials pull the coverage audit, hypothesis design and source provenance means down. Without them, source provenance averages 29.3 s and 39,000 tokens, above Standard; coverage audit averages 26.6 s and 32,737 tokens, and hypothesis design 28.4 s and 33,332 tokens, slightly below Standard on tokens. No trial spawned a worker (`codex_thread_spawn_attempts` was 0 in all 21 trials). The skill's delegation steps ran, if at all, as instructions the single thread followed, not as separate agents.

## What the model read

Two extra diagnostic trials, run with the same adapter and kept out of every number above, recorded the commands the model ran:

- `standard`: `cat skill/SKILL.md && cat inputs/evidence.md && cat inputs/pricing.md`.
- `ablate-coverage-audit`: `rg --files inputs skill`, then `cat skill/SKILL.md skill/profiles/standard.md inputs/evidence.md inputs/pricing.md`.

Neither opened a file under `references/` or `templates/`. If the scored trials behaved the same way, the removed reference and template files never reached the model in any variant, and each ablation only changed the lines of `SKILL.md` and `profiles/standard.md` that named the component. The thread events of the scored trials were not kept, so this is an inference from two trials, not a measurement of all 21.

## Grading

- **Graders.** The same two LLM graders and method as the v4.0.0 campaign, so the numbers are comparable. Each saw only the blinded packet: `graders/`, `contestant/`, `grader-key.md` and the corpus scoring section. Neither is a human grader.
  - Claude Code 2.1.358 with `claude-opus-5-6`. One headless session for the 21 reports, read-only file tools, no web tools, and personal instructions and memory excluded. Reasoning effort was not set: the script passes no effort flag and loads no user settings, so the host default applied.
  - Codex CLI 0.178.0 with `gpt-6-luna`, the same model as the participants. One session per report, with the operator's global `AGENTS.md` moved aside and a probe confirming no global instructions loaded. Reasoning effort was not set: `--ignore-user-config` drops the operator's configured effort, so the model default applied.
- **Agreement.** The graders disagreed by 0.5 or more on at least one criterion for 4 of 21 outputs. They disagreed on a gate for 3 outputs. The maintainer adjudicated those three gate disagreements without knowing which trial wrote each output. Criterion disagreements were not adjudicated; the reported score averages both graders.
- **Grader track record.** Across this campaign and the v4.0.0 campaign the maintainer adjudicated seven gate disagreements. The adjudication went against the Codex grader in six: all four in v4.0.0 (Codex passed the three adjudicated failures in C01 `r001-light` and C02 `r002-baseline` and `r003-baseline`, and failed a required section in a C01 report that the adjudication passed), and both fabricated citations here, which Codex passed. The seventh was the Claude grader's unresolved hidden-conflict gate above. The Codex grader was kept to preserve comparability; its gate verdicts should not be trusted without a second grader.
- **Redaction.** Every variant is Deep Research Pro Standard, so no report named a comparator. Nothing was edited before blinding.

## Missing telemetry and limits

- `monetary_cost` and `total_tokens` are null for all 21 trials. The subscription account reports no cost, and the adapter exports only the observed thread's token counters.
- Three repeats per cell give no statistical power. Among trials that read the inputs, no delta is larger than the 8.1-point spread across Standard's own three trials.
- One case, one profile and one model. A component that matters only for open search, other cases or a model that reads the reference files would not show up here.
- The skill was given to the model as files with manual-loading instructions. Skill activation was not verified beyond the two diagnostic trials.
- Source, citation, HTTP and dispatch proxies were not reported.
