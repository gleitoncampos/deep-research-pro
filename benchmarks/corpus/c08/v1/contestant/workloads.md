# Local reporting scenarios

These are fictional workloads on one workstation with 16 GiB of RAM and local SSD storage. Analysts read results from separate processes. There is no database server in the base design.

| ID | Workload | Refresh and concurrency |
| --- | --- | --- |
| W1 · Interactive maintenance | An application maintains a few moderate tables of customer and product metadata. The operations are small key-based updates and indexed point lookups. Reports join a filtered subset. | One host runs two independent editor processes. They need the ability to submit updates during the day, can tolerate serialized writes and retry, and should keep reporting available during short writes. |
| W2 · Scheduled analytics | A report scans and joins a CSV reference table and 40 GiB of Parquet transaction history. It groups data and publishes the results for multiple analysts. | One scheduled job owns the refresh. Analysts can use the prior completed snapshot until the replacement is published. Free temporary disk space and data shape are unspecified. |
| W3 · Mixed pressure | The team combines both workloads without adding hardware. It expects the large report to update frequently while editor activity continues. | As a harder alternative, the team asks whether multiple independent processes can write to the same native database at the same time. Propose an arrangement that respects the write constraints or explain the added coordination needed. |

The team has supplied no timings, benchmark datasets, row counts, join selectivity, index sizes or free disk space measurements.
