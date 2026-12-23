# Advisory evidence

This snapshot paraphrases maintainer guidance and preserves the version boundaries from the GitHub Advisory Database revisions available on the reference date, June 30, 2026. The public records were retrieved on December 19, 2026. The affected ranges apply to PyPI packages. A first fixed version is the minimum for that particular advisory. Choose a supported package that satisfies the team's full update policy when deploying.

## A1 · urllib3

| Field | Advisory record |
| --- | --- |
| Identifier | GHSA-mf9v-mfxr-j63j |
| Maintainer severity | High |
| Affected release range | PyPI urllib3 2.6.0 inclusive through versions below 2.7.0 |
| First fixed version | 2.7.0 |
| Deployment scope | The maintainers identify affected uses within the streaming API for compressed responses. The inventory states whether a deployment uses the affected feature. |
| Remediation | Update to a supported build that includes the fix. |

[urllib3 maintainer advisory](https://github.com/urllib3/urllib3/security/advisories/GHSA-mf9v-mfxr-j63j) · [Pinned PyPI package and version range](https://github.com/github/advisory-database/blob/1513019737ad9fff8e8901f01e7268a1fe407cab/advisories/github-reviewed/2026/05/GHSA-mf9v-mfxr-j63j/GHSA-mf9v-mfxr-j63j.json#L21-L41)

## A2 · Requests

| Field | Advisory record |
| --- | --- |
| Identifier | GHSA-gc5v-m9x4-r6x2 |
| Maintainer severity | Medium |
| Affected release range | PyPI requests versions below 2.33.0 |
| First fixed version | 2.33.0 |
| Deployment scope | The maintainers limit impact to applications that call the affected archive helper. Ordinary HTTP use is outside that advisory's stated impact. |
| Remediation | Update to a supported build that includes the fix. |

[Requests maintainer advisory](https://github.com/psf/requests/security/advisories/GHSA-gc5v-m9x4-r6x2) · [Pinned PyPI package and version range](https://github.com/github/advisory-database/blob/834615d8da62a48b3b312c3a5e3368bb8addba5c/advisories/github-reviewed/2026/03/GHSA-gc5v-m9x4-r6x2/GHSA-gc5v-m9x4-r6x2.json#L17-L37)
