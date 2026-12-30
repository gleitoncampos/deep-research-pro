"""Run one closed-input benchmark entry through a pinned Codex CLI."""

import argparse
from contextlib import contextmanager
import fcntl
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess
import sys
import tempfile

from .codex_events import import_events
from .runner import ABLATION_COMPONENTS, VARIANTS, read_json, validate_budget


CODEX_VERSION = "codex-cli 0.178.0"
DRP_SOURCE = "https://github.com/gleitoncampos/deep-research-pro"
BERKOPEC_SOURCE = "https://github.com/nateberkopec/agent-stuff"
DRP_PATHS = ("SKILL.md", "config.json", "profiles", "references", "providers", "templates", "scripts")
DRP_PACKAGE = "skills/deep-research-pro"
BERKOPEC_PATH = "skills/deep-research"
INPUT_SUFFIXES = {".md", ".txt", ".csv", ".json"}
EXEC_FLAGS = (
    "--no-daemon", "exec",
    "--ignore-user-config", "--ephemeral", "--skip-git-repo-check",
    "-c", 'approval_policy="never"', "-c", "suppress_unstable_features_warning=true",
    "--sandbox", "read-only", "--enable", "skip_host_skill_discovery",
    "--disable", "apps", "--disable", "plugins", "--disable", "hooks",
    "--disable", "skill_search", "--disable", "multi_agent",
    "--disable", "multi_agent_v2", "--disable", "browser_use",
    "--disable", "browser_use_external", "--disable", "in_app_browser",
    "--disable", "computer_use", "-c", 'web_search="disabled"',
    "-c", 'model_provider="openai"',
)
MAX_ENTRY_BYTES = 1024 * 1024


def validate_run(entry: object) -> dict:
    if not isinstance(entry, dict):
        raise ValueError("expected one runner plan entry")
    variant = entry.get("variant")
    repeat = entry.get("repeat")
    ablations = {f"ablate-{component}" for component in ABLATION_COMPONENTS}
    if variant not in (*VARIANTS, *ablations) or type(repeat) is not int or not 1 <= repeat <= 100:
        raise ValueError("expected a supported variant and runner repeat")
    if entry.get("run_id") != f"r{repeat:03d}-{variant}":
        raise ValueError("run ID does not match the runner variant and repeat")
    if entry.get("harness") != CODEX_VERSION or entry.get("provider") != "openai":
        raise ValueError("expected the supported Codex CLI version and OpenAI provider")
    if entry.get("network_policy") != "closed-input":
        raise ValueError("the adapter requires network_policy closed-input")
    model = entry.get("model")
    if not isinstance(model, str) or not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,127}", model):
        raise ValueError("expected a safe model identifier")
    prompt = entry.get("prompt")
    if not isinstance(prompt, str) or not prompt.strip() or "\x00" in prompt:
        raise ValueError("expected a nonempty task prompt")
    budget = entry.get("budget")
    validate_budget(budget)
    if set(budget) != {"timeout_seconds"}:
        raise ValueError("the Codex adapter supports timeout_seconds only")
    pin = entry.get("skill")
    if variant == "baseline":
        if pin is not None:
            raise ValueError("baseline requires a null skill pin")
    else:
        expected = BERKOPEC_SOURCE if variant == "berkopec" else DRP_SOURCE
        if not isinstance(pin, dict) or set(pin) != {"source", "revision"}:
            raise ValueError("expected a pinned skill source and commit")
        source, revision = pin["source"], pin["revision"]
        if source not in (expected, expected + ".git"):
            raise ValueError("unexpected skill repository for benchmark variant")
        if not isinstance(revision, str) or not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", revision):
            raise ValueError("expected a full Git commit revision")
    return entry


def copy_inputs(source: Path, destination: Path) -> None:
    destination.mkdir()
    file_count = 0
    for entry in sorted(source.iterdir()):
        mode = entry.lstat().st_mode
        if entry.name.startswith(".") or entry.name.casefold() in ("agents.md", "agents.override.md"):
            raise ValueError("participant input contains a hidden or host instruction file")
        target = destination / entry.name
        if stat.S_ISDIR(mode):
            copy_inputs(entry, target)
            file_count += 1
        elif stat.S_ISREG(mode) and entry.suffix.lower() in INPUT_SUFFIXES:
            copy_regular(entry, target)
            file_count += 1
        else:
            raise ValueError("participant inputs must be regular Markdown, text, CSV or JSON files")
    if not file_count:
        raise ValueError("participant inputs must contain at least one document")


def copy_regular(source: Path, destination: Path) -> None:
    # The operator supplies a trusted directory. Reject symlinks at leaf open as well.
    fd = os.open(source, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as input_file:
        if not stat.S_ISREG(os.fstat(input_file.fileno()).st_mode):
            raise ValueError("participant input changed during staging")
        with destination.open("xb") as output_file:
            shutil.copyfileobj(input_file, output_file)


def git(repo: Path, *args: str) -> bytes:
    env = dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_NO_REPLACE_OBJECTS="1", GIT_TERMINAL_PROMPT="0")
    return subprocess.run(
        ["git", "-C", str(repo), *args], env=env, check=True, timeout=15,
        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
    ).stdout


def export_skill(repo: Path, pin: dict, variant: str, destination: Path) -> None:
    source = pin["source"].removesuffix(".git")
    origin = git(repo, "config", "--local", "--get-all", "remote.origin.url").decode().splitlines()
    if len(origin) != 1 or origin[0].removesuffix(".git") != source:
        raise ValueError("local skill repository origin differs from the pinned source")
    revision = pin["revision"]
    if git(repo, "rev-parse", "--verify", f"{revision}^{{commit}}").decode().strip() != revision:
        raise ValueError("the pinned Git revision must name the exact commit object")
    if variant == "berkopec":
        prefix, selected = BERKOPEC_PATH, (BERKOPEC_PATH,)
    else:
        # Older DRP revisions keep the skill at the repository root; later ones under DRP_PACKAGE.
        packaged = git(repo, "ls-tree", "--full-tree", "--name-only", revision, "--", f"{DRP_PACKAGE}/SKILL.md")
        prefix = DRP_PACKAGE if packaged.strip() else ""
        selected = tuple(f"{prefix}/{path}" for path in DRP_PATHS) if prefix else DRP_PATHS
    listing = git(repo, "ls-tree", "-rz", "--full-tree", revision, "--", *selected)
    destination.mkdir()
    for entry in listing.rstrip(b"\0").split(b"\0"):
        if not entry:
            continue
        metadata, name = entry.split(b"\t", 1)
        mode, kind, object_id = metadata.decode("ascii").split()
        path = name.decode("utf-8")
        if prefix:
            if not path.startswith(prefix + "/"):
                raise ValueError("unexpected skill tree entry")
            path = path.removeprefix(prefix + "/")
        relative = PurePosixPath(path)
        if (
            mode not in ("100644", "100755") or kind != "blob" or relative.is_absolute()
            or any(piece in ("", ".", "..") or piece.startswith(".") for piece in path.split("/"))
            or relative.name.casefold() in ("agents.md", "agents.override.md")
        ):
            raise ValueError("unsupported file in pinned skill tree")
        target = destination.joinpath(*relative.parts)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as output:
            output.write(git(repo, "cat-file", "blob", object_id))
    if not (destination / "SKILL.md").is_file():
        raise ValueError("the pinned commit is missing SKILL.md")
    if variant != "berkopec" and not (destination / "config.json").is_file():
        raise ValueError("the pinned DRP commit is missing config.json")


@contextmanager
def report_lock(directory: Path, *, preflight: bool):
    # Lock the report directory rather than leaving a reservation after a forced timeout.
    fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        if not preflight:
            fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)


def publish_report(source: Path, destination: Path) -> None:
    if not stat.S_ISREG(source.lstat().st_mode) or not source.stat().st_size:
        raise ValueError("the Codex turn produced no report")
    # Stage with mode 0600 in the output directory, then link exclusively.
    with tempfile.NamedTemporaryFile(dir=destination.parent, prefix=".report-") as temporary:
        with source.open("rb") as report:
            shutil.copyfileobj(report, temporary)
        temporary.flush()
        os.link(temporary.name, destination)


def make_prompt(run: dict) -> str:
    instructions = (
        "Use only the supplied participant documents in inputs/ and any selected instructions in skill/. "
        "Keep the supplied task in scope. Use local reads only for these folders. "
        "Do not access the web, contact external services, dispatch other agents, install anything, "
        "or perform extra paid operations. Stay in a single sequential Native context. "
        "Disclose evidence gaps. Return the benchmark report as your final message.\n"
    )
    variant = run["variant"]
    if variant == "baseline":
        instructions += "Run the task without loading a skill.\n"
    elif variant == "berkopec":
        instructions += (
            "Manually load skill/SKILL.md as the Berkopec comparator. Apply compatible phases "
            "sequentially and disclose any skipped phase that requires delegation or external retrieval.\n"
        )
    else:
        profile = "standard" if variant.startswith("ablate-") else variant
        instructions += (
            f"Manually load skill/SKILL.md for Deep Research Pro. Use profile {profile}, "
            "runtime native and autonomous approval for this defined benchmark task. "
            "Respect the closed-input and sequential controls above.\n"
        )
    return instructions + "\nBenchmark task follows:\n\n" + run["prompt"]


def invoke_codex(codex: str, run: dict, work: Path) -> dict:
    # CLI settings govern the requested run. The host remains responsible for
    # filesystem/network isolation and for enforcing any whole-run resource policy.
    # The runner seed controls matrix ordering. Codex CLI exposes no model seed.
    report = work / "final.md"
    command = [
        codex, *EXEC_FLAGS, "--model", run["model"], "--json",
        "--output-last-message", str(report), "-",
    ]
    with tempfile.TemporaryFile(dir=work) as events:
        subprocess.run(
            command, cwd=work, input=make_prompt(run).encode("utf-8"),
            stdout=events, stderr=subprocess.DEVNULL, check=True,
            timeout=run["budget"]["timeout_seconds"],
        )
        events.seek(0)
        return import_events(events)


def check_codex_home() -> None:
    # Codex loads $CODEX_HOME/AGENTS.md even with --ignore-user-config.
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    if not home.is_absolute():
        raise ValueError("CODEX_HOME must be an absolute path")
    if any(os.path.lexists(home / name) for name in ("AGENTS.md", "AGENTS.override.md")):
        raise ValueError("CODEX_HOME holds global AGENTS instructions; use a dedicated benchmark CODEX_HOME")


def check_version(codex: str, timeout: float) -> None:
    version = subprocess.run(
        [codex, "--version"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        check=True, timeout=min(timeout, 15),
    ).stdout.splitlines()
    if not version or version[0] != CODEX_VERSION.encode("ascii"):
        raise ValueError("Codex executable version differs from the harness pin")


def run_entry(run: dict, args: argparse.Namespace) -> dict | None:
    if args.inputs.is_symlink() or args.reports.is_symlink():
        raise ValueError("input and report roots must be regular directories")
    inputs = args.inputs.resolve(strict=True)
    reports = args.reports.resolve(strict=True)
    if not inputs.is_dir() or not reports.is_dir() or inputs.is_relative_to(reports) or reports.is_relative_to(inputs):
        raise ValueError("input and report directories must exist and must not overlap")
    executable = shutil.which(args.codex)
    if executable is None:
        raise ValueError("Codex executable was not found")
    check_codex_home()
    codex = str(Path(executable).absolute())
    final = reports / (run["run_id"] + ".md")
    with report_lock(reports, preflight=args.check):
        if os.path.lexists(final):
            raise ValueError("a report already exists for the run ID")
        with tempfile.TemporaryDirectory(prefix="drp-codex-") as temporary:
            work = Path(temporary)
            copy_inputs(inputs, work / "inputs")
            variant = run["variant"]
            if variant != "baseline":
                path = args.berkopec_repo if variant == "berkopec" else args.drp_repo
                if path is None or not path.is_dir():
                    raise ValueError("the selected skill needs a local Git repository")
                export_skill(path, run["skill"], variant, work / "skill")
            check_version(codex, run["budget"]["timeout_seconds"])
            if args.check:
                return None
            telemetry = invoke_codex(codex, run, work)
            publish_report(work / "final.md", final)
            return telemetry


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", required=True, type=Path)
    parser.add_argument("--reports", required=True, type=Path)
    parser.add_argument("--drp-repo", type=Path)
    parser.add_argument("--berkopec-repo", type=Path)
    parser.add_argument("--codex", default="codex")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    try:
        payload = sys.stdin.buffer.read(MAX_ENTRY_BYTES + 1)
        if len(payload) > MAX_ENTRY_BYTES:
            raise ValueError("runner plan entry is too large")
        telemetry = run_entry(validate_run(read_json(payload)), args)
        if args.check:
            print("Codex adapter preflight passed.")
        else:
            print(json.dumps(telemetry, allow_nan=False))
        return 0
    except (subprocess.SubprocessError, OSError, ValueError, RecursionError):
        # Runner discards adapter stderr. Keep standalone errors free of capture data.
        print("codex adapter: invalid trial, unavailable input, or unsuccessful CLI run", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
