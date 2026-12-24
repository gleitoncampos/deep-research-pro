import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from benchmarks.summary import summarize


ROOT = Path(__file__).resolve().parents[1]
CASE = {"case_id": "C06", "case_version": "v1", "evidence_snapshot_id": "python-support-2026-06-30"}


def metric(value, **extra):
    return {"value": value, "status": "measured", **extra} if value is not None else {"value": None, "reason": "not_reported"}


class BenchmarkSummaryTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.scratch = Path(directory.name)
        self.runs = self.scratch / "results"
        self.runs.mkdir()
        self.coordinator = {"schema_version": 2, **CASE, "packet_id": "p1", "seed": 7, "run_ids": {}}
        self.scoring = {"schema_version": 1, **CASE, "packet_id": "p1", "outputs": []}

    def add_run(self, run_id, variant, status="completed", *, latency=10.0, cost=None,
                tokens=(100, 20), scores=None, currency="USD"):
        folder = self.runs / run_id
        folder.mkdir()
        (folder / "result.json").write_text(json.dumps({
            "schema_version": 1,
            "run": {"run_id": run_id, "variant": variant},
            "status": status,
            "metrics": {"latency_seconds": metric(latency), "monetary_cost": metric(cost, currency=currency)},
            "proxies": {
                "codex_thread_input_tokens": metric(tokens[0]),
                "codex_thread_output_tokens": metric(tokens[1]),
            },
        }), encoding="utf-8")
        if scores is not None:
            output_id = f"output-{len(self.coordinator['run_ids']) + 1:03d}"
            self.coordinator["run_ids"][output_id] = run_id
            self.scoring["outputs"].append({
                "output_id": output_id,
                "reviews": [{"grader_id": f"g{n}", "weighted_score": s} for n, s in enumerate(scores)],
            })

    def test_failed_run_counts_as_failure_not_zero(self):
        self.add_run("r001-light", "light", scores=[0.8, 0.6])
        self.add_run("r002-light", "light", status="timed_out", latency=None)
        light = summarize(self.runs, self.coordinator, self.scoring)["variants"]["light"]
        self.assertEqual(light["runs"], 2)
        self.assertEqual(light["failed"], [{"run_id": "r002-light", "reason": "timed_out"}])
        self.assertEqual(light["quality"], {"mean": 0.7, "min": 0.7, "max": 0.7, "n": 1})

    def test_null_metric_is_counted_not_averaged(self):
        self.add_run("r001-deep", "deep", latency=30.0, cost=None, tokens=(1000, 200), scores=[1, 1])
        self.add_run("r002-deep", "deep", latency=10.0, cost=None, tokens=(None, 50), scores=[0.5, 0.5])
        deep = summarize(self.runs, self.coordinator, self.scoring)["variants"]["deep"]
        self.assertEqual(deep["latency_seconds"], {"mean": 20.0, "min": 10.0, "max": 30.0, "n_measured": 2, "n_null": 0})
        self.assertEqual(deep["monetary_cost"], {"mean": None, "min": None, "max": None, "n_measured": 0, "n_null": 2, "currency": None})
        self.assertEqual(deep["codex_thread_tokens"], {"mean": 1200, "min": 1200, "max": 1200, "n_measured": 1, "n_null": 1})
        self.assertEqual(deep["quality"], {"mean": 0.75, "min": 0.5, "max": 1.0, "n": 2})

    def test_completed_run_without_score_is_reported_unscored(self):
        self.add_run("r001-baseline", "baseline")
        baseline = summarize(self.runs, self.coordinator, self.scoring)["variants"]["baseline"]
        self.assertEqual(baseline["unscored"], ["r001-baseline"])
        self.assertEqual(baseline["quality"]["n"], 0)

    def test_non_completed_run_is_left_out_of_metrics(self):
        self.add_run("r001-light", "light", latency=30.0, cost=1.0, scores=[1, 1])
        self.add_run("r002-light", "light", status="timed_out", latency=2400.0, cost=9.0)
        light = summarize(self.runs, self.coordinator, self.scoring)["variants"]["light"]
        self.assertEqual(light["latency_seconds"], {"mean": 30.0, "min": 30.0, "max": 30.0, "n_measured": 1, "n_null": 0})
        self.assertEqual(light["monetary_cost"], {"mean": 1.0, "min": 1.0, "max": 1.0, "n_measured": 1, "n_null": 0, "currency": "USD"})

    def test_mixed_currencies_are_rejected(self):
        self.add_run("r001-deep", "deep", cost=1.0, currency="USD", scores=[1, 1])
        self.add_run("r002-deep", "deep", cost=2.0, currency="BRL", scores=[1, 1])
        with self.assertRaises(ValueError):
            summarize(self.runs, self.coordinator, self.scoring)

    def test_partial_grader_set_is_unscored(self):
        self.add_run("r001-light", "light", scores=[80.0, None])
        light = summarize(self.runs, self.coordinator, self.scoring)["variants"]["light"]
        self.assertEqual(light["unscored"], ["r001-light"])
        self.assertEqual(light["quality"]["n"], 0)

    def test_mismatched_packet_is_rejected(self):
        self.add_run("r001-light", "light", scores=[1, 1])
        self.scoring["packet_id"] = "other"
        with self.assertRaises(ValueError):
            summarize(self.runs, self.coordinator, self.scoring)

    def test_cli_writes_summary_file(self):
        self.add_run("r001-light", "light", scores=[1, 0.5])
        paths = []
        for name, value in (("coordinator.json", self.coordinator), ("scoring.json", self.scoring)):
            path = self.scratch / name
            path.write_text(json.dumps(value), encoding="utf-8")
            paths.append(str(path))
        process = subprocess.run(
            [sys.executable, "-m", "benchmarks.summary", str(self.runs), *paths],
            cwd=ROOT, text=True, capture_output=True, timeout=15,
        )
        self.assertEqual(process.returncode, 0, process.stderr)
        written = json.loads((self.runs / "summary-C06.json").read_text(encoding="utf-8"))
        self.assertEqual(written["variants"]["light"]["quality"]["mean"], 0.75)


if __name__ == "__main__":
    unittest.main()
