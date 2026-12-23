# Service dependency inventory

This is a fictional inventory as of June 30, 2026.

| Row | Service | Installed package | Package origin | Deployment observations |
| --- | --- | --- | --- | --- |
| T1 | Partner Feed Import | urllib3 2.6.2 | PyPI | Public-facing. Streams compressed responses from external partners using the feature covered by A1. |
| T2 | Monthly Archive Reader | requests 2.32.5 | PyPI | Internal job with restricted service access. Calls the archive helper covered by A2. |
| T3 | Billing Sync | urllib3 2.7.0 | PyPI | Internal scheduled job that uses the feature covered by A1. |
| T4 | Status Poller | requests 2.32.5 | PyPI | Internal job making ordinary HTTP requests only. The application and its dependencies do not call the archive helper covered by A2. |
| T5 | Legacy Import | urllib3 2.6.2-4vendor2 | OS distributor package | Runs inside a private network and uses the feature covered by A1. The base version is known. The distributor, supported channel and backport status are unverified. |
