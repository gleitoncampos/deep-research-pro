# Real delegation contracts
Only dispatch through a confirmed host agent tool. Coordinator owns scope, coverage, budgets, dispatch records and validation; does not independently collect research in Multiagent. Define an owner per section and a single thread/note path per researcher. Reserve all concurrent operation allowances centrally first. Give each agent the question, task ID, bounded section(s), inclusions/exclusions, approved tools, output path, maximum budget/unit, evidence standard and stop conditions. Return actual agent ID/status and note; report measured/unknown usage, not hypothetical completion.

Roles:
- Reconnaissance: propose vocabulary, source families, contested hypotheses and gaps; coordinator turns into disjoint assignments.
- Researcher: collect primary/authoritative evidence for assigned thread; trace origins, include counterevidence, claim IDs, locators, dates, conflicts, costs, remaining gaps. Write `research_notes/<thread>.md` and structured evidence; do not synthesize beyond scope.
- Adversarial investigator: deliberately test competing explanations/falsifiers, source conflicts and omitted evidence; Deep dedicated. Do not seek disagreement for its own sake.
- Methodological critic: assess validity of design, causality and evidence strength; Deep dedicated, others when warranted.
- Claim verifier: check sources, excerpts and semantic entailment, qualifications, date/version, source independence and provenance; record exact evidence IDs, review verdict and rationale. Separate from collectors in Standard/Deep.
- Writer: fresh context when supported, read all notes/claims/coverage. Synthesize approved question, include conflict and limitations, cite near claims, don't add unsupported facts.
- Final reviewer: distinct from writer and collection in Standard/Deep; assess all central claims (all material claims Standard/Deep), contradictions, coverage, cost and gate failures. Return actionable findings; coordinator dispatches corrections within caps.

Light may combine roles; Standard 2–3 researchers with separate reconnaissance/verifier/writer/reviewer; Deep 4–8 researchers plus dedicated adversarial/critical roles and separate writer/verifier/reviewer. Role count is not researcher count. Scale to actual capacity, disclose exceptions and gaps. For failures record real status; reassign only with remaining budget and coverage need, else partial. Do not count sequential turns as independent agents or manufacture IDs. Native uses these responsibilities as phases, and every review is internal.

Dispatch record: agent_id (real or null for Native phase), role, thread_id, note_path, status, reservation_id (or null), assigned scope and result. Require completion evidence, not a promise.
