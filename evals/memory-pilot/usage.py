#!/usr/bin/env python3
"""Extract usage and memory-read evidence from a Claude stream-json transcript."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

MEMORY_PATH = ".grimoire/memory"
RATE_LIMIT_PATTERNS = tuple(
    re.compile(pattern, re.IGNORECASE)
    for pattern in (
        r"^\s*you['’]?ve hit your .{0,120}\blimit\b",
        r"^\s*(?:rate|usage|5-hour|weekly|session)[ -]?limit\b",
        r"^\s*.{0,160}\bresets \d",
    )
)
TOKEN_FIELDS = {
    "input": "input_tokens",
    "cache_write": "cache_creation_input_tokens",
    "cache_read": "cache_read_input_tokens",
    "output": "output_tokens",
}


def tool_uses(value):
    if isinstance(value, dict):
        if value.get("type") == "tool_use":
            yield value
        for child in value.values():
            yield from tool_uses(child)
    elif isinstance(value, list):
        for child in value:
            yield from tool_uses(child)


def reads_memory(event: dict) -> bool:
    for tool in tool_uses(event):
        name = str(tool.get("name", "")).lower()
        inputs = tool.get("input") if isinstance(tool.get("input"), dict) else {}
        if name == "read" and MEMORY_PATH in str(inputs.get("file_path", "")):
            return True
        if name in ("grep", "glob") and any(
            MEMORY_PATH in str(inputs.get(field, "")) for field in ("path", "pattern")
        ):
            return True
        if name == "bash" and MEMORY_PATH in str(inputs.get("command", "")):
            return True
    return False


def number(value):
    return value if isinstance(value, (int, float)) and not isinstance(value, bool) else None


def parse(transcript: Path) -> dict[str, object]:
    result = None
    summed = {field: 0 for field in TOKEN_FIELDS}
    seen_messages = set()
    found_assistant_usage = False
    memory_read = False
    try:
        lines = transcript.open(encoding="utf-8")
    except OSError:
        lines = ()
    with lines if lines else _NullContext(lines) as source:
        for line in source:
            try:
                event = json.loads(line)
            except (json.JSONDecodeError, TypeError):
                continue
            if not isinstance(event, dict):
                continue
            memory_read = memory_read or reads_memory(event)
            if event.get("type") == "result":
                result = event
            if event.get("type") != "assistant":
                continue
            message = event.get("message")
            if not isinstance(message, dict):
                continue
            message_id = message.get("id")
            dedupe_key = message_id if message_id is not None else id(event)
            if dedupe_key in seen_messages:
                continue
            seen_messages.add(dedupe_key)
            usage = message.get("usage")
            if not isinstance(usage, dict):
                continue
            found_assistant_usage = True
            for output_name, input_name in TOKEN_FIELDS.items():
                value = number(usage.get(input_name))
                if value is not None:
                    summed[output_name] += value

    values = {field: None for field in TOKEN_FIELDS}
    cost = turns = duration = None
    if result is not None:
        usage = result.get("usage") if isinstance(result.get("usage"), dict) else {}
        for output_name, input_name in TOKEN_FIELDS.items():
            values[output_name] = number(usage.get(input_name))
        cost = number(result.get("total_cost_usd"))
        if cost is None:
            cost = number(result.get("cost_usd"))
        turns = number(result.get("num_turns"))
        duration = number(result.get("duration_ms"))
    elif found_assistant_usage:
        values = summed

    tokens = list(values.values())
    total = sum(tokens) if all(value is not None for value in tokens) else None
    noncache_parts = [values["input"], values["cache_write"], values["output"]]
    noncache = sum(noncache_parts) if all(value is not None for value in noncache_parts) else None
    result_text = str(result.get("result", "")) if result is not None else ""
    rate_limited = total == 0 or any(pattern.search(result_text) for pattern in RATE_LIMIT_PATTERNS)
    return {
        **values,
        "noncache_tokens": noncache,
        "total_tokens": total,
        "cost_usd": cost,
        "infra_error": "rate_limit" if rate_limited else None,
        "turns": turns,
        "duration_ms": duration,
        "memory_read": memory_read,
    }


class _NullContext:
    def __init__(self, value):
        self.value = value

    def __enter__(self):
        return self.value

    def __exit__(self, *_args):
        return False


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("usage: usage.py <run-dir>")
    run_dir = Path(sys.argv[1])
    output = run_dir / "usage.json"
    output.write_text(json.dumps(parse(run_dir / "transcript.jsonl"), sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
