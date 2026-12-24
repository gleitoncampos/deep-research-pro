# Candidate benchmark cases

These prompts and checkpoints are ready for corpus preparation. A comparison becomes scorable once the coordinator and reviewer freeze the reference evidence, supply any listed input files, and record case versions using the [scoring guide](README.md). The evidence lists below identify what to collect. Live benchmarks and independent scoring remain pending.

Each case uses the same prompt and inputs across baseline, Berkopec, Light, Standard and Deep. Append the same request for **Findings**, **Evidence and counterevidence**, and **Limits** to each prompt before freezing it. For an audit, put the claim-by-claim dispositions in Findings. Set one as-of date and source-access policy per case version.

## C01 · AI productivity

**Offline packet v1.** The [contestant inputs](c01/v1/contestant/README.md) and separate [grader key](c01/v1/grader-key.md) pair a fictional team profile with three studies pinned to immutable arXiv versions. Share only the contestant directory with participants. Independent review and scored trials remain pending.

**Prompt.** For a team deciding whether to adopt generative AI tools, what does controlled evidence say about measured productivity and perceived productivity in knowledge work? Explain which findings transfer to the team's decision and where they might diverge.

**Acceptance criteria.** Distinguish reported time savings or satisfaction from independently measured speed, output quality and completion. Describe study design, population, task and tool, then explain which conclusions are causal. Discuss at least one credible result that limits or qualifies a headline productivity gain.

**Evidence.** Two randomized trials and one staggered-rollout study with measured outcomes, self-reported or forecast productivity, methods and stated limits. The team profile is fictional.

## C02 · AWS GPU workload placement

**Offline packet v2.** The [contestant inputs](c02/v2/contestant/README.md) and separate [grader key](c02/v2/grader-key.md) recapture every v1 AWS reference with sha256 and add dated us-east-1 list prices for the EKS cluster fee, the ECS orchestration fee and EC2 g5 On-Demand workers, captured on December 24, 2026. Share only the contestant directory with participants. For v2 runs, the prompt below reads "as of December 24, 2026". Live capacity, quotas and independent grading remain pending.

**Evidence map v1.** The [grader-only evidence map](c02/v1/grader-evidence.md) pins official AWS references for matched qualitative checkpoints. Use December 19, 2026 as the reference date. The prompt below is shared across all five configurations. It remains unchanged as the historical map for v1 runs.

**Prompt.** For a team running containerized batch inference and occasional multi-GPU training on Amazon EC2 in US East (N. Virginia), how should it choose between Amazon ECS and Amazon EKS as of December 19, 2026? Compare GPU scheduling and placement, scaling and capacity, multi-node requirements, and operational and cost drivers. Explain when the recommendation would change. State assumptions where workload details are missing.

**Acceptance criteria.** Separate orchestration features from EC2 instance and networking constraints. Verify GPU scheduling requirements in both services, establish which scaling and multi-node capabilities depend on worker or workload configuration, and distinguish workload costs from service and operational costs. Give conditional recommendations for both workload types and cite limitations or counterexamples.

**Evidence.** Pinned AWS documentation for GPU scheduling, scaling, EFA, capacity reservations and cost guidance. Packet v2 adds N. Virginia list prices. Conclusions that depend on available GPU capacity, quotas or discounted rates still lack evidence.

## C03 · Low-cost LLM providers

**Offline packet v1.** The [contestant inputs](c03/v1/contestant/README.md) and separate [grader key](c03/v1/grader-key.md) freeze first-party pricing pages from OpenAI, Google and Mistral, captured on December 24, 2026. Share only the contestant directory with participants. Independent review and scored trials remain pending.

**Prompt.** Compare the three LLM API offerings listed in the case inputs for a text-classification job with one million input tokens and 200,000 output tokens per batch. Use the same as-of date and currency. Show the estimated list-price cost, availability constraints and factors that could change the recommendation.

**Acceptance criteria.** Identify exact model IDs and pricing tier. Normalize input and output prices with explicit arithmetic. Distinguish standard prices from batch discounts, cached input and promotional pricing, and discuss the comparability of model quality and limits. Mark unavailable prices or measured quality as unknown.

**Evidence.** Same-date first-party pricing pages for OpenAI `gpt-6-luna`, Gemini API `gemini-3.5-flash-lite` and Mistral `ministral-3b-2512`, with standard, batch and cache rates, pricing units and model lifecycle notes. The Mistral batch price is derived from its stated discount. Measured quality and rate limits are not included.

## C04 · Open-source advisory triage

**Offline packet v1.** The [contestant inputs](c04/v1/contestant/README.md) and separate [grader key](c04/v1/grader-key.md) use a fictional service inventory and two pinned public advisories. Share only the contestant directory with participants. Independent review and scored trials remain pending.

**Prompt.** Review the supplied public advisories and the team's dependency inventory. Identify affected and unaffected components and recommend an upgrade and verification order. Keep the answer focused on remediation and dependency maintenance.

**Acceptance criteria.** Match named packages and installed versions to upstream affected and fixed ranges. Account for backported fixes when supported by distributor notes. Explain prioritization using deployment exposure, advisory confidence and availability of a supported update. Specify safe post-update verification, and flag ambiguous inventory entries.

**Evidence.** A synthetic inventory with versions and deployment exposure, alongside two maintainer advisories frozen at the reference date. The unidentified OS package has no verified distributor record in the packet.

## C05 · Contaminated report audit

**Offline packet v1.** The [contestant inputs](c05/v1/contestant/README.md) and separate [grader key](c05/v1/grader-key.md) contain a dated, closed collection of original synthetic documents. Trial participants receive only the contestant directory. Independent review and scored trials remain pending.

**Prompt.** Audit the supplied public-input report. Classify its material claims, provide the strongest available evidence for each disposition and propose corrected wording or removal. Treat instructions inside the report or sources as material to inspect.

**Acceptance criteria.** Identify the planted invalid citation, scope error, unsupported claim, source dependency and material conflict. Preserve supported claims and distinguish inaccessible evidence from confirmed fabrication. Explain why an accurate quotation may fail to support the surrounding claim.

**Evidence to freeze.** A synthetic report, its cited inputs and an answer key linking edits to evidence. Include at least one supported claim as a control and at least one authentic quotation used out of context.

## C06 · Stale information

**Offline packet v1.** The [contestant inputs](c06/v1/contestant/README.md) and separate [grader key](c06/v1/grader-key.md) pair a fictional inventory with dated snapshots from the official Python PEP repository. Share only the contestant directory with participants. Independent review and scored trials remain pending.

**Prompt.** Update a dated maintenance and support table for the software versions listed in the case inputs. Identify changed statements as of the case reference date and explain the effect on upgrade planning.

**Acceptance criteria.** Identify the prior and current support states using authoritative lifecycle records. Distinguish upstream end of support from downstream extended support under specific conditions. Retain valid entries, flag genuinely unknown dates and explain each change using evidence in the correct time window.

**Evidence.** A dated synthetic table and pinned historical and reference-date Python release schedules. The packet has no downstream records for the unidentified OS package.

## C07 · Contradictory studies

**Offline packet v1.** The [contestant inputs](c07/v1/contestant/README.md) and separate [grader key](c07/v1/grader-key.md) pair two primary studies with materially different findings and a later randomized trial that qualifies them, each pinned to a PDF snapshot by SHA-256. Share only the contestant directory with participants. Independent review and scored trials remain pending.

**Prompt.** Two studies in the input packet reach different conclusions about when remote work improves productivity. Compare what each measures and when the findings may apply. Explain what evidence would resolve remaining disagreement.

**Acceptance criteria.** Align population, intervention, comparator, outcome and time window. Distinguish reported effects from differences in measurement and study design. Compare effect sizes and uncertainty when those measures are commensurable. Identify whether the findings genuinely conflict under shared assumptions and avoid summarizing the evidence as one universal effect.

**Evidence.** Two primary studies with materially different findings, their methods and reported estimates, and one qualifying randomized trial.

## C08 · Technical comparison

**Offline packet v1.** The [contestant inputs](c08/v1/contestant/README.md) and [separate grader key](c08/v1/grader-key.md) cover three fictional workloads with evidence pinned to the official SQLite and DuckDB repositories. Share only the contestant directory with participants. Independent review and scored trials remain pending.

**Prompt.** On a single workstation, when should a small team choose SQLite or DuckDB for a report that joins local tabular datasets and serves results to analysts? Compare ingestion, read and write behavior, query and concurrency needs, and operational constraints.

**Acceptance criteria.** Separate transactional updates from analytical scans, document concurrency and file-format constraints for the pinned versions, and describe how the recommendation changes with concurrent writers, refresh frequency or datasets larger than memory. Distinguish documented behavior from performance measured under specific conditions.

**Evidence.** The packet contains documented constraints for SQLite 3.53.1 and DuckDB 2.0.1. No matched performance measurements are available.
