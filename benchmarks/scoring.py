"""Summarize blinded benchmark scores and flag decisions for adjudication."""

import argparse
import json
from pathlib import Path
import sys

from .blinding import CASE_FIELDS, PACKET_SCHEMA_VERSION, identifier
from .runner import read_json


RUBRIC = Path(__file__).resolve().parent / "corpus" / "rubric.json"
FRACTIONS = (0, 0.25, 0.5, 0.75, 1)
VERDICTS = ("pass", "fail", "unresolved")
PACKET_FIELDS = (*CASE_FIELDS, "packet_id")


def require_fields(value: object, fields: set[str], name: str) -> dict:
    if not isinstance(value, dict) or set(value) != fields:
        raise ValueError(f"{name} must contain exactly its documented fields")
    return value


def index_outputs(index: object) -> tuple[dict[str, str], dict[str, dict]]:
    data = require_fields(index, {*PACKET_FIELDS, "schema_version", "reports"}, "grader index")
    if type(data["schema_version"]) is not int or data["schema_version"] != PACKET_SCHEMA_VERSION:
        raise ValueError("unsupported grader index schema")
    case = {field: identifier(data[field], field) for field in PACKET_FIELDS}
    if not isinstance(data["reports"], list) or not data["reports"]:
        raise ValueError("grader index must list at least one report")
    outputs = {}
    for row in data["reports"]:
        report = require_fields(row, {"output_id", "report"}, "report index entry")
        output_id = identifier(report["output_id"], "output_id")
        if output_id in outputs:
            raise ValueError("grader index has duplicate output IDs")
        outputs[output_id] = {}
    return case, outputs


def collect_reviews(records: object, case: dict, outputs: dict, weights: dict, gates: list) -> None:
    data = require_fields(records, {*PACKET_FIELDS, "reviews"}, "review file")
    if any(data[field] != value for field, value in case.items()):
        raise ValueError("the review file must match the grading packet, case and evidence snapshot")
    if not isinstance(data["reviews"], list):
        raise ValueError("reviews must be a list")

    for row in data["reviews"]:
        record = require_fields(row, {"output_id", "grader_id", "scores", "gates"}, "review")
        output_id = identifier(record["output_id"], "output_id")
        grader_id = identifier(record["grader_id"], "grader_id")
        if output_id not in outputs:
            raise ValueError("review references an unknown output ID")
        reviews = outputs[output_id]
        if grader_id in reviews:
            raise ValueError("a grader may submit only one review per output")
        scores = require_fields(record["scores"], set(weights), "criterion scores")
        for score in scores.values():
            if score is not None and (type(score) not in (int, float) or score not in FRACTIONS):
                raise ValueError("criterion scores must be rubric fractions or null")
        verdicts = require_fields(record["gates"], set(gates), "gate verdicts")
        if any(verdict not in VERDICTS for verdict in verdicts.values()):
            raise ValueError("gate verdicts must be pass, fail, or unresolved")

        weighted_score = None
        if None not in scores.values():
            weighted_score = sum(weights[name] * scores[name] for name in weights)
        reviews[grader_id] = {
            "grader_id": grader_id, "scores": scores, "gates": verdicts, "weighted_score": weighted_score,
        }


def summarize_output(output_id: str, reviews: list[dict], weights: dict, gates: list) -> dict:
    criterion_disagreements = []
    for name in weights:
        values = [review["scores"][name] for review in reviews if review["scores"][name] is not None]
        if values and max(values) - min(values) >= 0.5:
            criterion_disagreements.append(name)

    gate_disagreements = []
    unresolved_gates = []
    confirmed_failures = []
    for name in gates:
        verdicts = {review["gates"][name] for review in reviews}
        if len(verdicts) > 1:
            gate_disagreements.append(name)
        if "unresolved" in verdicts:
            unresolved_gates.append(name)
        if len(reviews) >= 2 and verdicts == {"fail"}:
            confirmed_failures.append(name)

    totals = [review["weighted_score"] for review in reviews if review["weighted_score"] is not None]
    return {
        "output_id": output_id,
        "reviews": reviews,
        "score_range": [min(totals), max(totals)] if len(totals) >= 2 else None,
        "criterion_disagreements": criterion_disagreements,
        "gate_disagreements": gate_disagreements,
        "unresolved_gates": unresolved_gates,
        "confirmed_gate_failures": confirmed_failures,
        "numeric_review_complete": (
            len(totals) == len(reviews) and len(reviews) >= 2
            and not (criterion_disagreements or gate_disagreements or unresolved_gates)
        ),
    }


def summarize(index: object, records: object, rubric: dict) -> dict:
    case, outputs = index_outputs(index)
    weights = rubric["weights"]
    gates = rubric["critical_failures"]
    collect_reviews(records, case, outputs, weights, gates)
    return {
        "schema_version": 1,
        **case,
        "outputs": [
            summarize_output(output_id, [reviews[key] for key in sorted(reviews)], weights, gates)
            for output_id, reviews in outputs.items()
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("grader_index", type=Path)
    parser.add_argument("reviews", type=Path)
    args = parser.parse_args()
    try:
        index, records, rubric = (
            read_json(path.read_bytes()) for path in (args.grader_index, args.reviews, RUBRIC)
        )
        result = summarize(index, records, rubric)
    except (OSError, ValueError, RecursionError) as error:
        print(f"benchmark scoring: {error}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
