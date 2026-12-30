# Research benchmarks

The Python 3.11+ runner plans matched trials for a baseline, the original Berkopec skill, and Deep Research Pro Light, Standard and Deep. Planning uses the standard library and makes no network requests. A run requires a command you supply that adapts a specific harness to the runner's input and output.

## Plan a campaign

From the repository root:

```sh
python -m benchmarks.runner plan benchmarks/plan.example.json
```

The example is for offline verification and contains a placeholder comparator revision. For a real campaign, replace the example model, provider, harness and network policy with exact identifiers and versions or dated configuration IDs. Set the public prompt and resource budget before running. Pin the original Berkopec revision and one shared Deep Research Pro revision. The baseline uses `null` for its skill. Enter no credentials, private sources or private prompts in the manifest. The runner saves the entire plan, including the prompt and pins.

`repeats` sets the number of trials per variant. A supplied `seed` shuffles each repeat and gives all five variants within that repeat the same seed. The plan records the actual execution order. Omit the seed for canonical order and null per-run seeds. Use the same seed with the same Python version to reproduce the shuffled plan. The adapter should pass seeds to the harness when supported and record any limitation in the accompanying campaign record.

## Ablation campaigns

An ablation manifest compares the Standard profile with copies of Deep Research Pro that each lack one component. Set `variants` to a pinned `standard` only and add an `ablations` object:

```json
"ablations": {
  "coverage-audit": {
    "source": "https://github.com/gleitoncampos/deep-research-pro",
    "revision": "<full commit of the ablation branch>",
    "removes": ["skills/deep-research-pro/references/coverage-audit.md"]
  }
}
```

Valid components are `adversarial-search`, `hypothesis-design`, `source-provenance`, `independent-writer`, `coverage-audit`, `semantic-validation` and `model-routing`. Each ablation uses the standard variant's source, a full commit with the component removed that differs from the standard and every other ablation commit, and a nonempty `removes` list of the unique repository-relative paths that commit deletes or edits. Revisions after [#48](https://github.com/gleitoncampos/deep-research-pro/issues/48) keep the skill under `skills/deep-research-pro/`; older manifests list paths from the repository root. The plan runs `standard` and `ablate-<component>` in each repeat. The plan entry carries only the source and revision; `removes` stays in the manifest as the record to check with `git diff --name-only`. The Codex CLI adapter runs every ablation with the Standard profile.

## Run a campaign

Provide a trusted adapter executable for an approved campaign. The command after `--` runs once per trial with one plan object on stdin. Use absolute paths for adapter scripts and inputs since each run starts in a fresh temporary working directory under the output directory. The runner invokes the command without a shell and inherits the caller's environment.

For a transport smoke test, use a new output directory outside the repository. This adapter emits an empty telemetry object and performs zero research:

```sh
python -m benchmarks.runner run benchmarks/plan.example.json /tmp/drp-benchmark-smoke -- \
  python -c 'import json, sys; json.load(sys.stdin); print("{}")'
```

For a real study, the adapter must verify the pins, launch a fresh session, apply the assigned variant, and wait for its processes before returning. Configure the harness to isolate user steering and unrelated skills where supported. Keep the baseline free of research skill instructions. A fresh working directory alone cannot isolate user configuration, inherited credentials or skills discovered in parent directories. Use an output directory outside skill roots and record the isolation settings and limitations. The campaign also needs a verified provider, authorized resource budget and frozen evaluation packet. Follow the [corpus and blinded scoring guide](corpus/README.md) to prepare that packet.

The runner enforces the per-run wall-clock timeout. Place harness children in the adapter's process group on POSIX so the runner can stop the group when the adapter finishes or times out. On other platforms the runner can stop the adapter process; the adapter is responsible for its children. The harness adapter must enforce any tool-call, agent and token limits it receives and report violations where it can measure them.

The output directory must be new. It will contain `plan.json` and one public `result.json` per run. The command continues the matrix after a trial fails and returns a nonzero exit code if any trial failed, timed out or produced invalid telemetry. Adapter stdout must contain one JSON object of at most 256 KiB. That limit applies when reading a completed adapter's output. Stdout and stderr logs are excluded from result files.

## Result format

A completed result records the planned metadata, status, adapter exit code and measured latency in seconds. It accepts the following sanitized telemetry:

| Field | Contents |
| --- | --- |
| `metrics` | `quality_score`, `input_tokens`, `output_tokens`, `total_tokens`, `monetary_cost`, `tool_calls`, `real_subagents`, `budget_violations` |
| `proxies` | `unique_consulted_sources`, `unique_cited_sources`, `independent_cited_source_groups`, `excerpt_checks`, `http_transactions`, `curl_operations`, `capability_probes`, `dispatches`, `ledger_incidents` |
| `actual_runtime` | `native`, `multiagent` or null |
| `activation_path` | `installed`, `manual`, `pinned_source`, `none` or null |
| `artifacts` | Allowlisted summaries of capability probes, research state, ledger, evidence and adherence. See the [synthetic regression fixture](fixtures/synthetic-pilot-artifacts.json) for the input structure. Only derived metrics and proxies appear in results. |

Supply a measured count as `{"value": 0}` when the observed count is zero. For missing telemetry, omit the field or use an explicit null and reason such as `{"value": null, "reason": "host_unavailable"}`. Give estimates `"status": "estimated"`. Cost requires a currency such as USD. Quality uses a 0–100 score and requires `basis` to distinguish blinded, unblinded and self-assessment scores. HTTP, source and dispatch counts describe different operations and cannot estimate host tokens or monetary cost.

The included fixture is synthetic and is used only to exercise schema behavior. It contains no output from a paid or live benchmark.

## Import an existing Codex CLI capture

Convert a local `codex exec --json` capture from a single fresh, completed turn. The importer targets the [Codex CLI 0.172.0-alpha.2 event format](https://github.com/openai/codex/blob/3abf31016e5dce07567454292571151829135df0/codex-rs/exec/src/exec_events.rs). This command reads a file and makes no model calls:

```sh
python -m benchmarks.codex_events /path/to/private-capture.jsonl > codex-telemetry.json
```

Review the output before sharing it. Use the exported object as input to the runner's telemetry schema for that real run. Keep the raw capture out of benchmark results and version control. The importer discards prompt and report text, commands, tool data, and thread and worker identifiers.

The output uses the `codex_thread_*` proxies for this event stream's reported input/output tokens, distinct command/MCP/collaboration/search items, spawn attempts and workers confirmed by completed spawn items. Repeated lifecycle events for one item count once. The counters cover the observed thread and may miss child work or tool activity the CLI does not emit. Campaign-wide usage, cost, runtime and activation remain unavailable from this importer. Paired zero token totals can be the CLI's default for missing telemetry and are exported as unknown. Failed, truncated and multi-turn captures are rejected.

## Codex CLI adapter for closed-input cases

Use this adapter on a dedicated POSIX host with Codex CLI `0.178.0` and a preconfigured OpenAI account. Set the campaign manifest's `harness` to `codex-cli 0.178.0`, `provider` to `openai`, `network_policy` to `closed-input`, and `model` to the authorized model ID. The adapter accepts the runner's wall-clock timeout budget. A Codex CLI turn cannot enforce a hard tool-call, agent or token ceiling through this adapter. Set any required provider spending limits outside the runner before executing approved trials. A plan seed reproducibly orders the trials and is unavailable as a Codex CLI model seed here.

Prepare a vetted directory containing only the participant's public Markdown, text, CSV or JSON files. Keep the answer key and unrelated personal or project material off the execution host or otherwise inaccessible to it. The host must allow the required provider connection and deny unrelated outbound services. A local process cannot verify these host conditions from the manifest. The adapter starts a new ephemeral turn in a fresh working directory and uses a read-only sandbox. It requests disabled web search, ambient skill discovery, apps, plugins, hooks and delegation. Verify the host's managed settings and available tools before counting a run as a controlled trial.

Codex CLI loads global `AGENTS.md` instructions from `CODEX_HOME` even with `--ignore-user-config`. Point `CODEX_HOME` at a dedicated directory that holds only the benchmark account's login, or move those files aside for the duration of the campaign. The adapter refuses to start when that directory contains `AGENTS.md` or `AGENTS.override.md`.

Have trusted local Git checkouts available for the original Berkopec skill and Deep Research Pro. Use their canonical HTTPS GitHub URLs in the skill pins and the local checkouts' `origin` remotes. The adapter exports the requested commits locally and copies only the participant inputs and relevant skill files for the run. Baseline receives no research skill files. The other variants receive manual-loading instructions; the three Deep Research Pro variants explicitly request Native mode. Activation and runtime telemetry remain unknown unless verified alongside the trial. Keep the report directory private and separate from the participant inputs.

From the adapter checkout, run this check with a single planned run JSON object on stdin. The check validates the installed version and prepares the inputs without sending a prompt to a model:

```sh
python -m benchmarks.codex_adapter --check \
  --inputs /absolute/path/to/participant-files --reports /absolute/path/to/private-reports \
  --drp-repo /absolute/path/to/deep-research-pro --berkopec-repo /absolute/path/to/agent-stuff \
  < /absolute/path/to/one-planned-run.json
```

For an approved execution, make the same command available to the runner without `--check`. The runner starts adapter commands in a temporary working directory, so this example changes the wrapper's directory to make the Python module importable. The Codex child still runs from its own fresh working directory:

```sh
python -m benchmarks.runner run /absolute/path/to/manifest.json /absolute/path/to/new-results -- \
  sh -c 'cd "$1" || exit; shift; exec python -m benchmarks.codex_adapter "$@"' sh \
  /absolute/path/to/deep-research-pro \
  --inputs /absolute/path/to/participant-files --reports /absolute/path/to/private-reports \
  --drp-repo /absolute/path/to/deep-research-pro --berkopec-repo /absolute/path/to/agent-stuff
```

Completed raw reports are stored privately under their run IDs for manual review and later blinding. The adapter deletes its temporary working files and exports only the scoped Codex event counters. Review reports for participant-data leakage and configuration clues before preparing a grader packet. The adapter has offline transport tests. Real campaign isolation and observed execution remain part of trial validation.
