"""Summarize one case's benchmark runs per variant without hiding failures or unknown metrics."""

import argparse
from pathlib import Path
import sys

from .blinding import CASE_FIELDS
from .runner import read_json, write_json


METRICS = ("latency_seconds", "monetary_cost")
TOKEN_PROXIES = ("codex_thread_input_tokens", "codex_thread_output_tokens")


def stats(values: list) -> dict:
    measured = [value for value in values if value is not None]
    if not measured:
        return {"mean": None, "min": None, "max": None, "n_measured": 0, "n_null": len(values)}
    return {
        "mean": round(sum(measured) / len(measured), 4), "min": min(measured), "max": max(measured),
        "n_measured": len(measured), "n_null": len(values) - len(measured),
    }


def run_quality(coordinator: dict, scoring: dict) -> dict[str, float]:
    if any(coordinator[field] != scoring[field] for field in (*CASE_FIELDS, "packet_id")):
        raise ValueError("the scoring summary must come from the coordinator's grading packet")
    quality = {}
    for output in scoring["outputs"]:
        totals = [review["weighted_score"] for review in output["reviews"] if review["weighted_score"] is not None]
        if totals:
            quality[coordinator["run_ids"][output["output_id"]]] = sum(totals) / len(totals)
    return quality


def summarize(run_dir: Path, coordinator: dict, scoring: dict) -> dict:
    quality = run_quality(coordinator, scoring)
    variants: dict[str, dict] = {}
    for path in sorted(run_dir.glob("*/result.json")):
        result = read_json(path.read_bytes())
        run_id = result["run"]["run_id"]
        entry = variants.setdefault(result["run"]["variant"], {
            "runs": 0, "failed": [], "unscored": [], "scores": [],
            **{name: [] for name in (*METRICS, "codex_thread_tokens")},
        })
        entry["runs"] += 1
        for name in METRICS:
            entry[name].append(result["metrics"][name]["value"])
        tokens = [result["proxies"][name]["value"] for name in TOKEN_PROXIES]
        entry["codex_thread_tokens"].append(None if None in tokens else sum(tokens))
        if result["status"] != "completed":
            entry["failed"].append({"run_id": run_id, "reason": result["status"]})
        elif run_id in quality:
            entry["scores"].append(quality[run_id])
        else:
            entry["unscored"].append(run_id)

    summary = {}
    for variant, entry in sorted(variants.items()):
        scores = entry.pop("scores")
        summary[variant] = {
            "runs": entry.pop("runs"), "failed": entry.pop("failed"), "unscored": entry.pop("unscored"),
            "quality": {
                "mean": round(sum(scores) / len(scores), 4) if scores else None,
                "min": round(min(scores), 4) if scores else None,
                "max": round(max(scores), 4) if scores else None,
                "n": len(scores),
            },
            **{name: stats(values) for name, values in entry.items()},
        }
    return {"case": coordinator["case_id"], "variants": summary}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dir", type=Path)
    parser.add_argument("coordinator", type=Path)
    parser.add_argument("scoring", type=Path)
    args = parser.parse_args()
    try:
        coordinator, scoring = (read_json(path.read_bytes()) for path in (args.coordinator, args.scoring))
        result = summarize(args.run_dir, coordinator, scoring)
        write_json(args.run_dir / f"summary-{result['case']}.json", result)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"benchmark summary: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
