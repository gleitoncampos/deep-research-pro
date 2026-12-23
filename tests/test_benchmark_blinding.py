import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from benchmarks.blinding import prepare_packet


ROOT = Path(__file__).resolve().parents[1]


class BenchmarkBlindingTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.manifest = self.root / "manifest.json"
        self.inputs = {
            "case_id": "C06",
            "case_version": "v1",
            "evidence_snapshot_id": "python-support-2026-06-30",
            "reports": [
                {"run_id": "r001-standard", "path": "standard.md"},
                {"run_id": "r001-baseline", "path": "baseline.md"},
            ],
        }
        (self.root / "standard.md").write_bytes(b"# Finding A\r\nEvidence [S1]\r\n")
        (self.root / "baseline.md").write_bytes(b"# Finding B\nEvidence [S2]\n")

    def prepare(self, directory, *options):
        self.manifest.write_text(json.dumps(self.inputs), encoding="utf-8")
        return subprocess.run(
            [sys.executable, "-m", "benchmarks.blinding",
             str(self.manifest), str(directory), *options],
            cwd=ROOT, text=True, capture_output=True, timeout=5,
        )

    def test_only_opaque_ids_leave_the_coordinator_directory(self):
        destination = self.root / "packet"
        run = self.prepare(destination, "--seed", "23")
        self.assertEqual(run.returncode, 0, run.stderr)
        grader = destination / "graders"
        index = json.loads((grader / "index.json").read_bytes())
        mapping = json.loads((destination / "coordinator.json").read_bytes())
        self.assertEqual(index["case_id"], "C06")
        self.assertEqual(index["evidence_snapshot_id"], "python-support-2026-06-30")
        self.assertNotIn("seed", index)
        self.assertEqual(mapping["seed"], 23)
        self.assertEqual(index["packet_id"], mapping["packet_id"])
        files = [row["report"] for row in index["reports"]]
        self.assertEqual(set(p.name for p in grader.iterdir()), {*files, "index.json"})
        for entry in index["reports"]:
            self.assertEqual(set(entry), {"output_id", "report"})
            original = mapping["run_ids"][entry["output_id"]]
            source = next(r["path"] for r in self.inputs["reports"] if r["run_id"] == original)
            self.assertEqual((grader / entry["report"]).read_bytes(), (self.root / source).read_bytes())
        for artifact in grader.iterdir():
            for private in (b"r001-", b"standard.md", b"baseline.md"):
                self.assertNotIn(private, artifact.name.encode())
                self.assertNotIn(private, artifact.read_bytes())

    def test_seed_reproduces_order_independent_of_manifest_row_order(self):
        first = self.root / "first"
        second = self.root / "second"
        self.assertEqual(self.prepare(first, "--seed", "4").returncode, 0)
        self.inputs["reports"].reverse()
        self.assertEqual(self.prepare(second, "--seed", "4").returncode, 0)
        first_key = json.loads((first / "coordinator.json").read_bytes())
        second_key = json.loads((second / "coordinator.json").read_bytes())
        self.assertEqual(first_key["run_ids"], second_key["run_ids"])
        self.assertNotEqual(first_key["packet_id"], second_key["packet_id"])

    def test_existing_destination_is_untouched(self):
        destination = self.root / "existing"
        destination.mkdir()
        marker = destination / "user-data"
        marker.write_text("keep", encoding="utf-8")
        self.assertNotEqual(self.prepare(destination).returncode, 0)
        self.assertEqual(list(destination.iterdir()), [marker])
        self.assertEqual(marker.read_text(encoding="utf-8"), "keep")

    def test_invalid_input_leaves_no_packet(self):
        destination = self.root / "invalid"
        self.inputs["reports"][1]["run_id"] = self.inputs["reports"][0]["run_id"]
        self.assertNotEqual(self.prepare(destination).returncode, 0)
        self.assertFalse(destination.exists())
        self.inputs["reports"][1]["run_id"] = "r001-baseline"
        self.inputs["reports"][1]["path"] = "missing.md"
        self.assertNotEqual(self.prepare(destination).returncode, 0)
        self.assertFalse(destination.exists())

    def test_interrupted_write_removes_new_packet(self):
        destination = self.root / "interrupted"
        self.manifest.write_text(json.dumps(self.inputs), encoding="utf-8")
        with patch("benchmarks.blinding.write_json", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                prepare_packet(self.manifest, destination, 23)
        self.assertFalse(destination.exists())
