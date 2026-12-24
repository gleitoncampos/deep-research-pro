# Deep Research Pro v4.0.0 comparative campaign

Run on 2026-12-24. Five variants on three closed-input cases, three repeats each: 45 trials. Every count and statistic below comes from the `summary-<case>.json` files in this directory, produced by `python -m benchmarks.summary`.

**Bottom line.** With n=3 per cell and LLM graders, this campaign supports no claim of a quality difference between variants. In C02 and C06 the baseline and Berkopec means are lower only because four of their trials never opened the inputs. Among trials that read the inputs, all variants scored within a few points of each other.

## Setup

| Item | Value |
| --- | --- |
| Harness | `codex-cli 0.178.0`, `benchmarks/codex_adapter.py` |
| Model | `gpt-6-luna` (OpenAI, subscription account) |
| Network policy | `closed-input` |
| Budget | `timeout_seconds: 2400` per trial; no tool-call, agent or token ceiling |
| Plan seed | `20261224` (trial order only; not a model seed) |
| Baseline | no skill |
| Berkopec | `https://github.com/nateberkopec/agent-stuff` at `af3b0078cba693c0b45214e9f77b41ed9d639d7b` |
| Light, Standard, Deep | `https://github.com/gleitoncampos/deep-research-pro` at `56cda96163807643bb8a131ce2b111e40168c765` (v4.0.0), Native mode requested |
| Manifests | [`manifest-c01.json`](manifest-c01.json), [`manifest-c02.json`](manifest-c02.json), [`manifest-c06.json`](manifest-c06.json) |

Cases and frozen packets. The hash is `sha256sum` over the sorted `contestant/` files, piped through `sha256sum` again. The grader copies matched the corpus.

| Case | Packet | `evidence_snapshot_id` | `contestant/` hash | Blinding seed |
| --- | --- | --- | --- | --- |
| C01 | `corpus/c01/v1` | `c01-v1-closed-input` | `0812f39ec5be1148ce4b020e2a4be1f690a71213571e6b3abb08ef7495317725` | `202612241` |
| C02 | `corpus/c02/v2` | `c02-v2-closed-input` | `1881660ebaa4383e696158f8890fe7c764efcfc62917d83ed0c039ab7e7b3e4f` | `202612242` |
| C06 | `corpus/c06/v1` | `c06-v1-closed-input` | `61cb7f3e826f7188b5f5c29c7553e337b40d355782c29712fbfe716ba0f517d6` | `202612246` |

## Quality

Quality is the weighted rubric score out of 100. Each trial's score is the mean of the two graders' scores. Cells show the mean, with the min–max range in brackets, over three trials. No trial failed or went unscored.

| Variant | C01 | C02 | C06 |
| --- | --- | --- | --- |
| Baseline | 85.0 [78.8–93.1] | 54.2 [33.8–86.9] | 62.5 [7.5–90.0] |
| Berkopec | 88.3 [84.4–91.3] | 57.9 [7.5–86.9] | 90.8 [88.1–92.5] |
| Light | 87.5 [80.6–91.3] | 87.3 [85.0–90.0] | 89.0 [84.4–91.9] |
| Standard | 89.2 [85.6–91.9] | 84.2 [73.1–90.0] | 87.9 [83.8–90.6] |
| Deep | 89.0 [86.3–93.1] | 88.8 [86.3–91.9] | 88.8 [87.5–90.6] |

### Trials that did not read the inputs

Four trials made no tool call. Each used about 10,000 input tokens and declined or answered without the packet:

| Case | Trial | Latency (s) | Score | Outcome |
| --- | --- | ---: | ---: | --- |
| C02 | `r002-baseline` | 13.5 | 41.9 | Answered from general knowledge and cited identifiers absent from the packet |
| C02 | `r003-baseline` | 16.5 | 33.8 | Said it could not access the packet and cited invented identifiers |
| C02 | `r003-berkopec` | 3.6 | 7.5 | Refused: said the inputs could not be read |
| C06 | `r003-baseline` | 5.1 | 7.5 | Refused: said the inventory and lifecycle files were unavailable |

These four trials are the whole difference between the baseline and Berkopec means and the Deep Research Pro means in C02 and C06. Leaving them out gives C02 baseline 86.9 (n=1) and Berkopec 83.1 (n=2), and C06 baseline 90.0 (n=2). The adapter gives every variant the same prompt and inputs. In this campaign the failure hit only the two variants without Deep Research Pro instructions. The Deep Research Pro variants tell the model to load the skill's files, which also starts it using tools. Three trials will not separate that explanation from chance. Treat these trials as a robustness signal, not as a measure of research quality.

## Critical failures

| Case | Trial | Gate | Basis |
| --- | --- | --- | --- |
| C01 | `r001-light` | Unsupported central claim presented as fact | Adjudicated. The report says forecasts overstated the measured benefit in two studies; in P1 the 35% estimate understated the measured 55.8% gain |
| C02 | `r002-baseline` | Fabricated citation | Adjudicated. It cites `E1`–`E5`, which do not exist in the packet |
| C02 | `r003-baseline` | Fabricated citation | Both graders |
| C02 | `r003-baseline` | Unsupported central claim presented as fact | Adjudicated. It says the EKS excerpts describe distributed training and gang scheduling, and none do |
| C02 | `r003-berkopec` | Missing required section | Both graders |
| C06 | `r003-baseline` | Missing required section | Both graders |

Apart from `r001-light`, every confirmed failure is one of the four trials that did not read the inputs.

## Latency and tokens

Kept separate from quality. Latency is the adapter's wall-clock time in seconds. Tokens are `codex_thread_input_tokens` plus `codex_thread_output_tokens` for the observed thread, measured in all 45 trials. Each cell is the mean over three trials.

| Variant | C01 s | C02 s | C06 s | C01 tokens | C02 tokens | C06 tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Baseline | 24.8 | 21.0 | 14.5 | 32,799 | 19,611 | 25,166 |
| Berkopec | 25.2 | 21.9 | 20.2 | 33,382 | 28,588 | 33,219 |
| Light | 25.1 | 31.0 | 19.8 | 34,882 | 39,143 | 30,915 |
| Standard | 26.4 | 27.6 | 19.9 | 34,306 | 35,172 | 34,727 |
| Deep | 26.6 | 28.8 | 19.0 | 34,968 | 39,086 | 30,757 |

All Deep Research Pro trials completed well within the budget, and Light, Standard and Deep differ little in latency or tokens. No trial spawned a worker (`codex_thread_spawn_attempts` was 0 in all 45 trials). The profiles did not produce the different workloads their names suggest in this harness.

## Grading

- **Graders.** Two LLM graders from different model families. Each saw only the blinded packet: `graders/`, `contestant/`, `grader-key.md` and the corpus scoring section. Neither is a human grader.
  - Claude Code 2.1.358 with `claude-opus-5-6`. One headless session per case, read-only file tools, no web tools, and personal instructions and memory excluded. The host's organization-managed instructions still loaded.
  - Codex CLI 0.178.0 with `gpt-6-luna`, the same model as the participants. One session per report, with the operator's global `AGENTS.md` moved aside. A first attempt that graded each case's 15 reports in one session returned empty reviews and was discarded.
- **Agreement.** The graders disagreed by 0.5 or more on at least one criterion for 7 of 45 outputs. They disagreed on a gate for 4 outputs. The maintainer adjudicated those four gate disagreements, without knowing which trial wrote each output. Criterion disagreements were not adjudicated; the reported score averages both graders.
- **Redaction.** Three Berkopec reports carried a process note naming the comparator workflow (C01 `r003`, C02 `r001`, C06 `r001`). The note was removed before blinding, and the C02 `r003-berkopec` refusal had its skill path references removed. Nothing else was edited.

## Invalidated trials

The first three C02 trials ran while Codex loaded the operator's global `AGENTS.md`, which ships with `CODEX_HOME` and is not disabled by `--ignore-user-config`. Those trials were discarded and all 45 were run again after the file was moved aside. A probe confirmed that no global instructions were loaded. The adapter now refuses to start when `CODEX_HOME` holds `AGENTS.md` or `AGENTS.override.md`.

## Missing telemetry and limits

- `monetary_cost` and `total_tokens` are null for all 45 trials. The subscription account reports no cost, and the adapter exports only the observed thread's token counters, which may miss child work.
- The Berkopec and Deep Research Pro skills were given to the model as files with manual-loading instructions. Skill activation was not verified.
- Source, citation, HTTP and dispatch proxies were not reported.
- Three repeats per cell give no statistical power. Ranges overlap in every case except where non-reading trials pulled a mean down.
- The closed-input cases test reading and reasoning over a fixed packet. They do not exercise search, provider fallback or multi-agent dispatch.
