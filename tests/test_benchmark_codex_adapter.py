import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
DRP_SOURCE = "https://github.com/gleitoncampos/deep-research-pro"
BERKOPEC_SOURCE = "https://github.com/nateberkopec/agent-stuff"


@unittest.skipUnless(os.name == "posix" and shutil.which("git"), "requires Git and POSIX executables")
class CodexAdapterTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.scratch = Path(directory.name)
        self.inputs = self.scratch / "inputs"
        self.inputs.mkdir()
        (self.inputs / "prompt-data.md").write_text("Closed evidence packet.\n", encoding="utf-8")
        self.reports = self.scratch / "reports"
        self.reports.mkdir()
        self.capture = self.scratch / "calls.jsonl"
        self.codex_home = self.scratch / "codex-home"
        self.codex_home.mkdir()
        self.fake = self.scratch / "fake-codex"
        self.fake.write_text(f"#!{sys.executable}\n" + r"""
import json
import os
from pathlib import Path
import sys

arguments = sys.argv[1:]
if arguments == ["--version"]:
    print("codex-cli 0.178.0")
    sys.exit(0)

instruction = Path("skill/SKILL.md")
with Path(os.environ["DRP_TEST_CALLS"]).open("a", encoding="utf-8") as log:
    log.write(json.dumps({
        "arguments": arguments,
        "prompt": sys.stdin.read(),
        "input": Path("inputs/prompt-data.md").read_text(encoding="utf-8"),
        "skill": instruction.read_text(encoding="utf-8") if instruction.is_file() else None,
        "skill_files": sorted(p.relative_to("skill").as_posix() for p in Path("skill").rglob("*") if p.is_file()),
    }) + "\n")
last_message = Path(arguments[arguments.index("--output-last-message") + 1])
last_message.write_text("# Findings\nA test report.\n", encoding="utf-8")
if os.environ.get("DRP_TEST_FAILURE"):
    sys.exit(3)
for event in [
    {"type": "thread.started", "thread_id": "private-id"},
    {"type": "turn.started"},
    {"type": "turn.completed", "usage": {"input_tokens": 40, "output_tokens": 9}},
]:
    print(json.dumps(event))
""", encoding="utf-8")
        self.fake.chmod(0o700)
        self.entry = {
            "model": "pinned-test-model",
            "provider": "openai",
            "harness": "codex-cli 0.178.0",
            "network_policy": "closed-input",
            "prompt": "What does the supplied evidence establish?\nState its limits.",
            "budget": {"timeout_seconds": 5},
            "run_id": "r001-baseline",
            "variant": "baseline",
            "skill": None,
            "repeat": 1,
            "seed": 39,
            "order": 3,
        }

    def execute(self, *options, fail=False):
        overrides = {"DRP_TEST_CALLS": str(self.capture), "CODEX_HOME": str(self.codex_home)}
        if fail:
            overrides["DRP_TEST_FAILURE"] = "1"
        return subprocess.run(
            [sys.executable, "-m", "benchmarks.codex_adapter",
             "--inputs", str(self.inputs), "--reports", str(self.reports),
             "--codex", str(self.fake), *options],
            cwd=ROOT, env={**os.environ, **overrides}, input=json.dumps(self.entry),
            text=True, capture_output=True, timeout=15,
        )

    def make_checkout(self, name, source, paths):
        folder = self.scratch / name
        folder.mkdir()

        def git(*arguments):
            return subprocess.check_output(
                ["git", "-C", str(folder), *arguments], text=True, stderr=subprocess.PIPE,
            ).strip()

        git("init", "--quiet")
        for relative, content in paths.items():
            file = folder / relative
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text(content, encoding="utf-8")
        git("add", "--all")
        git("-c", "user.name=Benchmark test", "-c", "user.email=test@example.invalid",
            "-c", "commit.gpgSign=false", "commit", "--quiet", "-m", "Build skill fixture")
        git("remote", "add", "origin", source + ".git")
        return folder, git("rev-parse", "HEAD")

    def calls(self):
        return [json.loads(line) for line in self.capture.read_text(encoding="utf-8").splitlines()]

    def test_preflight_has_no_model_call_or_report(self):
        process = self.execute("--check")
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertFalse(self.capture.exists())
        self.assertEqual(list(self.reports.iterdir()), [])

    def test_baseline_keeps_case_exact_and_exports_only_scoped_metrics(self):
        process = self.execute()
        self.assertEqual(process.returncode, 0, process.stderr)
        call, = self.calls()
        self.assertIsNone(call["skill"])
        self.assertIn(self.entry["prompt"], call["prompt"])
        self.assertIn("Closed evidence packet.", call["input"])
        for flag in ("--no-daemon", "--ignore-user-config", "--ephemeral", "read-only",
                     "skip_host_skill_discovery", 'web_search="disabled"', 'approval_policy="never"',
                     "suppress_unstable_features_warning=true", self.entry["model"]):
            self.assertIn(flag, call["arguments"])
        pairs = set(zip(call["arguments"], call["arguments"][1:]))
        for feature in ("browser_use", "browser_use_external", "in_app_browser", "computer_use"):
            self.assertIn(("--disable", feature), pairs)
        report, = self.reports.iterdir()
        self.assertEqual(report.name, "r001-baseline.md")
        self.assertEqual(report.read_text(encoding="utf-8"), "# Findings\nA test report.\n")
        self.assertEqual(report.stat().st_mode & 0o077, 0)
        result = json.loads(process.stdout)
        self.assertEqual(result["proxies"]["codex_thread_input_tokens"]["value"], 40)
        self.assertNotIn("private-id", process.stdout)
        self.assertIsNone(result.get("actual_runtime"))

    def test_native_deep_and_comparator_use_pinned_manual_skill(self):
        for index, (variant, source, option, paths) in enumerate((
            ("deep", DRP_SOURCE, "--drp-repo", {
                "SKILL.md": "# DRP skill", "config.json": "{}", "profiles/deep.md": "Profile",
                "benchmarks/private.md": "Excluded",
            }),
            ("deep", DRP_SOURCE, "--drp-repo", {
                "skills/deep-research-pro/SKILL.md": "# DRP packaged skill",
                "skills/deep-research-pro/config.json": "{}",
                "skills/deep-research-pro/profiles/deep.md": "Profile",
                "benchmarks/corpus/c01/v1/grader-key.md": "Excluded",
            }),
            ("berkopec", BERKOPEC_SOURCE, "--berkopec-repo", {
                "skills/deep-research/SKILL.md": "# Original comparator",
                "skills/deep-research/references/guide.md": "Comparator reference",
            }),
        )):
            with self.subTest(variant=variant, index=index):
                repo, revision = self.make_checkout(f"{variant}-{index}", source, paths)
                self.entry.update(
                    variant=variant, repeat=index + 1, run_id=f"r{index + 1:03d}-{variant}",
                    skill={"source": source, "revision": revision},
                )
                process = self.execute(option, str(repo))
                self.assertEqual(process.returncode, 0, process.stderr)
                call = self.calls()[-1]
                self.assertTrue(call["skill"].startswith("#"))
                self.assertIn("SKILL.md", call["skill_files"])
                self.assertFalse(any(name.startswith(("benchmarks/", "skills/")) for name in call["skill_files"]))
                self.assertIn("skill/SKILL.md", call["prompt"])
                self.assertIn(self.entry["prompt"], call["prompt"])
                if variant == "deep":
                    self.assertIn("deep", call["prompt"].lower())
                    self.assertIn("native", call["prompt"].lower())

    def test_unsupported_cap_and_existing_report_fail_before_launch(self):
        self.entry["budget"]["max_total_tokens"] = 10
        self.assertNotEqual(self.execute().returncode, 0)
        self.assertFalse(self.capture.exists())
        del self.entry["budget"]["max_total_tokens"]
        report = self.reports / "r001-baseline.md"
        report.write_text("preserve", encoding="utf-8")
        self.assertNotEqual(self.execute().returncode, 0)
        self.assertFalse(self.capture.exists())
        self.assertEqual(report.read_text(encoding="utf-8"), "preserve")

    def test_global_agents_instructions_fail_before_launch(self):
        for name in ("AGENTS.md", "AGENTS.override.md"):
            instructions = self.codex_home / name
            instructions.write_text("Answer in another language.", encoding="utf-8")
            for options in (("--check",), ()):
                self.assertNotEqual(self.execute(*options).returncode, 0)
            self.assertFalse(self.capture.exists())
            self.assertEqual(list(self.reports.iterdir()), [])
            instructions.unlink()
        process = self.execute()
        self.assertEqual(process.returncode, 0, process.stderr)

    def test_relative_codex_home_fails_before_launch(self):
        self.codex_home = Path("relative-codex-home")
        for options in (("--check",), ()):
            self.assertNotEqual(self.execute(*options).returncode, 0)
        self.assertFalse(self.capture.exists())

    def test_ablation_variant_is_accepted_and_prompted_as_standard(self):
        from benchmarks.codex_adapter import DRP_SOURCE, make_prompt, validate_run
        entry = validate_run({
            **self.entry, "run_id": "r001-ablate-coverage-audit", "variant": "ablate-coverage-audit",
            "skill": {"source": DRP_SOURCE, "revision": "b" * 40},
        })
        self.assertIn("Use profile standard,", make_prompt(entry))
        with self.assertRaises(ValueError):
            validate_run({**entry, "run_id": "r001-ablate-made-up", "variant": "ablate-made-up"})

    def test_wrong_pin_does_not_launch_and_failed_turn_leaves_no_report(self):
        repo, _ = self.make_checkout("wrong-pin", DRP_SOURCE, {"SKILL.md": "# skill", "config.json": "{}"})
        self.entry.update(
            variant="light", run_id="r001-light", skill={"source": DRP_SOURCE, "revision": "0" * 40},
        )
        self.assertNotEqual(self.execute("--drp-repo", str(repo)).returncode, 0)
        self.assertFalse(self.capture.exists())
        self.entry.update(variant="baseline", run_id="r001-baseline", skill=None)
        failure = self.execute(fail=True)
        self.assertNotEqual(failure.returncode, 0)
        self.assertEqual(failure.stdout, "")
        self.assertEqual(list(self.reports.iterdir()), [])
