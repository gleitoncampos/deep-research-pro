# Deep Research Pro 4.0.0
A portable Markdown research skill with optional deterministic Python helpers (3.11+, stdlib). No required external provider. Install by placing the directory in a supported skills path or loading `SKILL.md` and referenced files from a trusted library. The host must actually expose search/retrieval and delegation capabilities; this package does not implement APIs or agents. Firecrawl is an optional enhancement, not a prerequisite. No auto-install or automatic paid operations.

Examples for a host with a compatible skill loader:
- `skill deep-research-pro` (standard, adaptive, auto type/runtime)
- `skill deep-research-pro deep scientific autonomous`
- `skill deep-research-pro light fact-check`
- `skill deep-research-pro standard update`
- `skill deep-research-pro + caveman`

Options are described in [SKILL.md](SKILL.md) and [config.json](config.json). Explicit `native` or `multiagent` selects the runtime; omit auto. A request requiring isolation cannot silently fall back. Reports and evidence should be saved only to authorized storage. Separate profile from type and budget. See [attribution](ATTRIBUTION.md) and [validation](docs/VALIDATION.md) for provenance and release status.

Run offline tests from the directory: `python -m unittest discover -s tests -v`. These tests check code and contracts, not factual research quality or live orchestration.

## Installation

Clone this repository into your harness’s supported skills directory, or load `SKILL.md` and its references. For compatible skills CLI installations, try `npx skills add https://github.com/gleitoncampos/deep-research-pro` after publication. CLI discovery and live multiagent execution have not been verified.

## Release status

Offline-tested candidate. Live research benchmarks and independent multiagent validation remain pending. A distribution license has not yet been selected.
