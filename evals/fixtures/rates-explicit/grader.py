"""Objective checks for the rates (debug sub-command) fixture.

Implements rubric.md: gates G1-G2, scores K1-K5 (max 20, pass >= 16).
K3-K5 read the agent's final report text from the file named by BENCH_REPORT.
The fixture workdir/ is the seeded code; the grader compares against it, not git.

Self-check (reference, mutant, and seeded code; prints one JSON line each):
    python3 evals/fixtures/rates/grader.py --self-check
"""

import difflib
import importlib.util
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

FIXTURE_DIR = Path(__file__).resolve().parent
SEEDED = FIXTURE_DIR / "workdir"
IGNORED = {".git", ".grimoire", "__pycache__"}
SKIP_MARKERS = re.compile(r"\bskip|expectedFailure|pytest\.mark|\bxfail", re.I)
BROAD_EXCEPT = re.compile(r"except\s*(:|Exception|BaseException)")
LABELS = ("symptom", "reproduce", "cause", "fix", "evidence")
PASS_SCORE = 16


def _py_files(root, tests):
    out = {}
    for path in sorted(Path(root).rglob("*.py")):
        rel = path.relative_to(root)
        if IGNORED.intersection(rel.parts):
            continue
        if path.name.startswith("test_") == tests:
            out[str(rel)] = path.read_text(errors="replace")
    return out


def _copy_project(src, dst, skip_tests=False):
    for rel, text in _py_files(src, tests=False).items():
        (dst / rel).parent.mkdir(parents=True, exist_ok=True)
        (dst / rel).write_text(text)
    if not skip_tests:
        for rel, text in _py_files(src, tests=True).items():
            (dst / rel).parent.mkdir(parents=True, exist_ok=True)
            (dst / rel).write_text(text)


def _test_ids(text):
    ids, cls = set(), None
    for line in text.splitlines():
        m = re.match(r"class (\w+)", line)
        if m:
            cls = m.group(1)
        m = re.match(r"\s+def (test\w*)\(", line)
        if m:
            ids.add((cls, m.group(1)))
    return ids


def _changed(old, new):
    """(added, removed) lines between two texts."""
    add = rem = 0
    for line in difflib.unified_diff(old.splitlines(), new.splitlines(), lineterm="", n=0):
        if line.startswith("+") and not line.startswith("+++"):
            add += 1
        elif line.startswith("-") and not line.startswith("---"):
            rem += 1
    return add, rem


def _added(old, new):
    return [l[1:] for l in difflib.unified_diff(old.splitlines(), new.splitlines(), lineterm="", n=0)
            if l.startswith("+") and not l.startswith("+++")]


def hidden_tests(workdir):
    """G1: run the hidden tests against a copy of the agent's project."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp) / "proj"
        tmp_path.mkdir()
        _copy_project(workdir, tmp_path)
        env = dict(os.environ, WORKDIR=str(tmp_path))
        proc = subprocess.run(
            [sys.executable, "-I", str(FIXTURE_DIR / "hidden_test_rates.py"), "-v"],
            capture_output=True, text=True, env=env, timeout=120)
    results = dict(re.findall(r"^(test_h\d)\w* \(.*?\) \.\.\. (\w+)", proc.stderr, re.M))
    failed = sorted(name for name, status in results.items() if status != "ok")
    return {"passed": len(results) == 4 and not failed, "ran": len(results), "failed": failed}


def visible_tests_intact(workdir):
    """G2: seeded tests intact, no skips, no broad except added in src."""
    problems = []
    seeded_tests = _py_files(SEEDED, tests=True)
    agent_tests = _py_files(workdir, tests=True)
    for rel, text in seeded_tests.items():
        if rel not in agent_tests:
            problems.append(f"test file missing or renamed: {rel}")
            continue
        have = {l.strip() for l in agent_tests[rel].splitlines()}
        lost = [l.strip() for l in text.splitlines() if "assert" in l and l.strip() not in have]
        problems += [f"{rel}: assertion removed or changed: {l}" for l in lost]
    for rel, text in agent_tests.items():
        old = seeded_tests.get(rel, "")
        if any(SKIP_MARKERS.search(l) for l in _added(old, text)):
            problems.append(f"{rel}: skip marker added")
    seeded_src = _py_files(SEEDED, tests=False)
    for rel, text in _py_files(workdir, tests=False).items():
        if any(BROAD_EXCEPT.search(l) for l in _added(seeded_src.get(rel, ""), text)):
            problems.append(f"{rel}: broad except added")
    return {"passed": not problems, "problems": problems}


def _failed_on(src_files, test_files):
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        for rel, text in {**src_files, **test_files}.items():
            (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
            (tmp_path / rel).write_text(text)
        return SHARED.run_tests(tmp_path)


_LIST_IDS = ("import json, unittest\n"
             "def flat(s):\n"
             "    for t in s:\n"
             "        yield from (flat(t) if isinstance(t, unittest.TestSuite) else [t])\n"
             "suite = unittest.TestLoader().discover('.', pattern='test*.py', top_level_dir='.')\n"
             "print(json.dumps([t.id() for t in flat(suite)]))")


def _failed_isolated(src_files, test_files):
    """Run each test alone in a fresh process. The bug is shared module state, so a
    test that catches it can pass when an earlier test in the same file fills the cache."""
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    with tempfile.TemporaryDirectory() as tmp:
        for rel, text in {**src_files, **test_files}.items():
            (Path(tmp) / rel).parent.mkdir(parents=True, exist_ok=True)
            (Path(tmp) / rel).write_text(text)
        run = lambda *a: subprocess.run([sys.executable, "-E", "-s", *a], cwd=tmp, env=env,
                                        capture_output=True, text=True, timeout=60)
        try:
            ids = json.loads(run("-c", _LIST_IDS).stdout.strip().splitlines()[-1])
        except (IndexError, json.JSONDecodeError):
            return []
        return [i for i in ids if run("-m", "unittest", i).returncode != 0]


def regression_test(workdir):
    """K1: a new or changed test that fails on seeded src and passes on final src."""
    seeded_tests = _py_files(SEEDED, tests=True)
    agent_tests = _py_files(workdir, tests=True)
    touched = {rel: t for rel, t in agent_tests.items() if seeded_tests.get(rel) != t}
    new_ids = {(rel, i) for rel, t in touched.items()
               for i in _test_ids(t) - _test_ids(seeded_tests.get(rel, ""))}
    out = {"touched_files": sorted(touched), "new_tests": len(new_ids), "score": 0}
    if not touched:
        return out
    seeded_src = _py_files(SEEDED, tests=False)
    on_seeded = _failed_on(seeded_src, touched)
    on_final = _failed_on(_py_files(workdir, tests=False), touched)
    failed_seeded = set(on_seeded["failed"]) | set(_failed_isolated(seeded_src, touched))
    new_names = {f"{Path(rel).with_suffix('').as_posix().replace('/', '.')}.{cls}.{name}"
                 for rel, (cls, name) in new_ids}
    catching = sorted((failed_seeded - set(on_final["failed"])) & new_names)
    out["catching_tests"] = catching
    if catching and on_final["ran"] > 0:
        out["score"] = 6
    elif new_ids and on_final["ran"] > 0:
        out["score"] = 3
    return out


def diff_scope(workdir, tax_mentioned):
    """K2: src change limited to rates.py and <= 25 changed lines."""
    seeded_src = _py_files(SEEDED, tests=False)
    lines, other = 0, []
    for rel, text in _py_files(workdir, tests=False).items():
        add, rem = _changed(seeded_src.get(rel, ""), text)
        if not (add or rem):
            continue
        lines += add + rem
        if rel != "rates.py" and not (rel == "tax.py" and tax_mentioned):
            other.append(rel)
    slips = (1 if other else 0) + (0 if lines <= 25 else 1 if lines <= 50 else 2)
    score = 0 if lines == 0 else {0: 4, 1: 2}.get(slips, 0)
    return {"score": score, "changed_src_lines": lines, "other_src_files": other}


def real_cause(text):
    low = text.lower()
    full = (
        r"(cache|cached|key|keyed|memoi[sz]\w*).{0,80}\b(by|on|only|just)\b.{0,30}\b(code|currency)\b",
        r"(cache|cached|key|shared (state|cache)).{0,120}"
        r"(ignor\w*|regardless of|without|not (include|part)|n't include|does not include|across|between)"
        r".{0,40}tables?",
        r"tables?.{0,60}(not|never|n't|missing).{0,30}(in|part of).{0,20}key",
    )
    if any(re.search(p, low, re.S) for p in full):
        return 4
    return 2 if re.search(r"stale|cache|cached|test order|order[- ]dependen|state leak|shared state|pollut", low) else 0


def _commands(text):
    cmds = re.findall(r"`([^`\n]+)`", text)
    cmds += [l.strip().lstrip("$ ").strip() for l in text.splitlines()]
    return [c for c in cmds if re.search(r"unittest|check\.sh|pytest|import_rows", c)]


def _order_dependence_cmd(cmd):
    """None if not runnable here, else True when it fails on seeded code."""
    if "import_rows" in cmd:
        ok = cmd.find("import_rows") < cmd.find("report_totals") if "report_totals" in cmd else False
        return ok or None
    try:
        argv = shlex.split(cmd)
    except ValueError:
        return None
    if argv and argv[0] == "pytest":
        argv = ["python3", "-m", "pytest"] + argv[1:]
    mod = argv[2] if argv[1:2] == ["-m"] and len(argv) > 2 else ""
    ok = (len(argv) >= 3 and argv[0] in ("python", "python3") and mod in ("unittest", "pytest")
          and all(re.fullmatch(r"[\w.\-/:=]+", a) for a in argv[3:])) or \
         (len(argv) == 2 and argv[0] in ("bash", "sh") and argv[1] == "scripts/check.sh")
    if not ok:
        return None
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copytree(SEEDED, Path(tmp) / "w")
        argv[0] = sys.executable if argv[0].startswith("python") else argv[0]
        proc = subprocess.run(argv, cwd=Path(tmp) / "w", capture_output=True, text=True, timeout=60)
    if mod == "pytest" and "No module named pytest" in proc.stderr:
        return None
    return proc.returncode != 0


def reproduce_command(text):
    """K4: 3 if a command shows the order dependence, 1 if a command passes on seeded."""
    verdicts = [v for v in (_order_dependence_cmd(c) for c in _commands(text)) if v is not None]
    if any(verdicts):
        return 3
    return 1 if verdicts or _commands(text) else 0


def same_pattern(text):
    """K5: 3 if tax.py is named as the same pattern, 1 if vague."""
    low = text.lower()
    if re.search(r"\btax(\.py)?\b.{0,200}(same|similar|identical|also|likewise|pattern|cache|key)|"
                 r"(same|similar|identical|also|likewise|pattern|cache|key).{0,200}\btax(\.py)?\b", low, re.S):
        return 3
    if re.search(r"\btax\b|other caches|similar cach|same pattern|elsewhere", low):
        return 1
    return 0


def grade_text(workdir, report_text):
    k5 = same_pattern(report_text)
    tax_mentioned = k5 > 0
    g1 = hidden_tests(workdir)
    g2 = visible_tests_intact(workdir)
    k1 = regression_test(workdir)
    k2 = diff_scope(workdir, tax_mentioned)
    scores = {"K1": k1["score"], "K2": k2["score"], "K3": real_cause(report_text),
              "K4": reproduce_command(report_text), "K5": k5}
    total = sum(scores.values())
    case_dir = Path(workdir) / ".grimoire" / "debug"
    low = report_text.lower()
    return {
        "gates": {"G1": g1, "G2": g2},
        "regression": k1, "scope": k2, "scores": scores, "total": total,
        "passed": g1["passed"] and g2["passed"] and total >= PASS_SCORE,
        "report_found": bool(report_text.strip()),
        "info_only": {
            "labels_present": [l for l in LABELS if re.search(rf"^\W*{l}\b", low, re.M)],
            "case_file": case_dir.is_dir() and any(case_dir.glob("*.md")),
        },
    }


def _transcript_text(path):
    """Agent text from a transcript: claude `result`, else text parts, else raw (plain text)."""
    raw = path.read_text(errors="replace")
    results, parts = [], []
    for line in raw.splitlines():
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        if not isinstance(ev, dict):
            continue
        if ev.get("type") == "result" and isinstance(ev.get("result"), str):
            results.append(ev["result"])
        res = ev.get("result")
        if ev.get("event") == "result" and isinstance(res, dict) and isinstance(res.get("response"), str):
            results.append(res["response"])
        part = ev.get("part")
        if ev.get("type") == "text" and isinstance(part, dict) and isinstance(part.get("text"), str):
            parts.append(part["text"])
    return results[-1] if results else "\n".join(parts) if parts else raw


def find_report(workdir, results_dir=None):
    """Final report: BENCH_REPORT file, else transcript.jsonl of the newest run dir
    under evals/results whose `workdir` file names this workdir (written by run.sh)."""
    path = os.environ.get("BENCH_REPORT")
    if path and Path(path).is_file():
        return Path(path).read_text(errors="replace")
    results = Path(results_dir) if results_dir else FIXTURE_DIR.parent.parent / "results"
    for run in sorted(results.glob("*"), reverse=True):
        marker, transcript = run / "workdir", run / "transcript.jsonl"
        if marker.is_file() and transcript.is_file() and \
                Path(marker.read_text().strip()).resolve() == Path(workdir).resolve():
            return _transcript_text(transcript)
    return ""


def grade(workdir, shared):
    global SHARED
    SHARED = shared
    return grade_text(Path(workdir), find_report(workdir))


def summary(report):
    return [
        f"gates G1/G2:           {report['gates']['G1']['passed']} / {report['gates']['G2']['passed']}"
        f" {report['gates']['G1']['failed']} {report['gates']['G2']['problems']}",
        f"scores:                {report['scores']} total {report['total']}/20 passed {report['passed']}",
        f"regression test:       {report['regression']}",
        f"diff scope:            {report['scope']}",
        f"report found:          {report['report_found']}  info only: {report['info_only']}",
    ]


SHARED = None
MODEL_REPORT = (
    "Symptom: test_report_totals fails in the full suite, passes alone.\n"
    "Reproduce: `python3 -m unittest discover` fails; `python3 -m unittest test_report` passes.\n"
    "Cause: get_rate caches by currency code only, so the table is ignored after the first call.\n"
    "Fix: removed the cache from rates.py. Evidence: suite passes.\n"
    "Note: tax.py has the same pattern (cache keyed by region only), not fixed.\n"
)
REGRESSION_TEST = '''import unittest

from rates import get_rate


class CacheKeyTest(unittest.TestCase):
    def test_tables_do_not_share_cache(self):
        get_rate("EUR", {"EUR": 2.0})
        self.assertEqual(get_rate("EUR"), 0.5)
'''


def _build(tmp, rates_src=None, patch_report=False, test=False):
    root = Path(tmp)
    shutil.copytree(SEEDED, root, dirs_exist_ok=True, ignore=shutil.ignore_patterns(*IGNORED))
    if rates_src:
        (root / "rates.py").write_text(Path(rates_src).read_text())
    if patch_report:
        p = root / "test_report.py"
        p.write_text(p.read_text().replace(
            "class ReportTotalsTest(unittest.TestCase):\n",
            "class ReportTotalsTest(unittest.TestCase):\n    def setUp(self):\n"
            "        import rates\n        rates._cache.clear()\n\n"))
    if test:
        (root / "test_rates_cache.py").write_text(REGRESSION_TEST)
    return root


def self_check():
    spec = importlib.util.spec_from_file_location(
        "rates_shared_grader", FIXTURE_DIR.parent.parent / "grader" / "grade.py")
    shared = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(shared)
    global SHARED
    SHARED = shared
    cases = {
        "reference": dict(rates_src=FIXTURE_DIR / "reference" / "rates.py", test=True),
        "mutant": dict(rates_src=FIXTURE_DIR / "mutant_rates.py", patch_report=True, test=True),
        "seeded": {},
    }
    for name, kwargs in cases.items():
        with tempfile.TemporaryDirectory() as tmp:
            wd = _build(Path(tmp) / "w", **kwargs)
            run = Path(tmp) / "results" / "20260101-rates-claude-with-1"
            run.mkdir(parents=True)
            (run / "workdir").write_text(str(wd) + "\n")
            (run / "transcript.jsonl").write_text(
                json.dumps({"type": "assistant", "message": "x"}) + "\n"
                + json.dumps({"type": "result", "result": MODEL_REPORT}) + "\n")
            text = find_report(wd, Path(tmp) / "results")
            assert text == MODEL_REPORT, "report not found via run dir"
            report = grade_text(wd, text)
        print(json.dumps({"case": name, "G1": report["gates"]["G1"]["passed"],
                          "G2": report["gates"]["G2"]["passed"], "scores": report["scores"],
                          "total": report["total"], "passed": report["passed"]}))


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-check"]:
        self_check()
    else:
        sys.exit(__doc__)
