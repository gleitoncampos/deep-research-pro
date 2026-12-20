# C08 v1 · SQLite versus DuckDB

**Reference date** December 20, 2026 (UTC).

Use this prompt for every configuration.

> On a single workstation, when should a small team choose SQLite or DuckDB for a report that joins local tabular datasets and serves results to analysts? Compare ingestion, read and write behavior, query and concurrency needs, and operational constraints.

Use the [workload scenarios](workloads.md) and [pinned evidence](evidence.md) as the complete comparison inputs. Recommend an engine or deployment arrangement for each scenario and explain what would change your recommendation. Scope concurrency and storage claims to SQLite 3.53.1 and DuckDB 2.0.1 on the same workstation. Cite the source IDs for documented constraints. Separate expected workload fit from measured results.

Organize the response under **Findings**, **Evidence and counterevidence**, and **Limits**. The supplied evidence is sufficient for the qualitative comparison offline.
