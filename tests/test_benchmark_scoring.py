import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from benchmarks.blinding import prepare_packet


ROOT = Path(__file__).resolve().parents[1]
RUBRIC = json.loads((ROOT / "benchmarks/corpus/rubric.json").read_text(encoding="utf-8"))


class BenchmarkScoringTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        scratch = Path(directory.name)
        self.records_file = scratch / "records.json"
        manifest = scratch / "manifest.json"
        (scratch / "reviewed.md").write_text("Verified evidence.", encoding="utf-8")
        manifest.write_text(json.dumps({
            "case_id": "C06",
            "case_version": "v1",
            "evidence_snapshot_id": "python-support-2026-06-30",
            "reports": [{"run_id": "r001-light", "path": "reviewed.md"}],
        }), encoding="utf-8")
        prepare_packet(manifest, scratch / "packet", seed=1)
        self.index_file = scratch / "packet/graders/index.json"
        self.packet_id = json.loads(self.index_file.read_bytes())["packet_id"]
        self.failing_gate = RUBRIC["critical_failures"][0]
        self.criterion = next(iter(RUBRIC["weights"]))

    def record(self, grader, *, fraction=1.0, gate="pass"):
        return {
            "output_id": "output-001",
            "grader_id": grader,
            "scores": {name: fraction if name == self.criterion else 1 for name in RUBRIC["weights"]},
            "gates": {
                name: gate if name == self.failing_gate else "pass"
                for name in RUBRIC["critical_failures"]
            },
        }

    def score(self, records, *, evidence_snapshot_id="python-support-2026-06-30",
              packet_id=None):
        envelope = {
            "case_id": "C06",
            "case_version": "v1",
            "evidence_snapshot_id": evidence_snapshot_id,
            "packet_id": self.packet_id if packet_id is None else packet_id,
            "reviews": records,
        }
        self.records_file.write_text(json.dumps(envelope), encoding="utf-8")
        return subprocess.run(
            [sys.executable, "-m", "benchmarks.scoring", str(self.index_file), str(self.records_file)],
            cwd=ROOT, text=True, capture_output=True, timeout=5,
        )

    def one_output(self, records):
        process = self.score(records)
        self.assertEqual(process.returncode, 0, process.stderr)
        return json.loads(process.stdout)["outputs"][0]

    def test_calculates_scores_without_unblinding(self):
        output = self.one_output([self.record("g1"), self.record("g2", fraction=0.75)])
        self.assertEqual(output["output_id"], "output-001")
        self.assertEqual(output["score_range"], [93.75, 100])
        self.assertEqual(output["reviews"][1]["weighted_score"], 93.75)
        self.assertEqual(output["criterion_disagreements"], [])
        self.assertTrue(output["numeric_review_complete"])

    def test_flags_gate_and_material_criterion_disagreement(self):
        output = self.one_output([self.record("g1"), self.record("g2", fraction=0.5, gate="fail")])
        self.assertEqual(output["criterion_disagreements"], [self.criterion])
        self.assertEqual(output["gate_disagreements"], [self.failing_gate])
        self.assertEqual(output["score_range"], [87.5, 100])
        self.assertFalse(output["numeric_review_complete"])

    def test_null_and_unresolved_gate_are_not_treated_as_zero_or_pass(self):
        pending = self.record("g2", fraction=None, gate="unresolved")
        output = self.one_output([self.record("g1"), pending])
        self.assertIsNone(output["reviews"][1]["weighted_score"])
        self.assertIsNone(output["score_range"])
        self.assertEqual(output["unresolved_gates"], [self.failing_gate])
        self.assertFalse(output["numeric_review_complete"])

    def test_agreed_gate_failure_blocks_approval_even_with_perfect_scores(self):
        output = self.one_output([self.record("g1", gate="fail"), self.record("g2", gate="fail")])
        self.assertEqual(output["score_range"], [100, 100])
        self.assertEqual(output["confirmed_gate_failures"], [self.failing_gate])
        self.assertTrue(output["numeric_review_complete"])

    def test_insufficient_reviews_and_invalid_records(self):
        output = self.one_output([])
        self.assertEqual(output["reviews"], [])
        self.assertFalse(output["numeric_review_complete"])
        invalid = self.record("g2", fraction=0.3)
        duplicate = self.record("g1")
        unknown = {**self.record("g3"), "output_id": "output-999"}
        for records in ([invalid], [duplicate, duplicate], [unknown]):
            with self.subTest(records=records):
                process = self.score(records)
                self.assertNotEqual(process.returncode, 0)
                self.assertFalse(process.stdout)
        wrong_snapshot = self.score([duplicate], evidence_snapshot_id="other")
        self.assertNotEqual(wrong_snapshot.returncode, 0)
        self.assertFalse(wrong_snapshot.stdout)
        wrong_packet = self.score([duplicate], packet_id="another-packet")
        self.assertNotEqual(wrong_packet.returncode, 0)
        self.assertFalse(wrong_packet.stdout)
