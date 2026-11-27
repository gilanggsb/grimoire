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
                "noncache_tokens": 34,
                "total_tokens": 41,
                "cost_usd": 0.123,
                "turns": 2,
                "duration_ms": 4567,
                "memory_read": True,
                "infra_error": None,
            },
        )

    def test_rate_limit_fixture(self):
        with tempfile.TemporaryDirectory() as temp:
            run_dir = Path(temp)
            (run_dir / "transcript.jsonl").write_text(
                (PILOT / "testdata" / "rate-limit.jsonl").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            subprocess.run([sys.executable, str(PILOT / "usage.py"), str(run_dir)], check=True)
            usage = json.loads((run_dir / "usage.json").read_text(encoding="utf-8"))
        self.assertEqual(usage["infra_error"], "rate_limit")
        self.assertEqual(usage["total_tokens"], 0)

    def test_normal_summary_containing_limit_is_not_rate_limited(self):
        event = {
            "type": "result",
            "result": "Done. I added a check so the file stays within the 80 character limit.",
            "usage": {
                "input_tokens": 10,
                "cache_creation_input_tokens": 0,
                "cache_read_input_tokens": 0,
                "output_tokens": 5,
            },
        }
        with tempfile.TemporaryDirectory() as temp:
            transcript = Path(temp) / "transcript.jsonl"
            transcript.write_text(json.dumps(event) + "\n", encoding="utf-8")
            usage = load_module("memory_pilot_usage_normal", PILOT / "usage.py").parse(transcript)
        self.assertIsNone(usage["infra_error"])


class NoncacheTests(unittest.TestCase):
    def test_fallback_and_nulls(self):
        self.assertEqual(stats.noncache_tokens({"input": 1, "cache_write": 2, "output": 3}), 6)
        self.assertEqual(stats.noncache_tokens({"noncache_tokens": 9, "input": 1, "cache_write": 2, "output": 3}), 9)
        self.assertIsNone(stats.noncache_tokens({"input": 1, "cache_write": None, "output": 3}))
        self.assertIsNone(stats.noncache_tokens({"input": 1, "output": 3}))

    def test_p2_and_gate_use_noncache_not_total(self):
        with tempfile.TemporaryDirectory() as temp:
            results = Path(temp)
            for index in range(4):
                for arm, noncache, total in (("N", 100, 100), ("O", 50, 1000)):
                    run = results / f"task-{index}-{arm}-1"
                    run.mkdir()
                    (run / "grade.json").write_text(json.dumps({"pass": True}), encoding="utf-8")
                    usage = {"input": noncache - 10, "cache_write": 4, "output": 6,
                             "cache_read": total, "total_tokens": total, "cost_usd": 1.0}
                    if index % 2:
                        usage["noncache_tokens"] = noncache  # new-style; others use the fallback
                    (run / "usage.json").write_text(json.dumps(usage), encoding="utf-8")
            run_stats(results, "A")
            report = json.loads((results / "report.json").read_text(encoding="utf-8"))
        cost = report["comparisons"]["O_vs_N"]["cost"]
        self.assertAlmostEqual(cost["noncache_tokens"]["mean_log_ratio"], -0.6931, places=3)
        self.assertGreater(cost["total_tokens"]["mean_log_ratio"], 2)
        self.assertIn("tokens", report["gates"]["G1"]["passed_metrics"])
        self.assertEqual(report["tasks"]["task-0"]["N"]["median_noncache_tokens"], 100)


class EndToEndTests(unittest.TestCase):
    def test_infra_failure_is_missing_and_fails_g0(self):
        with tempfile.TemporaryDirectory() as temp:
            results = Path(temp)
            for arm in ("N", "O"):
                for seed in range(1, 4):
                    write_run(results, "task-1", arm, seed, True, 100)
            failed = results / "task-1-O-2"
            usage = json.loads((failed / "usage.json").read_text(encoding="utf-8"))
            usage["infra_error"] = "rate_limit"
            (failed / "usage.json").write_text(json.dumps(usage), encoding="utf-8")
            run_stats(results, "A")
            report = json.loads((results / "report.json").read_text(encoding="utf-8"))
        self.assertEqual(report["missing_runs"], ["task-1-O-2"])
        self.assertEqual(report["gates"]["G0"]["verdict"], "FAIL")
        self.assertEqual(report["tasks"]["task-1"]["O"]["seeds"], 2)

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


def write_run(root: Path, task: str, arm: str, seed: int, passed: bool, tokens: int) -> None:
    run = root / f"{task}-{arm}-{seed}"
    run.mkdir()
    (run / "grade.json").write_text(
        json.dumps({"pass": passed, "agent_error": False}), encoding="utf-8"
    )
    (run / "usage.json").write_text(
        json.dumps({"noncache_tokens": tokens, "total_tokens": tokens * 5, "cost_usd": tokens / 10000, "memory_read": arm != "N"}),
        encoding="utf-8",
    )


def run_stats(results: Path, stage: str, *extra: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(PILOT / "stats.py"), str(results), "--stage", stage, "--n-boot", "200", *extra],
        check=True, capture_output=True, text=True,
    )


class StageBTests(unittest.TestCase):
    def make_dirs(self, temp: Path, stray_n: bool):
        baseline = temp / "stage-a"
        current = temp / "stage-b"
        baseline.mkdir()
        current.mkdir()
        for index in range(4):
            task = f"task-{index + 1}"
            for seed in range(1, 4):
                write_run(baseline, task, "N", seed, index < 1, 120)
                write_run(baseline, task, "O", seed, True, 80)
                write_run(current, task, "R", seed, True, 90)
                write_run(current, task, "S", seed, True, 100)
                if stray_n:
                    write_run(current, task, "N", seed, True, 1)
        run_stats(baseline, "A")
        return baseline, current

    def test_stage_b_g2_verdict(self):
        with tempfile.TemporaryDirectory() as temp:
            baseline, current = self.make_dirs(Path(temp), stray_n=False)
            run_stats(current, "B", "--baseline-dir", str(baseline))
            report = json.loads((current / "report.json").read_text(encoding="utf-8"))
        self.assertEqual(report["stage"], "B")
        self.assertEqual(set(report["comparisons"]), {"R_vs_N", "S_vs_N"})
        self.assertIn(report["gates"]["G2"]["verdict"], ("PASS", "FAIL"))
        self.assertEqual(report["comparisons"]["R_vs_N"]["n_tasks"], 4)

    def test_stage_b_ignores_current_n_runs(self):
        with tempfile.TemporaryDirectory() as temp:
            baseline, current = self.make_dirs(Path(temp), stray_n=True)
            result = run_stats(current, "B", "--baseline-dir", str(baseline))
            report = json.loads((current / "report.json").read_text(encoding="utf-8"))
        self.assertIn("warning: ignoring", result.stderr)
        for task in report["tasks"].values():
            self.assertEqual(task["N"]["median_noncache_tokens"], 120)
        self.assertEqual(report["tasks"]["task-2"]["N"]["passes"], 0)


if __name__ == "__main__":
    unittest.main()
