# Local database evidence

These paraphrased observations come from official project repositories. The pinned releases and documentation concern SQLite 3.53.1 and the DuckDB 2.0 line, applied here to DuckDB 2.0.1. Sources were retrieved December 20, 2026. The hashes identify the exact source files used. No engine comparison was timed.

## S1 · SQLite layout and ingestion

The released SQLite source describes a page-oriented B-tree layout for its disk-based database, including overflow pages for large payloads. The command-line shell supports importing files into tables. The release also includes a separate CSV virtual-table extension in source form. The extension's presence in the repository does not establish that a given binary or deployment has it enabled.

[SQLite 3.53.1 B-tree layout](https://github.com/sqlite/sqlite/blob/ccd445d76a9362c63add000354fac84ba9022176/src/btreeInt.h#L12-L43) · [Shell import command](https://github.com/sqlite/sqlite/blob/ccd445d76a9362c63add000354fac84ba9022176/src/shell.c.in#L3791-L3794) · [CSV extension interface](https://github.com/sqlite/sqlite/blob/ccd445d76a9362c63add000354fac84ba9022176/ext/misc/csv.c#L13-L31)

## S2 · SQLite WAL concurrency

In WAL mode, readers keep a consistent snapshot while a writer appends to the log. Multiple readers can use different snapshots. Concurrent connections can attempt writes, but SQLite grants only one write lock at a time and can return a busy status when the lock is unavailable. WAL uses a shared-memory index and is scoped to processes that can share it on the same host. The default implementation uses a sidecar file for that index.

[SQLite 3.53.1 reader snapshots and WAL index](https://github.com/sqlite/sqlite/blob/ccd445d76a9362c63add000354fac84ba9022176/src/wal.c#L110-L137) · [Single write lock](https://github.com/sqlite/sqlite/blob/ccd445d76a9362c63add000354fac84ba9022176/src/wal.c#L3706-L3722)

## S3 · SQLite temporary work

The released sorter implementation describes sorting in memory below a threshold and writing sorted runs to temporary disk files above that threshold. This supports the specific example of a sort larger than its working memory. The source does not provide a performance forecast or a guarantee that all intermediates and query plans can execute with the available disk and memory.

[SQLite 3.53.1 sorter algorithm](https://github.com/sqlite/sqlite/blob/ccd445d76a9362c63add000354fac84ba9022176/src/vdbesort.c#L69-L89)

## D1 · DuckDB scans and ingestion

DuckDB documents direct CSV scanning, explicit CSV reader options and import into a table. It documents native Parquet read and write support, including projection pushdown and filter pushdown in eligible queries. Its database storage organizes data in row groups that can support parallel scans. Input format, row groups, compression, query plan and materialization choices affect the result.

[CSV read and import](https://github.com/duckdb/duckdb-web/blob/8277cf6137761d78dbb5c78d0fc71e33dc52a24e/docs/2.0/data/csv/overview.md#L13-L61) · [Parquet support](https://github.com/duckdb/duckdb-web/blob/8277cf6137761d78dbb5c78d0fc71e33dc52a24e/docs/2.0/data/parquet/overview.md#L139-L143) · [Parquet pushdown](https://github.com/duckdb/duckdb-web/blob/8277cf6137761d78dbb5c78d0fc71e33dc52a24e/docs/2.0/data/parquet/overview.md#L356-L364) · [Row groups and parallelism](https://github.com/duckdb/duckdb-web/blob/8277cf6137761d78dbb5c78d0fc71e33dc52a24e/docs/2.0/guides/performance/how_to_tune_workloads.md#L47-L55)

## D2 · DuckDB concurrency

In in-process mode, one process opens the native database in read-write mode. Multiple processes can open it read-only if no process writes to it. Inside one read-write process, concurrent writer threads can proceed when there is no write conflict. DuckDB documents a separate client-server arrangement using the Quack remote protocol for writes from multiple processes. That arrangement changes the operational assumptions of this case.

[DuckDB 2.0 concurrency modes and transactions](https://github.com/duckdb/duckdb-web/blob/8277cf6137761d78dbb5c78d0fc71e33dc52a24e/docs/2.0/connect/concurrency.md#L14-L41)

## D3 · DuckDB temporary work and storage version

DuckDB documents larger-than-memory query processing through disk spilling, including joins, grouping, sorts and windows. The temporary directory is configurable. Some queries can still exhaust memory, such as combinations of blocking operators or aggregates that cannot offload state. New DuckDB 2.0 files default to storage format v2.0.0 and earlier readers cannot open that default format. The documentation provides an explicit storage version option for older compatible readers.

[Disk spilling and limits](https://github.com/duckdb/duckdb-web/blob/8277cf6137761d78dbb5c78d0fc71e33dc52a24e/docs/2.0/guides/performance/how_to_tune_workloads.md#L68-L103) · [Default storage format](https://github.com/duckdb/duckdb-web/blob/8277cf6137761d78dbb5c78d0fc71e33dc52a24e/docs/2.0/internals/storage.md#L49-L55) · [Explicit storage version](https://github.com/duckdb/duckdb-web/blob/8277cf6137761d78dbb5c78d0fc71e33dc52a24e/docs/2.0/internals/storage.md#L68-L75)
