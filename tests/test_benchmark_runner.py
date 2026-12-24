import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest


ROOT = Path(__file__).resolve().parents[1]
VARIANTS = ("baseline", "berkopec", "light", "standard", "deep")


class BenchmarkRunnerTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.output = self.root / "output"
        self.manifest = self.root / "manifest.json"
        self.config = {
            "model": "offline-fixture-v1",
            "provider": "offline-fixture",
            "harness": "fixture-adapter/1.0",
            "network_policy": "offline",
            "prompt": "Explain this public fixture.",
            "budget": {"timeout_seconds": 2, "max_tool_calls": 0},
            "repeats": 2,
            "seed": 19,
            "variants": {
                name: None if name == "baseline" else {
                    "source": "fixture-berkopec" if name == "berkopec" else "fixture-drp",
                    "revision": "a" * 40,
                }
                for name in VARIANTS
            },
        }
        self.adapter = self.root / "adapter.py"
        self.adapter.write_text(
            "import json, sys\n"
            "run = json.load(sys.stdin)\n"
            "assert run['network_policy'] == 'offline'\n"
            "assert run['budget']['max_tool_calls'] == 0\n"
            "print(json.dumps({}))\n",
            encoding="utf-8",
        )

    def command(self, action, *args):
        self.manifest.write_text(json.dumps(self.config), encoding="utf-8")
        return subprocess.run(
            [sys.executable, "-m", "benchmarks.runner", action, str(self.manifest), *args],
            cwd=ROOT,
            text=True,
            capture_output=True,
            timeout=15,
        )

    def execute(self):
        return self.command("run", str(self.output), "--", sys.executable, str(self.adapter))

    def test_plan_is_repeatable_and_matches_the_seed_within_each_repeat(self):
        first = self.command("plan")
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(first.stdout, self.command("plan").stdout)
        runs = json.loads(first.stdout)
        self.assertEqual(len(runs), 10)
        self.assertEqual(len({run["run_id"] for run in runs}), 10)
        for repeat in (1, 2):
            group = [run for run in runs if run["repeat"] == repeat]
            self.assertEqual({run["variant"] for run in group}, set(VARIANTS))
            self.assertEqual({run["seed"] for run in group}, {18 + repeat})

    def test_rejects_nonmatching_drp_pins(self):
        self.config["variants"]["light"]["revision"] = "b" * 40
        process = self.command("plan")
        self.assertNotEqual(process.returncode, 0)
        self.assertIn("same skill pin", process.stderr)

    def test_writes_each_result_and_protects_completed_outputs(self):
        self.config["repeats"] = 1
        process = self.execute()
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertEqual(len(list(self.output.glob("*/result.json"))), 5)
        previous_plan = (self.output / "plan.json").read_text(encoding="utf-8")
        self.assertNotEqual(self.execute().returncode, 0)
        self.assertEqual((self.output / "plan.json").read_text(encoding="utf-8"), previous_plan)

    def test_records_bad_adapter_output_and_continues_matrix(self):
        self.config["repeats"] = 1
        self.adapter.write_text("print('private diagnostic text')\n", encoding="utf-8")
        process = self.execute()
        self.assertNotEqual(process.returncode, 0)
        results = list(self.output.glob("*/result.json"))
        self.assertEqual(len(results), 5)
        for result in results:
            contents = result.read_text(encoding="utf-8")
            self.assertIn('"adapter_error"', contents)
            self.assertNotIn("private diagnostic text", contents)

    def test_preserves_timeout_and_process_failure(self):
        self.config["repeats"] = 1
        self.config["budget"]["timeout_seconds"] = 0.25
        self.adapter.write_text(
            "import json, sys, time\n"
            "run = json.load(sys.stdin)\n"
            "if run['variant'] == 'baseline':\n"
            "    time.sleep(2)\n"
            "sys.exit(7)\n",
            encoding="utf-8",
        )
        self.assertNotEqual(self.execute().returncode, 0)
        cases = (("baseline", "timed_out"), ("deep", "failed"))
        for variant, status in cases:
            results = list(self.output.glob(f"*-{variant}/result.json"))
            self.assertEqual(len(results), 1)
            result = results[0]
            self.assertIn(f'"{status}"', result.read_text(encoding="utf-8"))

    @unittest.skipUnless(os.name == "posix", "requires POSIX process groups")
    def test_timeout_stops_adapter_children(self):
        self.config["repeats"] = 1
        self.config["budget"]["timeout_seconds"] = 0.3
        marker = self.root / "child-survived"
        self.adapter.write_text(
            "import json, subprocess, sys, time\n"
            "run = json.load(sys.stdin)\n"
            "if run['variant'] == 'baseline':\n"
            "    code = 'import time; from pathlib import Path; time.sleep(0.7); Path(sys.argv[1]).touch()'\n"
            f"    subprocess.Popen([sys.executable, '-c', 'import sys; ' + code, {str(marker)!r}])\n"
            "    time.sleep(2)\n"
            "print('{}')\n",
            encoding="utf-8",
        )
        self.assertNotEqual(self.execute().returncode, 0)
        time.sleep(0.8)
        self.assertFalse(marker.exists())


class AblationPlanTests(unittest.TestCase):
    def manifest(self, ablations):
        pin = {"source": "fixture-drp", "revision": "a" * 40}
        return {
            "model": "offline-fixture-v1", "provider": "offline-fixture", "harness": "fixture-adapter/1.0",
            "network_policy": "offline", "prompt": "Explain this public fixture.",
            "budget": {"timeout_seconds": 2}, "repeats": 2, "seed": 19,
            "variants": {"standard": pin}, "ablations": ablations,
        }

    def ablation(self, **changes):
        return {"source": "fixture-drp", "revision": "b" * 40, "removes": ["references/coverage-audit.md"], **changes}

    def test_ablation_manifest_plans_standard_and_each_ablation(self):
        from benchmarks.runner import build_plan
        runs = build_plan(self.manifest({"coverage-audit": self.ablation()}))
        self.assertEqual({r["variant"] for r in runs}, {"standard", "ablate-coverage-audit"})
        self.assertEqual(len(runs), 4)
        self.assertIn("r002-ablate-coverage-audit", {r["run_id"] for r in runs})

    def test_ablation_rejects_unknown_component(self):
        from benchmarks.runner import build_plan
        with self.assertRaisesRegex(ValueError, "unknown ablation component"):
            build_plan(self.manifest({"made-up": self.ablation()}))

    def test_ablation_requires_removes_list(self):
        from benchmarks.runner import build_plan
        with self.assertRaisesRegex(ValueError, "removes"):
            build_plan(self.manifest({"coverage-audit": self.ablation(removes=[])}))

    def test_ablation_revision_must_differ_from_standard_and_other_ablations(self):
        from benchmarks.runner import build_plan
        with self.assertRaisesRegex(ValueError, "distinct commit"):
            build_plan(self.manifest({"coverage-audit": self.ablation(revision="a" * 40)}))
        with self.assertRaisesRegex(ValueError, "distinct commit"):
            build_plan(self.manifest({"coverage-audit": self.ablation(), "hypothesis-design": self.ablation()}))

    def test_ablation_removes_must_be_unique_repository_paths(self):
        from benchmarks.runner import build_plan
        for removes in (["SKILL.md", "SKILL.md"], ["/etc/passwd"], ["../outside.md"], ["references/../SKILL.md"]):
            with self.subTest(removes=removes), self.assertRaisesRegex(ValueError, "removes"):
                build_plan(self.manifest({"coverage-audit": self.ablation(removes=removes)}))

    def test_ablation_requires_the_standard_source(self):
        from benchmarks.runner import build_plan
        with self.assertRaisesRegex(ValueError, "source"):
            build_plan(self.manifest({"coverage-audit": self.ablation(source="other")}))

    def test_ablation_manifest_allows_only_standard_variant(self):
        from benchmarks.runner import build_plan
        manifest = self.manifest({"coverage-audit": self.ablation()})
        manifest["variants"]["light"] = manifest["variants"]["standard"]
        with self.assertRaisesRegex(ValueError, "standard"):
            build_plan(manifest)

    def test_ablation_entry_pin_omits_removes(self):
        from benchmarks.runner import build_plan
        runs = build_plan(self.manifest({"coverage-audit": self.ablation()}))
        run = next(r for r in runs if r["variant"] == "ablate-coverage-audit")
        self.assertEqual(run["skill"], {"source": "fixture-drp", "revision": "b" * 40})
