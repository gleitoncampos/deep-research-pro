# Deep Research Pro 4.0.0
A portable Markdown research skill with optional Python helpers (3.11+, standard library). It uses the host's authorized retrieval tools or supplied sources. Delegation is available when the host can launch separate agent contexts.

Use your host's skill syntax or ask in natural language. For example, “Use Deep Research Pro with the Light profile and fact-check this claim in Native mode.”

| Option | Values |
| --- | --- |
| Profile | `light` for narrow questions, `standard` (default) for broader coverage, `deep` for complex investigations |
| Research type | Automatic by default. Choose `general`, `comparative`, `scientific`, `systematic-review`, `fact-check`, `audit` or `update`. |
| Approval | `adaptive` (default), `interactive` or `autonomous`. Adaptive asks for approval for Deep or material ambiguity. |
| Runtime | Omit for automatic selection. Use `native` for sequential phases or `multiagent` for real delegation. |

## Installation

Follow the [installation guide](docs/INSTALLATION.md) for CLI installation, manual loading and restricted-network fallback. See [SKILL.md](skills/deep-research-pro/SKILL.md) and [config.json](skills/deep-research-pro/config.json) for the workflow and defaults.

Run the offline suite from the repository root with `python -m unittest discover -s tests -v`. The suite checks helpers and workflow contracts. See [contributing](CONTRIBUTING.md) for development guidance and [security](SECURITY.md) for vulnerability reporting.

## Benchmarks

Use the [benchmark runner guide](benchmarks/README.md) to plan repeatable comparisons and the [blinded scoring guide](benchmarks/corpus/README.md) to prepare cases and evaluate reports.

## Release status

Offline-tested candidate. Live research benchmarks and independent multiagent validation remain pending. Distributed under the [MIT License](LICENSE). See [attribution](ATTRIBUTION.md) and the [validation record](docs/VALIDATION.md).
