"""Import scoped telemetry from one completed Codex exec JSONL capture."""

import argparse
import json
from pathlib import Path
import sys
from typing import BinaryIO

from .results import _count
from .runner import read_json


MAX_EVENT_BYTES = 4 * 1024 * 1024
ITEM_EVENTS = {"item.started", "item.updated", "item.completed"}
TOOL_ITEMS = {"command_execution", "mcp_tool_call", "collab_tool_call", "web_search"}


def item_identifier(value: object) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError("item and worker identifiers must be nonempty strings")
    return value


def iter_events(stream: BinaryIO):
    for line in iter(lambda: stream.readline(MAX_EVENT_BYTES + 1), b""):
        if len(line) > MAX_EVENT_BYTES:
            raise ValueError("event exceeds the supported size")
        if not line.strip():
            continue
        event = read_json(line)
        if not isinstance(event, dict) or not isinstance(event.get("type"), str):
            raise ValueError("expected an event object with a type")
        yield event


def import_events(stream: BinaryIO) -> dict:
    events = iter_events(stream)
    if next(events, {}).get("type") != "thread.started":
        raise ValueError("capture must begin with thread.started")
    if next(events, {}).get("type") != "turn.started":
        raise ValueError("capture must contain one new turn")

    tool_ids = set()
    dispatch_ids = set()
    settled_dispatches = set()
    workers = set()
    usage = None
    for event in events:
        kind = event["type"]
        if usage is not None:
            raise ValueError("capture contains more events after the completed turn")
        if kind == "turn.completed":
            usage = event.get("usage")
            if not isinstance(usage, dict):
                raise ValueError("completed turn must provide a usage object")
            continue
        if kind not in ITEM_EVENTS:
            raise ValueError("capture contains an unsupported or unsuccessful turn event")
        item = event.get("item")
        if not isinstance(item, dict) or not isinstance(item.get("type"), str):
            raise ValueError("expected an item object with a type")
        item_kind = item["type"]
        if item_kind not in TOOL_ITEMS:
            continue
        item_id = item_identifier(item.get("id"))
        tool_ids.add(item_id)
        if item_kind != "collab_tool_call" or item.get("tool") != "spawn_agent":
            continue
        dispatch_ids.add(item_id)
        if kind == "item.completed":
            status = item.get("status")
            if status not in ("completed", "failed"):
                raise ValueError("terminal spawn item has an invalid status")
            settled_dispatches.add(item_id)
            if status == "completed":
                receivers = item.get("receiver_thread_ids")
                if not isinstance(receivers, list) or not receivers:
                    raise ValueError("completed spawn item must include worker identifiers")
                workers.update(item_identifier(worker) for worker in receivers)

    if usage is None:
        raise ValueError("capture ended before turn.completed")
    input_tokens = _count(usage.get("input_tokens"), "input_tokens")
    output_tokens = _count(usage.get("output_tokens"), "output_tokens")
    proxies = {
        "codex_thread_input_tokens": {"value": input_tokens},
        "codex_thread_output_tokens": {"value": output_tokens},
        "codex_thread_tool_items": {"value": len(tool_ids)},
        "codex_thread_spawn_attempts": {"value": len(dispatch_ids)},
        "codex_thread_confirmed_workers": {"value": len(workers)},
    }
    if input_tokens == output_tokens == 0:
        # Codex emits default zeroes if no thread token usage was recorded.
        for name in ("codex_thread_input_tokens", "codex_thread_output_tokens"):
            proxies[name] = {"value": None, "reason": "host_unavailable"}
    if dispatch_ids != settled_dispatches:
        proxies["codex_thread_confirmed_workers"] = {"value": None, "reason": "incomplete"}
    return {"proxies": proxies}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", type=Path, nargs="?", help="local capture file (default: stdin)")
    args = parser.parse_args()
    try:
        if args.capture is None:
            result = import_events(sys.stdin.buffer)
        else:
            with args.capture.open("rb") as stream:
                result = import_events(stream)
    except (OSError, ValueError, RecursionError):
        print("codex telemetry: unreadable capture or unsupported single-turn JSONL", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
