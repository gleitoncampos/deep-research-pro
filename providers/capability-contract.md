# Provider capability contract (conceptual)
These are abstract operations, not executable tool names. Map to confirmed host tools.
- search(query, filters, limit) → candidate URLs, snippets, dates and backend metadata; candidates are not evidence.
- fetch(locator, constraints) → retrieved text/document, URL/version/date, access status and page/section locator.
- extract(document, fields) → selected text and metadata retaining source offsets; do not fabricate missing fields.
- search_academic(query, filters) and fetch_pdf(locator) → academic results/documents with identifiers and page references.
- get_usage(operation_id) → measured/estimated/unknown cost, unit, provider and attribution.
- spawn_agent(brief, budget) → real agent ID/state/result, or unavailable.
- select_model(capability, budget) → confirmed model or unavailable.
- persist_artifact(path, data) → authorized path or unavailable.
Record each mapping, constraints, cost upper bound, and returned status. A provider need not implement all operations. Compose tools across providers; use only authorized operations, and disclose missing capabilities. Never simulate provider calls.
