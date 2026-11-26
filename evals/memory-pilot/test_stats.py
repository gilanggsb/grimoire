#!/usr/bin/env python3
"""Tests for memory-pilot usage parsing and pre-registered statistics."""

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PILOT = Path(__file__).resolve().parent


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


stats = load_module("memory_pilot_stats", PILOT / "stats.py")


class StatisticsTests(unittest.TestCase):
    def test_mcnemar_exact(self):
        self.assertEqual(stats.mcnemar_exact(0, 6), 0.03125)

    def test_wilcoxon_exact(self):
        self.assertEqual(stats.wilcoxon_signed_rank([1, 2, 3, 4, 5, 6]), 0.03125)

    def test_pass_k(self):
        self.assertEqual(stats.pass_k(2, 3, 3), 0.0)
        self.assertEqual(stats.pass_k(3, 3, 3), 1.0)

    def test_holm(self):
        self.assertEqual(stats.holm([0.01, 0.04]), [0.02, 0.04])

    def test_bootstrap_is_deterministic(self):
        values = [0.1, -0.2, 0.3, 0.4]
        self.assertEqual(
            stats.bootstrap_ci(values, 500, 17), stats.bootstrap_ci(values, 500, 17)
        )


class UsageTests(unittest.TestCase):
    def test_fixture(self):
        with tempfile.TemporaryDirectory() as temp:
            run_dir = Path(temp)
            (run_dir / "transcript.jsonl").write_text(
                (PILOT / "testdata" / "transcript.jsonl").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            subprocess.run(
                [sys.executable, str(PILOT / "usage.py"), str(run_dir)], check=True
            )
            usage = json.loads((run_dir / "usage.json").read_text(encoding="utf-8"))
        self.assertEqual(
            usage,
            {
                "input": 20,
                "cache_write": 5,
                "cache_read": 7,
                "output": 9,
                "total_tokens": 41,
                "cost_usd": 0.123,
                "turns": 2,
                "duration_ms": 4567,
                "memory_read": True,
            },
        )


class EndToEndTests(unittest.TestCase):
    def test_stage_a_report(self):
        with tempfile.TemporaryDirectory() as temp:
            results = Path(temp)
            for task_index in range(4):
                task = f"task-{task_index + 1}"
                for arm in ("N", "O"):
                    for seed in range(1, 4):
                        run = results / f"{task}-{arm}-{seed}"
                        run.mkdir()
                        passed = arm == "O" or (task_index < 2 and seed < 3)
                        (run / "grade.json").write_text(
                            json.dumps(
                                {
                                    "fail_to_pass": {"passed": int(passed), "total": 1},
                                    "pass_to_pass": {"passed": 1, "total": 1},
                                    "check": passed,
                                    "pass": passed,
                                    "agent_error": False,
                                }
                            ),
                            encoding="utf-8",
                        )
                        tokens = 80 + task_index if arm == "O" else 120 + task_index
                        (run / "usage.json").write_text(
                            json.dumps(
                                {
                                    "input": tokens - 10,
                                    "cache_write": 2,
                                    "cache_read": 3,
                                    "output": 5,
                                    "total_tokens": tokens,
                                    "cost_usd": tokens / 10000,
                                    "turns": 2,
                                    "duration_ms": 1000,
                                    "memory_read": arm == "O",
                                }
                            ),
                            encoding="utf-8",
                        )
            subprocess.run(
                [
                    sys.executable,
                    str(PILOT / "stats.py"),
                    str(results),
                    "--stage",
                    "A",
                    "--n-boot",
                    "200",
                ],
                check=True,
            )
            report = json.loads((results / "report.json").read_text(encoding="utf-8"))
        self.assertEqual(report["stage"], "A")
        self.assertIn("tasks", report)
        self.assertIn("comparisons", report)
        self.assertIn("O_vs_N", report["comparisons"])
        self.assertIn("gates", report)
        self.assertIn("G1", report["gates"])
        self.assertIn(report["gates"]["G1"]["verdict"], ("PASS", "FAIL"))


if __name__ == "__main__":
    unittest.main()
