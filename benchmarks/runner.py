"""Plan and run a matched benchmark matrix through an explicit adapter."""

import argparse
import json
import os
from pathlib import Path
import random
import re
import shutil
import signal
import subprocess
import sys
import tempfile
from time import monotonic
from typing import BinaryIO

VARIANTS = ("baseline", "berkopec", "light", "standard", "deep")
ABLATION_COMPONENTS = (
    "adversarial-search", "hypothesis-design", "source-provenance", "independent-writer",
    "coverage-audit", "semantic-validation", "model-routing",
)
PIN_FIELDS = ("model", "provider", "harness", "network_policy", "prompt")
BUDGET_COUNTS = ("max_tool_calls", "max_real_subagents", "max_total_tokens")
MAX_TELEMETRY_BYTES = 256 * 1024


def reject_duplicate_keys(pairs: list[tuple[str, object]]) -> dict:
    result = {}
    for name, value in pairs:
        if name in result:
            raise ValueError("duplicate JSON key")
        result[name] = value
    return result


def reject_nonfinite(_value: str) -> None:
    raise ValueError("non-finite JSON number")


def read_json(text: str | bytes) -> object:
    return json.loads(text, object_pairs_hook=reject_duplicate_keys, parse_constant=reject_nonfinite)


def validate_budget(budget: object) -> None:
    fields = {"timeout_seconds", *BUDGET_COUNTS}
    if not isinstance(budget, dict) or budget.keys() - fields:
        raise ValueError("budget must specify timeout_seconds and may cap calls, agents and tokens")
    timeout = budget.get("timeout_seconds")
    if type(timeout) not in (int, float) or not (0 < timeout <= 86_400):
        raise ValueError("timeout_seconds must be positive and at most 86400")
    for name in BUDGET_COUNTS:
        if name in budget and (type(budget[name]) is not int or budget[name] < 0):
            raise ValueError(f"{name} must be a nonnegative integer")


def is_pin(pin: object) -> bool:
    return (
        isinstance(pin, dict)
        and set(pin) == {"source", "revision"}
        and isinstance(pin["source"], str)
        and bool(pin["source"].strip())
        and isinstance(pin["revision"], str)
        and re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", pin["revision"]) is not None
    )


def validate_variants(variants: object) -> None:
    if not isinstance(variants, dict) or set(variants) != set(VARIANTS):
        raise ValueError("variants must include baseline, berkopec, light, standard and deep")
    if variants["baseline"] is not None:
        raise ValueError("baseline must have a null skill pin")
    for name in VARIANTS[1:]:
        if not is_pin(variants[name]):
            raise ValueError(f"{name} needs a source and a full commit revision")
    if variants["standard"] != variants["light"] or variants["deep"] != variants["light"]:
        raise ValueError("light, standard and deep must use the same skill pin")


def validate_ablations(ablations: object, variants: object) -> dict[str, dict]:
    """Return the skill pin for standard and each ablate-<component> variant."""
    if not isinstance(variants, dict) or set(variants) != {"standard"} or not is_pin(variants["standard"]):
        raise ValueError("an ablation manifest needs only a pinned standard variant")
    if not isinstance(ablations, dict) or not ablations:
        raise ValueError("ablations must name at least one component")
    pins = {"standard": variants["standard"]}
    for component, entry in sorted(ablations.items()):
        if component not in ABLATION_COMPONENTS:
            raise ValueError(f"unknown ablation component: {component}")
        removes = entry.get("removes") if isinstance(entry, dict) else None
        if (
            not isinstance(removes, list) or not removes
            or not all(isinstance(path, str) and path.strip() for path in removes)
            or len(set(removes)) != len(removes)
            or any(path.startswith("/") or ".." in path.split("/") for path in removes)
        ):
            raise ValueError(f"{component} needs a nonempty removes list of unique repository paths")
        pin = {name: entry[name] for name in ("source", "revision") if name in entry}
        if set(entry) != {"source", "revision", "removes"} or not is_pin(pin):
            raise ValueError(f"{component} needs a source, a full commit revision and removes")
        if pin["source"] != variants["standard"]["source"]:
            raise ValueError(f"{component} must use the standard variant's source")
        if pin["revision"] in {seen["revision"] for seen in pins.values()}:
            raise ValueError(f"{component} needs a distinct commit from standard and other ablations")
        pins[f"ablate-{component}"] = pin
    return pins


def build_plan(manifest: object) -> list[dict]:
    fields = {*PIN_FIELDS, "budget", "repeats", "seed", "variants", "ablations"}
    if not isinstance(manifest, dict) or manifest.keys() - fields:
        raise ValueError("manifest must be an object containing only documented fields")
    for name in PIN_FIELDS:
        if not isinstance(manifest.get(name), str) or not manifest[name].strip():
            raise ValueError(f"{name} must be a nonempty string")
    validate_budget(manifest.get("budget"))
    if "ablations" in manifest:
        pins = validate_ablations(manifest["ablations"], manifest.get("variants"))
    else:
        validate_variants(manifest.get("variants"))
        pins = {name: manifest["variants"][name] for name in VARIANTS}
    repeats = manifest.get("repeats")
    if type(repeats) is not int or not 1 <= repeats <= 100:
        raise ValueError("repeats must be an integer from 1 to 100")
    seed = manifest.get("seed")
    if seed is not None and (type(seed) is not int or not 0 <= seed <= 2**32 - repeats):
        raise ValueError("seed and derived repeat seeds must fit in an unsigned 32-bit integer")

    runs = []
    for repeat in range(1, repeats + 1):
        order = list(pins)
        repeat_seed = None if seed is None else seed + repeat - 1
        if repeat_seed is not None:
            random.Random(repeat_seed).shuffle(order)
        for variant in order:
            runs.append({
                **{name: manifest[name] for name in PIN_FIELDS},
                "budget": manifest["budget"],
                "run_id": f"r{repeat:03d}-{variant}",
                "variant": variant,
                "skill": pins[variant],
                "repeat": repeat,
                "seed": repeat_seed,
                "order": len(runs) + 1,
            })
    return runs


def write_json(path: Path, value: object) -> None:
    with path.open("x", encoding="utf-8") as file:
        file.write(json.dumps(value, indent=2, allow_nan=False) + "\n")


def invoke_adapter(run: dict, command: list[str], work: str, output: BinaryIO) -> int:
    """Wait for the adapter and clean up its process group on POSIX."""
    grouped = os.name == "posix"
    payload = json.dumps(run, allow_nan=False).encode()
    timeout = run["budget"]["timeout_seconds"]
    with subprocess.Popen(
        command,
        cwd=work,
        stdin=subprocess.PIPE,
        stdout=output,
        stderr=subprocess.DEVNULL,
        start_new_session=grouped,
    ) as process:
        try:
            process.communicate(payload, timeout=timeout)
            return process.returncode
        finally:
            if grouped:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            elif process.poll() is None:
                process.kill()


def execute_adapter(run: dict, command: list[str], scratch: Path) -> dict:
    from .results import build_result

    start = monotonic()
    exit_code = None
    try:
        with tempfile.TemporaryDirectory(prefix="adapter-", dir=scratch) as work:
            with tempfile.TemporaryFile(dir=work) as output:
                exit_code = invoke_adapter(run, command, work, output)
                latency = monotonic() - start
                if exit_code != 0:
                    return build_result(run, None, latency_seconds=latency, status="failed", exit_code=exit_code)
                output.seek(0)
                payload = output.read(MAX_TELEMETRY_BYTES + 1)
                if len(payload) > MAX_TELEMETRY_BYTES:
                    raise ValueError("adapter output exceeded the telemetry limit")
                telemetry = read_json(payload)
                if not isinstance(telemetry, dict):
                    raise ValueError("adapter must return one telemetry object")
                return build_result(
                    run, telemetry, latency_seconds=latency, status="completed", exit_code=exit_code,
                )
    except subprocess.TimeoutExpired:
        status = "timed_out"
    except (OSError, ValueError, RecursionError):
        status = "adapter_error"
    return build_result(run, None, latency_seconds=monotonic() - start, status=status, exit_code=exit_code)


def run_plan(runs: list[dict], output: Path, command: list[str]) -> int:
    executable = shutil.which(command[0])
    if executable is None:
        raise ValueError("adapter executable was not found")
    command = [str(Path(executable).absolute()), *command[1:]]
    output.mkdir()
    write_json(output / "plan.json", runs)
    failed = False
    for run in runs:
        folder = output / run["run_id"]
        folder.mkdir()
        result = execute_adapter(run, command, folder)
        write_json(folder / "result.json", result)
        status = result["status"]
        print(f"{run['run_id']}: {status}")
        failed |= status != "completed"
    return int(failed)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("plan").add_argument("manifest", type=Path)
    run = commands.add_parser("run")
    run.add_argument("manifest", type=Path)
    run.add_argument("output", type=Path)
    argv = sys.argv[1:] if argv is None else argv
    adapter = []
    if argv[:1] == ["run"] and "--" in argv:
        separator = argv.index("--")
        argv, adapter = argv[:separator], argv[separator + 1:]
    args = parser.parse_args(argv)

    try:
        runs = build_plan(read_json(args.manifest.read_bytes()))
        if args.action == "plan":
            print(json.dumps(runs, indent=2, allow_nan=False))
            return 0
        if not adapter:
            parser.error("run requires an adapter command after the output directory")
        return run_plan(runs, args.output.absolute(), adapter)
    except (ValueError, OSError, RecursionError) as error:
        print(f"benchmark: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
