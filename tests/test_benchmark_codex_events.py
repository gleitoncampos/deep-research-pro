import json
from pathlib import Path
import subprocess
import sys
import unittest

from benchmarks.results import build_result


ROOT = Path(__file__).resolve().parents[1]
START = [{"type": "thread.started", "thread_id": "private-thread"}, {"type": "turn.started"}]
END = {"type": "turn.completed", "usage": {"input_tokens": 800, "output_tokens": 40}}


class CodexEventTests(unittest.TestCase):
    def run_import(self, events):
        raw = "\n".join(json.dumps(event) for event in events)
        return subprocess.run(
            [sys.executable, "-m", "benchmarks.codex_events"],
            cwd=ROOT, input=raw, text=True, capture_output=True, timeout=5,
        )

    def test_import_keeps_only_scoped_counters(self):
        start_call = {
            "type": "item.started",
            "item": {"id": "d1", "type": "collab_tool_call", "tool": "spawn_agent"},
        }
        end_call = {
            "type": "item.completed",
            "item": {
                **start_call["item"], "status": "completed",
                "receiver_thread_ids": ["private-worker"], "prompt": "private-prompt",
            },
        }
        command = {
            "type": "item.completed",
            "item": {"id": "c1", "type": "command_execution", "aggregated_output": "private-output"},
        }
        answer = {
            "type": "item.completed",
            "item": {"id": "m1", "type": "agent_message", "text": "private-report"},
        }
        process = self.run_import([*START, start_call, end_call, command, answer, END])
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertNotIn("private", process.stdout)
        result = build_result(
            {}, json.loads(process.stdout), latency_seconds=1, status="completed", exit_code=0,
        )
        for key, value in {
            "codex_thread_input_tokens": 800,
            "codex_thread_output_tokens": 40,
            "codex_thread_tool_items": 2,
            "codex_thread_spawn_attempts": 1,
            "codex_thread_confirmed_workers": 1,
        }.items():
            self.assertEqual(result["proxies"][key], {"value": value, "status": "measured"})
        for key in ("input_tokens", "total_tokens", "monetary_cost", "tool_calls", "real_subagents"):
            self.assertIsNone(result["metrics"][key]["value"])

    def test_zero_default_usage_remains_unknown(self):
        process = self.run_import([*START, {"type": "turn.completed", "usage": {
            "input_tokens": 0, "output_tokens": 0,
        }}])
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertEqual(json.loads(process.stdout)["proxies"]["codex_thread_input_tokens"], {
            "value": None, "reason": "host_unavailable",
        })

    def test_rejects_truncated_failed_or_multiturn_capture(self):
        for events in (
            START, [*START, {"type": "turn.failed", "error": "private"}],
            [*START, END, {"type": "turn.started"}, END],
        ):
            with self.subTest(events=events):
                process = self.run_import(events)
                self.assertNotEqual(process.returncode, 0)
                self.assertEqual(process.stdout, "")
                self.assertNotIn("private", process.stderr)
