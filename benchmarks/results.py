"""Validate sanitized benchmark telemetry and build versioned result records."""

from math import isfinite
import re
from typing import Any


RESULT_SCHEMA_VERSION = 1
METRICS = (
    "quality_score",
    "input_tokens",
    "output_tokens",
    "total_tokens",
    "monetary_cost",
    "tool_calls",
    "real_subagents",
    "budget_violations",
)
PROXIES = (
    "unique_consulted_sources",
    "unique_cited_sources",
    "independent_cited_source_groups",
    "excerpt_checks",
    "http_transactions",
    "curl_operations",
    "capability_probes",
    "dispatches",
    "ledger_incidents",
    "codex_thread_input_tokens",
    "codex_thread_output_tokens",
    "codex_thread_tool_items",
    "codex_thread_spawn_attempts",
    "codex_thread_confirmed_workers",
)
UNKNOWN_REASONS = (
    "not_reported", "host_unavailable", "not_collected", "not_applicable",
    "incomplete", "withheld",
)
ACTIVATION_PATHS = ("installed", "manual", "pinned_source", "none")
RUNTIMES = ("native", "multiagent")
STATUSES = ("completed", "failed", "timed_out", "adapter_error")
QUALITY_BASES = ("blinded", "unblinded", "self_assessment")
LEDGER_STATUSES = (
    "reserved", "settled", "unknown", "incident", "measured", "estimated",
)


def _object(value: Any, path: str, fields: tuple[str, ...]) -> dict[str, Any]:
    if not isinstance(value, dict) or value.keys() - set(fields):
        raise ValueError(f"{path} must be an object with only documented fields")
    return value


def _nonnegative_number(value: Any, path: str) -> int | float:
    if type(value) is int and value >= 0:
        return value
    if type(value) is float and value >= 0 and isfinite(value):
        return value
    raise ValueError(f"{path} must be a finite nonnegative number")


def _count(value: Any, path: str) -> int:
    if type(value) is not int or value < 0:
        raise ValueError(f"{path} must be a nonnegative integer")
    return value


def _choice(value: Any, path: str, choices: tuple[str, ...]) -> str:
    if not isinstance(value, str) or value not in choices:
        raise ValueError(f"{path} must be one of {', '.join(choices)}")
    return value


def _list(value: Any, path: str) -> list[Any]:
    if not isinstance(value, list):
        raise ValueError(f"{path} must be a list")
    return value


def _identifier(value: Any, path: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{path} requires a nonempty identifier")
    return value


def _measure(entry: Any, name: str) -> dict[str, Any]:
    fields = ("value", "reason", "status")
    qualifier = {"monetary_cost": "currency", "quality_score": "basis"}.get(name)
    if qualifier:
        fields += (qualifier,)
    record = _object(entry, name, fields)
    if "value" not in record:
        raise ValueError(f"{name} requires a value or explicit null")
    value = record["value"]
    if value is None:
        if record.keys() != {"value", "reason"}:
            raise ValueError(f"{name} requires a reason and no qualifiers for null")
        return {"value": None, "reason": _choice(record["reason"], name, UNKNOWN_REASONS)}
    if "reason" in record:
        raise ValueError(f"{name} cannot have both a value and a missing reason")
    value = _nonnegative_number(value, name) if qualifier else _count(value, name)
    status = _choice(record.get("status", "measured"), name, ("measured", "estimated"))
    result: dict[str, Any] = {"value": value, "status": status}
    if name == "quality_score":
        if value > 100:
            raise ValueError("quality_score must be between 0 and 100")
        result["basis"] = _choice(record.get("basis"), "quality_score basis", QUALITY_BASES)
    if name == "monetary_cost":
        currency = record.get("currency")
        if not isinstance(currency, str) or not re.fullmatch("[A-Z]{3}", currency):
            raise ValueError("monetary_cost requires a three-letter currency code")
        result["currency"] = currency
    return result


def _merge_measured(target: dict[str, Any], name: str, value: int) -> None:
    record = {"value": value, "status": "measured"}
    if name in target and target[name] != record:
        raise ValueError(f"{name} differs from its artifact summary")
    target[name] = record


def _dispatch_counts(value: Any) -> tuple[int, int | None]:
    records = _list(value, "dispatch_records")
    dispatch_ids = set()
    worker_ids = set()
    complete = True
    for entry in records:
        row = _object(entry, "dispatch record", ("id", "worker_id"))
        dispatch_id = _identifier(row.get("id"), "dispatch record")
        if dispatch_id in dispatch_ids:
            raise ValueError("dispatch records have duplicate IDs")
        dispatch_ids.add(dispatch_id)
        if "worker_id" not in row:
            complete = False
        elif row["worker_id"] is not None:
            worker_ids.add(_identifier(row["worker_id"], "dispatch worker"))
    return len(records), len(worker_ids) if complete else None


def _evidence_counts(value: Any) -> dict[str, int | None]:
    records = _list(value, "evidence")
    groups: dict[str, str] = {}
    consulted = set()
    cited = set()
    checks = 0
    complete_checks = True
    for entry in records:
        row = _object(
            entry, "evidence record",
            ("source_id", "source_group", "consulted", "cited", "excerpt_checked"),
        )
        source = _identifier(row.get("source_id"), "evidence source")
        group = row.get("source_group")
        if group is not None:
            group = _identifier(group, "evidence source group")
            if source in groups and groups[source] != group:
                raise ValueError("evidence source has conflicting independence groups")
            groups[source] = group
        for key, seen in (("consulted", consulted), ("cited", cited)):
            if type(row.get(key)) is not bool:
                raise ValueError(f"evidence record requires a boolean {key} flag")
            if row[key]:
                seen.add(source)
        if "excerpt_checked" not in row:
            complete_checks = False
        elif type(row["excerpt_checked"]) is not bool:
            raise ValueError("excerpt_checked must be a boolean")
        elif row["excerpt_checked"]:
            checks += 1
    return {
        "unique_consulted_sources": len(consulted),
        "unique_cited_sources": len(cited),
        "independent_cited_source_groups": (
            len({groups[source] for source in cited}) if cited.issubset(groups) else None
        ),
        "excerpt_checks": checks if complete_checks else None,
    }


def _import_artifacts(
    data: Any, metrics: dict[str, Any], proxies: dict[str, Any],
) -> str | None:
    artifacts = _object(
        data, "artifacts", ("capability_snapshot", "research_state", "cost_ledger",
                            "evidence", "adherence"),
    )
    runtime = None
    if "capability_snapshot" in artifacts:
        snapshot = _object(artifacts["capability_snapshot"], "capability_snapshot",
                           ("capability_probes",))
        if "capability_probes" in snapshot:
            count = _count(snapshot["capability_probes"], "capability_probes")
            _merge_measured(proxies, "capability_probes", count)
    if "research_state" in artifacts:
        state = _object(artifacts["research_state"], "research_state",
                        ("actual_runtime", "dispatch_records"))
        if state.get("actual_runtime") is not None:
            runtime = _choice(state["actual_runtime"], "actual_runtime", RUNTIMES)
        if "dispatch_records" in state:
            dispatches, workers = _dispatch_counts(state["dispatch_records"])
            _merge_measured(proxies, "dispatches", dispatches)
            if workers is None:
                metrics.setdefault("real_subagents", {"value": None, "reason": "incomplete"})
            else:
                _merge_measured(metrics, "real_subagents", workers)
    if "cost_ledger" in artifacts:
        ledger = _object(artifacts["cost_ledger"], "cost_ledger", ("entries",))
        if "entries" in ledger:
            incidents = 0
            for value in _list(ledger["entries"], "cost_ledger entries"):
                entry = _object(value, "ledger entry", ("status",))
                status = _choice(entry.get("status"), "ledger status", LEDGER_STATUSES)
                incidents += status == "incident"
            _merge_measured(proxies, "ledger_incidents", incidents)
    if "evidence" in artifacts:
        for key, count in _evidence_counts(artifacts["evidence"]).items():
            if count is None:
                proxies.setdefault(key, {"value": None, "reason": "incomplete"})
            else:
                _merge_measured(proxies, key, count)
    if "adherence" in artifacts:
        adherence = _object(artifacts["adherence"], "adherence", ("budget_violations",))
        if "budget_violations" in adherence:
            count = _count(adherence["budget_violations"], "budget_violations")
            _merge_measured(metrics, "budget_violations", count)
    return runtime


def _with_unknown(entries: dict[str, Any], fields: tuple[str, ...]) -> dict[str, Any]:
    return {key: entries.get(key, {"value": None, "reason": "not_reported"}) for key in fields}


def build_result(
    run: dict[str, Any],
    telemetry: dict[str, Any] | None,
    *,
    latency_seconds: float,
    status: str,
    exit_code: int | None,
) -> dict[str, Any]:
    """Combine runner metadata with allowlisted adapter measurements and summaries.

    Adapter telemetry is optional. Output preserves reported units and distinguishes
    measured values, estimates, and unknowns. Artifact summaries contribute counts.
    """
    data = _object(
        {} if telemetry is None else telemetry, "telemetry",
        ("metrics", "proxies", "actual_runtime", "activation_path", "artifacts"),
    )
    metrics = {key: _measure(value, key) for key, value in
               _object(data.get("metrics", {}), "metrics", METRICS).items()}
    proxies = {key: _measure(value, key) for key, value in
               _object(data.get("proxies", {}), "proxies", PROXIES).items()}
    runtime = _import_artifacts(data.get("artifacts", {}), metrics, proxies)
    if data.get("actual_runtime") is not None:
        requested = _choice(data["actual_runtime"], "actual_runtime", RUNTIMES)
        if runtime is not None and requested != runtime:
            raise ValueError("actual_runtime differs from research_state")
        runtime = requested
    activation = data.get("activation_path")
    if activation is not None:
        activation = _choice(activation, "activation_path", ACTIVATION_PATHS)
    if exit_code is not None and type(exit_code) is not int:
        raise ValueError("exit_code must be an integer or null")
    measures = _with_unknown(metrics, METRICS)
    measures["latency_seconds"] = {
        "value": _nonnegative_number(latency_seconds, "latency_seconds"), "status": "measured",
    }
    return {
        "schema_version": RESULT_SCHEMA_VERSION,
        "run": run,
        "status": _choice(status, "status", STATUSES),
        "exit_code": exit_code,
        "actual_runtime": runtime,
        "activation_path": activation,
        "metrics": measures,
        "proxies": _with_unknown(proxies, PROXIES),
    }
