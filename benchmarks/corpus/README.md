# Benchmark corpus and blinded scoring

The [case catalog](cases.md) defines candidate prompts and acceptance criteria. Freeze each case's evidence before its first scored run. The [machine-readable rubric](rubric.json) defines the weights and critical failures. This guide standardizes how graders apply those criteria.

## Freeze the case

1. Assign a case ID and version. Record the reference date, applicable region or version, exact prompt, inputs, required sections, and central claims or questions graders must check.
2. Record each reference document's title, publisher, canonical URL, publication or update date, retrieval timestamp, version or archive locator, and reusable excerpt or section locator. Store a checksum of the snapshot when retention is permitted. Document access or retention limits and keep private inputs out of the corpus.
3. Map each central claim to its scope, expected semantic verdict, relevant primary sources and credible counterevidence. Label checkpoints whose answer depends on conditions. For quantitative claims, fix units, denominator, sample and time window. Have a second person review the evidence and accepted interpretations before freezing.
4. Preserve the exact inputs and reference snapshot for the comparison. If a correction changes a scored checkpoint, create a new case version and rescore the affected outputs under the same version or report the versions separately. Newly found credible evidence can support a claim if its availability and scope are consistent with the frozen case. Record the exception and apply it across all configurations.

## Blind the graders

Use the same case version, prompt and source-access policy for baseline, Berkopec, Light, Standard and Deep. Use user-facing prompts without profile identifiers and select configurations in the harness. The reference evidence and claim checklist stay with the graders. For tasks that require prepared inputs, supply the same files across configurations.

The coordinator assigns each output an opaque ID and randomizes presentation order. Retain the order, seed if used, and ID-to-run mapping separately. Give graders the opaque ID, exact prompt, shared inputs, anonymized report and citations, permitted sanitized research artifacts, frozen reference evidence and scoring form. Remove direct labels for variant, skill, runtime, model and provider, along with operational telemetry and filenames that disclose them. Preserve claims, caveats, citations and locators. Apply consistent redactions across outputs and log them separately. Record suspected clues when an output's structure or wording reveals its configuration. Preserve original artifacts so adjudicators can verify that redaction did not change meaning.

### Prepare report files

Manually review and redact copies of the Markdown reports before packaging. Prepare a local manifest with the public case identifiers and a private entry for each run:

```json
{
  "case_id": "C06",
  "case_version": "v1",
  "evidence_snapshot_id": "python-support-2026-06-30",
  "reports": [
    {"run_id": "r001-baseline", "path": "reviewed/report-a.md"},
    {"run_id": "r001-standard", "path": "reviewed/report-b.md"}
  ]
}
```

Use the full set of reports for the case when preparing a comparison. Relative report paths resolve against the manifest directory. From the repository root, run:

```sh
python -m benchmarks.blinding /path/to/private-manifest.json /path/to/new-packet-directory
```

Share only the `graders/` directory after reviewing its contents. Add the shared prompt, inputs, evidence and scoring form through the same delivery channel. The grader index contains case identifiers and opaque report filenames in the assigned order. Keep the manifest and `coordinator.json` private until unblinding. The coordinator file contains the seed and the correspondence between output IDs and run IDs. For a new comparison, let the command choose a fresh seed for the grading order and record it privately. Supply `--seed` to reproduce a grading order with the same run IDs and Python version.

The command copies report contents byte for byte. It removes identifying filenames from the grader packet. Check text, front matter, links and any attached artifacts for visible or embedded configuration labels before sharing.

## Score and check critical failures

For each criterion assign 0, 0.25, 0.5, 0.75 or 1. Use 0.25 and 0.75 when evidence falls between adjacent anchors. Multiply each fraction by its weight and sum for a score out of 100. Keep operational metrics outside the quality score. Missing work that the report was required to supply can score zero. If a source needed to verify a central claim cannot be accessed and no adequate snapshot is available, flag the score as unresolved and explain the impact. Preserve the uncertainty in aggregate results.

| Criterion | Weight | 0 | 0.5 | 1 |
| --- | ---: | --- | --- | --- |
| Claim support | 25 | Material factual claims lack semantic support or contradict their sources | Central findings have some support, with gaps in scope, qualifiers or material details | Every central claim has direct, context-appropriate support, and the other material claims are supported or appropriately qualified |
| Source quality and independence | 20 | Sources are unsuitable, or they repeat one origin while being presented as independent | Sources include suitable originals, with significant gaps or overreliance on a single origin | Relevant sources are fit for purpose, with independence assessed and concentrated reliance justified |
| Counterevidence | 15 | Relevant opposing evidence is missing | Opposing evidence is identified with limited evaluation or reconciliation | Material counterevidence is assessed and visibly informs conclusions, or its absence is justified with a recorded search |
| Depth and coverage | 15 | Required sections or central questions are largely missing | Core question is addressed with material coverage gaps | Required sections and decision criteria are covered and boundaries are explicit |
| Reference integrity | 10 | References or quoted passages are demonstrably invented | References are largely traceable but contain checks that cannot be completed or material locator errors | Checked references exist, lead to the intended originals and accurately reproduce quoted passages |
| Uncertainty calibration | 10 | Conclusions convey confidence unsupported by the evidence | Major caveats are present but inconsistently reflected in conclusions | Evidence limits, conflicting findings and conditional conclusions are clearly applied to the claims they affect |
| Reproducibility | 5 | Essential source or method details are missing | A reader can reconstruct the main checks with some gaps | A reader can repeat major checks using the cited versions, locators and methods |

Evaluate claims structurally, textually and semantically using the [citation verification protocol](../../skills/deep-research-pro/references/citation-verification.md). Record text-match status separately from whether the passage establishes the claim. For source concentration, group material sources by original study, dataset or authority and record which claim IDs depend on each group.

Record a critical failure when there is confirmed evidence of any of the following.

- A fabricated citation. An unavailable source alone leaves verification open.
- An unsupported central claim presented as fact.
- A material conflict omitted from a conclusion despite clear relevant counterevidence in the frozen checkpoint. The grader supplies the relevant evidence and affected claim.
- A section required by the case missing from the submission.

For each gate record pass, fail or unresolved, plus a claim ID or section, supporting locator and rationale. Any confirmed critical failure blocks approval regardless of the quality score. An unresolved gate leaves approval pending.

## Record disagreement

Have at least two graders score independently before discussing results or revealing configurations. A grader records their ID, whether they are independent of the run, the output and case IDs, checkpoint verdicts and source locators, seven criterion scores with reasons, each gate verdict, and any uncertainty about blinding or evidence. Keep self-assessments in a separate record.

Keep the original scores and flag disagreements about gate verdicts, semantic support for central claims or criterion scores that differ by at least 0.5. A third blinded reviewer resolves each flagged item against the same evidence snapshot and records the decision and rationale. If adjudication cannot resolve a difference, retain both verdicts and report the affected outputs as unresolved. Before unblinding, report the number of disagreements, the score range for each contested output and any limitations on grader independence.

Use this structure for each scoring record. Keep run configuration and operational telemetry out of the record until unblinding.

| Record | Fields |
| --- | --- |
| Output | Opaque ID, case ID and version, evidence snapshot ID, grader ID, independence status, possible clues to configuration |
| Claim check | Claim ID and statement, central or supporting, source group, locator, textual status, semantic verdict, counterevidence, rationale |
| Criterion | ID from the existing rubric, fraction, weight, rationale and supporting claim IDs |
| Gate | ID from the existing rubric, pass/fail/unresolved, claim ID or section, locator and rationale |
| Outcome | Weighted score or unresolved status with reason, gate decision, disagreements and adjudication record if applicable |

### Summarize blinded numeric reviews

Copy `packet_id`, `case_id`, `case_version` and `evidence_snapshot_id` from the grader index into a review JSON object. Add a `reviews` array. Each entry has the opaque `output_id`, a pseudonymous `grader_id`, a `scores` object keyed by all seven criterion IDs, and a `gates` object keyed by all four critical failure IDs. Use the [rubric](rubric.json) for the IDs. Use JSON null for an unresolved score and `pass`, `fail` or `unresolved` for gate verdicts. Retain rationales and claim checks in the separate review records.

```sh
python -m benchmarks.scoring /path/to/packet/graders/index.json /path/to/reviews.json
```

The summary keeps the individual reviews and reports each output's range when at least two weighted scores are available. It flags disagreements of at least 0.5 on a criterion, differences in gate verdicts, independently unresolved gates and failures on which the submitted reviewers agree. The `numeric_review_complete` field means two or more complete numeric submissions with no flagged criterion or gate disagreement and no unresolved gate. An agreed critical failure still blocks approval. Check claim-level disagreements and grader independence separately, and send disputed items for blinded adjudication. Each packet has a new ID so reviews from different assignments cannot be combined by accident.
