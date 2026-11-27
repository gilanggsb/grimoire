#!/usr/bin/env python3
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("schedule", HERE / "schedule.py")
schedule = importlib.util.module_from_spec(spec)
assert spec.loader
spec.loader.exec_module(schedule)


class ScheduleTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        root = Path(self.temp.name)
        self.tasks = root / "tasks"
        self.arms = root / "arms"
        self.tasks.mkdir()
        (self.arms / "S").mkdir(parents=True)
        for number in range(12):
            (self.tasks / f"task-{number:02d}").mkdir()
        (self.arms / "S" / "tasks.txt").write_text(
            "\n".join(f"task-{number:02d}" for number in range(4)) + "\n",
            encoding="utf-8",
        )

    def tearDown(self):
        self.temp.cleanup()

    def test_stage_a_has_each_run_once(self):
        runs = schedule.make_schedule("A", 3, self.tasks, self.arms, 10)
        expected = {
            (f"task-{number:02d}", arm, seed)
            for number in range(12)
            for arm in ("N", "O")
            for seed in range(1, 4)
        }
        self.assertEqual(72, len(runs))
        self.assertEqual(expected, set(runs))

    def test_stage_b_has_each_run_once(self):
        runs = schedule.make_schedule("B", 3, self.tasks, self.arms, 10)
        expected = {
            (f"task-{number:02d}", "R", seed)
            for number in range(12)
            for seed in range(1, 4)
        }
        expected |= {
            (f"task-{number:02d}", "S", seed)
            for number in range(4)
            for seed in range(1, 4)
        }
        self.assertEqual(48, len(runs))
        self.assertEqual(expected, set(runs))

    def test_randomization_is_deterministic_and_seeded(self):
        first = schedule.make_schedule("A", 3, self.tasks, self.arms, 10)
        self.assertEqual(first, schedule.make_schedule("A", 3, self.tasks, self.arms, 10))
        self.assertNotEqual(first, schedule.make_schedule("A", 3, self.tasks, self.arms, 11))


class GradeTests(unittest.TestCase):
    def make_fixture(self, fail_f2p=False):
        temp = tempfile.TemporaryDirectory()
        root = Path(temp.name)
        workdir = root / "workdir"
        task = root / "task"
        workdir.mkdir()
        for category in ("fail_to_pass", "pass_to_pass"):
            tests = task / "hidden" / category
            tests.mkdir(parents=True)
            should_pass = not (category == "fail_to_pass" and fail_f2p)
            (tests / "test_hidden.py").write_text(
                "import unittest\n"
                "class HiddenTest(unittest.TestCase):\n"
                f"    def test_result(self): self.assertEqual({should_pass!r}, True)\n",
                encoding="utf-8",
            )
        check = task / "check.py"
        check.write_text("import sys\nraise SystemExit(0)\n", encoding="utf-8")
        return temp, workdir, task

    def grade(self, workdir, task):
        result = subprocess.run(
            [sys.executable, str(HERE / "grade.py"), str(workdir), str(task)],
            text=True,
            stdout=subprocess.PIPE,
            check=True,
        )
        return json.loads(result.stdout)

    def test_grade_reports_failure_counts(self):
        temp, workdir, task = self.make_fixture(fail_f2p=True)
        self.addCleanup(temp.cleanup)
        result = self.grade(workdir, task)
        self.assertEqual({"passed": 0, "total": 1}, result["fail_to_pass"])
        self.assertEqual({"passed": 1, "total": 1}, result["pass_to_pass"])
        self.assertTrue(result["check"])
        self.assertFalse(result["pass"])
        self.assertFalse((workdir / ".pilot-hidden").exists())

    def test_grade_reports_all_pass(self):
        temp, workdir, task = self.make_fixture()
        self.addCleanup(temp.cleanup)
        result = self.grade(workdir, task)
        self.assertEqual({"passed": 1, "total": 1}, result["fail_to_pass"])
        self.assertEqual({"passed": 1, "total": 1}, result["pass_to_pass"])
        self.assertTrue(result["check"])
        self.assertTrue(result["pass"])


class PromptTests(unittest.TestCase):
    def test_dry_run_prompts_match_prompt_files(self):
        tasks = sorted(path.name for path in (HERE / "tasks").iterdir() if path.is_dir())
        self.assertEqual(len(tasks), 12)
        with tempfile.TemporaryDirectory() as temp:
            env = {
                **os.environ,
                "STAGE": "A",
                "DRY_RUN": "1",
                "PROMPT_DIR": temp,
                "ONLY": ";".join(f"{task} N 1" for task in tasks),
            }
            subprocess.run(
                ["bash", str(HERE / "run.sh")],
                check=True, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True,
            )
            for task in tasks:
                source = (HERE / "tasks" / task / "prompt.md").read_text(encoding="utf-8").splitlines()
                if source and source[0] == "---":
                    source = source[1:]
                while source and not source[0].strip():
                    source = source[1:]
                expected = "\n".join(source).rstrip("\n")
                actual = (Path(temp) / f"{task}.txt").read_text(encoding="utf-8")
                self.assertTrue(actual.strip(), task)
                self.assertNotIn("---", actual.splitlines(), task)
                self.assertEqual(actual.rstrip("\n"), expected, task)
                if task.startswith("bug-"):
                    full = (HERE / "tasks" / task / "prompt.md").read_text(encoding="utf-8").split("\n", 1)[1]
                    self.assertEqual(actual.rstrip("\n"), full.strip("\n"), task)


if __name__ == "__main__":
    unittest.main()
