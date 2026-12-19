import json
from pathlib import Path
import unittest

from benchmarks import results


class BenchmarkResultTests(unittest.TestCase):
    def build(self, telemetry):
        return results.build_result(
            {"run_id": "test-run", "variant": "light"}, telemetry,
            latency_seconds=1.25, status="completed", exit_code=0,
        )

    def test_missing_telemetry_has_explicit_reason(self):
        result = self.build(None)
        unknown = {"value": None, "reason": "not_reported"}
        self.assertEqual(result["metrics"]["input_tokens"], unknown)
        self.assertEqual(result["metrics"]["monetary_cost"], unknown)
        self.assertEqual(result["metrics"]["latency_seconds"], {
            "value": 1.25, "status": "measured",
        })

    def test_preserves_zero_estimates_and_disjoint_units(self):
        result = self.build({
            "metrics": {
                "monetary_cost": {"value": 0, "currency": "USD", "status": "measured"},
                "output_tokens": {"value": 13, "status": "estimated"},
                "input_tokens": {"value": None, "reason": "host_unavailable"},
            },
            "proxies": {
                "http_transactions": {"value": 4},
                "curl_operations": {"value": 3},
                "capability_probes": {"value": 2},
            },
        })
        self.assertEqual(result["metrics"]["monetary_cost"]["value"], 0)
        self.assertEqual(result["metrics"]["output_tokens"]["status"], "estimated")
        self.assertEqual(result["metrics"]["input_tokens"]["reason"], "host_unavailable")
        self.assertIsNone(result["metrics"]["total_tokens"]["value"])
        self.assertEqual(result["proxies"]["http_transactions"]["value"], 4)
        self.assertEqual(result["proxies"]["curl_operations"]["value"], 3)
        self.assertEqual(result["proxies"]["capability_probes"]["value"], 2)

    def test_imports_only_aggregate_sanitized_artifacts(self):
        path = (Path(__file__).resolve().parents[1] /
                "benchmarks/fixtures/synthetic-pilot-artifacts.json")
        result = self.build(json.loads(path.read_text(encoding="utf-8")))
        self.assertEqual(result["actual_runtime"], "multiagent")
        self.assertEqual(result["activation_path"], "pinned_source")
        self.assertEqual(result["metrics"]["real_subagents"]["value"], 1)
        self.assertEqual(result["metrics"]["budget_violations"]["value"], 0)
        for key, count in {
            "dispatches": 3, "capability_probes": 2, "unique_consulted_sources": 3,
            "unique_cited_sources": 2, "independent_cited_source_groups": 1,
            "excerpt_checks": 3, "ledger_incidents": 0,
        }.items():
            self.assertEqual(result["proxies"][key]["value"], count, key)
        self.assertIsNone(result["metrics"]["monetary_cost"]["value"])
        self.assertNotIn("artifacts", result)

    def test_rejects_invalid_metrics_and_unapproved_fields(self):
        invalid = [
            [],
            {"metrics": {"input_tokens": {"value": True}}},
            {"metrics": {"input_tokens": {"value": -1}}},
            {"metrics": {"output_tokens": {"value": 0.5}}},
            {"metrics": {"monetary_cost": {"value": 2}}},
            {"metrics": {"monetary_cost": {"value": float("inf"), "currency": "USD"}}},
            {"metrics": {"quality_score": {"value": 101, "basis": "blinded"}}},
            {"metrics": {"quality_score": {"value": 85}}},
            {"metrics": {"input_tokens": {"value": None}}},
            {"metrics": {"input_tokens": {"value": 1, "reason": "not_reported"}}},
            {"metrics": {"output_tokens": {"value": None, "reason": "private URL"}}},
            {"metrics": {"latency_seconds": {"value": 0}}},
            {"proxies": {"http_transactions": {"value": 1, "stderr": "private"}}},
            {"stdout": "private"},
            {"actual_runtime": "unrecognized"},
        ]
        for telemetry in invalid:
            with self.subTest(telemetry=telemetry), self.assertRaises(ValueError):
                self.build(telemetry)

    def test_rejects_conflicting_measured_artifact_count(self):
        telemetry = {
            "proxies": {"capability_probes": {"value": 0}},
            "artifacts": {"capability_snapshot": {"capability_probes": 2}},
        }
        with self.assertRaises(ValueError):
            self.build(telemetry)

    def test_source_with_unknown_group_does_not_count_as_independent(self):
        result = self.build({
            "artifacts": {"evidence": [
                {"source_id": "S1", "source_group": None, "consulted": True, "cited": True},
            ]},
        })
        self.assertEqual(result["proxies"]["independent_cited_source_groups"], {
            "value": None, "reason": "incomplete",
        })
        self.assertEqual(result["proxies"]["unique_cited_sources"]["value"], 1)
        self.assertEqual(result["proxies"]["excerpt_checks"]["reason"], "incomplete")

    def test_missing_worker_confirmation_keeps_total_unknown(self):
        result = self.build({"artifacts": {"research_state": {
            "dispatch_records": [{"id": "D1", "worker_id": "W1"}, {"id": "D2"}],
        }}})
        self.assertIsNone(result["metrics"]["real_subagents"]["value"])
        self.assertEqual(result["metrics"]["real_subagents"]["reason"], "incomplete")
        self.assertEqual(result["proxies"]["dispatches"]["value"], 2)

    def test_rejects_duplicate_dispatch_ids_and_unapproved_artifact_details(self):
        invalid = [
            {"research_state": {"dispatch_records": [{"id": "D1"}, {"id": "D1"}]}},
            {"cost_ledger": {"entries": [{"status": "settled", "secret": "sk-example"}]}},
            {"evidence": [
                {"source_id": "S1", "consulted": True, "cited": True, "excerpt": "private"},
            ]},
        ]
        for artifacts in invalid:
            with self.subTest(artifacts=artifacts), self.assertRaises(ValueError):
                self.build({"artifacts": artifacts})
