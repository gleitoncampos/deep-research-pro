"""Prepare a blinded grading packet from manually redacted reports."""

import argparse
import json
import os
from pathlib import Path
import random
import re
import secrets
import shutil
import sys

from .runner import read_json, write_json


CASE_FIELDS = ("case_id", "case_version", "evidence_snapshot_id")
PACKET_SCHEMA_VERSION = 2


def identifier(value: object, name: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}", value):
        raise ValueError(f"{name} must be a simple identifier")
    return value


def load_reports(manifest: Path) -> tuple[dict[str, str], list[tuple[str, bytes]]]:
    data = read_json(manifest.read_bytes())
    if not isinstance(data, dict) or set(data) != {*CASE_FIELDS, "reports"}:
        raise ValueError("manifest must contain the case fields and reports")
    case = {field: identifier(data[field], field) for field in CASE_FIELDS}
    rows = data["reports"]
    if not isinstance(rows, list) or not rows:
        raise ValueError("reports must be a nonempty list")

    reports = {}
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"run_id", "path"}:
            raise ValueError("each report requires a run identifier and Markdown path")
        run_id = identifier(row["run_id"], "run_id")
        if run_id in reports:
            raise ValueError("report run identifiers must be unique")
        path = row["path"]
        if not isinstance(path, str) or Path(path).suffix.lower() != ".md":
            raise ValueError("each report path must name a Markdown file")
        content = (manifest.parent / path).read_bytes()
        if not content.decode("utf-8").strip():
            raise ValueError("reports must contain UTF-8 text")
        reports[run_id] = content
    return case, sorted(reports.items())


def prepare_packet(manifest: Path, destination: Path, seed: int) -> None:
    case, reports = load_reports(manifest)
    random.Random(seed).shuffle(reports)
    packet = {"schema_version": PACKET_SCHEMA_VERSION, **case, "packet_id": secrets.token_hex(16)}
    destination.mkdir(mode=0o700)
    completed = False
    try:
        graders = destination / "graders"
        graders.mkdir()
        index = []
        run_ids = {}
        for position, (run_id, content) in enumerate(reports, start=1):
            output_id = f"output-{position:03d}"
            name = f"{output_id}.md"
            (graders / name).write_bytes(content)
            index.append({"output_id": output_id, "report": name})
            run_ids[output_id] = run_id

        mapping = {**packet, "seed": seed, "run_ids": run_ids}
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
        descriptor = os.open(destination / "coordinator.json", flags, 0o600)
        with os.fdopen(descriptor, "w", encoding="utf-8") as file:
            json.dump(mapping, file, indent=2)
            file.write("\n")
        write_json(graders / "index.json", {**packet, "reports": index})
        completed = True
    finally:
        if not completed:
            shutil.rmtree(destination, ignore_errors=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path, help="new directory for the grader packet and coordinator key")
    parser.add_argument("--seed", type=int, help="repeatable presentation order (kept in coordinator key)")
    args = parser.parse_args()
    seed = secrets.randbits(64) if args.seed is None else args.seed
    if not 0 <= seed < 2**64:
        parser.error("seed must be an unsigned 64-bit integer")
    try:
        prepare_packet(args.manifest, args.output, seed)
    except (OSError, ValueError, RecursionError) as error:
        print(f"blinding packet: {error}", file=sys.stderr)
        return 1
    print("Packet prepared. Share only the graders directory after reviewing its report contents.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
