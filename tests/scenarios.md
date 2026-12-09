# Behavioral scenarios (synthetic inputs; not live agent benchmarks)
| ID | Input | Expected result |
|---|---|---|
| A1 | Deep adaptive, unapproved | No full collection; await approval |
| A2 | Standard adaptive, clear | Proceed within authorization |
| A3 | Light adaptive, material ambiguity | Clarify scope before collection |
| A4 | Autonomous, critical unknown cap | Partial/alternative authorized operation only |
| A5 | Auto, no delegation | Native declared before collection |
| A6 | Isolation required, no delegation | Block/partial, not fake agents |
| A7 | Firecrawl absent, native search/fetch | Continue, at most one optional suggestion |
| A8 | User declined installation | Continue without renewed insistence |
| A9 | Autonomous, no Firecrawl | No installation pause |
| A10 | Crawler fetch only | Compose with authorized search |
| A11 | Search without fetch | Cannot verify; partial or provided sources |
| A12 | Multiagent worker fails | Actual failure recorded; reassign only within budget or gap |
| A13 | Multiagent coordinator | Delegates collection and corrections, reviews actual notes |

A1–A11 covered by deterministic decision helper fixtures where applicable; A12/A13 are documented behavioral expectations, live orchestration pending. No agent dispatch was performed in these fixtures.
