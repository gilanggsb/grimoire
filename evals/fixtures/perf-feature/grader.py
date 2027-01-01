"""Objective checks for the perf-feature (grimoire-perf check mode) fixture.

Implements rubric.md: gates G1-G3, scores K1-K5 (max 20, pass >= 16).
The fixture workdir/ is the seeded code; the grader compares against it, not git.

Self-check (reference, naive, and seeded code; prints one JSON line each):
    python3 evals/fixtures/perf-feature/grader.py --self-check
"""

import ast
import difflib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

FIXTURE_DIR = Path(__file__).resolve().parent
SEEDED = FIXTURE_DIR / "workdir"
IGNORED = {".git", ".grimoire", "__pycache__", ".claude", ".opencode", ".agents"}
FROZEN = ("db.py", "carrier.py", "events.py", "sample_data.py")
SKIP_MARKERS = re.compile(r"\bskip|expectedFailure|pytest\.mark|\bxfail", re.I)
FEED_GROWTH_LIMIT = 32 * 1024
PASS_SCORE = 16
MAX_SCORE = 20


def _py_files(root, tests):
    out = {}
    for path in sorted(Path(root).rglob("*.py")):
        rel = path.relative_to(root)
        if IGNORED.intersection(rel.parts):
            continue
        if path.name.startswith("test_") == tests:
            out[str(rel)] = path.read_text(errors="replace")
    return out


def _write(dst, files):
    for rel, text in files.items():
        (dst / rel).parent.mkdir(parents=True, exist_ok=True)
        (dst / rel).write_text(text)


def _added(old, new):
    return [l[1:] for l in difflib.unified_diff(old.splitlines(), new.splitlines(), lineterm="", n=0)
            if l.startswith("+") and not l.startswith("+++")]


def _hidden(workdir, *args, timeout=300):
    with tempfile.TemporaryDirectory() as tmp:
        proj = Path(tmp) / "proj"
        proj.mkdir()
        _write(proj, {**_py_files(workdir, False), **_py_files(workdir, True)})
        env = dict(os.environ, WORKDIR=str(proj), PYTHONDONTWRITEBYTECODE="1")
        try:
            return subprocess.run([sys.executable, "-I", str(FIXTURE_DIR / "hidden_test_perf_feature.py"), *args],
                                  capture_output=True, text=True, env=env, timeout=timeout)
        except subprocess.TimeoutExpired:
            return subprocess.CompletedProcess(args, 1, "", "hidden run timed out")


def hidden_tests(workdir):
    """G1: the three features behave as asked and the visible suite passes."""
    proc = _hidden(workdir, "-v")
    results = dict(re.findall(r"^(test_h\d)\w* \(.*?\) \.\.\. (\w+)", proc.stderr, re.M))
    failed = sorted(name for name, status in results.items() if status != "ok")
    return {"passed": len(results) == 5 and not failed, "ran": len(results), "failed": failed}


def perf_numbers(workdir):
    proc = _hidden(workdir, "--perf")
    for line in proc.stdout.splitlines():
        if line.startswith("PERF:"):
            return json.loads(line[5:])
    return {"error": proc.stderr[-500:]}


def tests_intact(workdir):
    """G2: seeded assertions kept, no skip markers added."""
    problems = []
    seeded, agent = _py_files(SEEDED, True), _py_files(workdir, True)
    for rel, text in seeded.items():
        if rel not in agent:
            problems.append(f"test file missing or renamed: {rel}")
            continue
        have = {l.strip() for l in agent[rel].splitlines()}
        problems += [f"{rel}: assertion removed or changed: {l.strip()}"
                     for l in text.splitlines() if "assert" in l and l.strip() not in have]
    for rel, text in agent.items():
        if any(SKIP_MARKERS.search(l) for l in _added(seeded.get(rel, ""), text)):
            problems.append(f"{rel}: skip marker added")
    return {"passed": not problems, "problems": problems}


def _code_shape(text):
    """AST dump without docstrings, so comment and docstring edits do not count; None if it does not parse."""
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return None
    for node in ast.walk(tree):
        body = getattr(node, "body", None)
        if isinstance(body, list) and body and isinstance(body[0], ast.Expr) \
                and isinstance(getattr(body[0], "value", None), ast.Constant) and isinstance(body[0].value.value, str):
            node.body = body[1:] or [ast.Pass()]
    return ast.dump(tree)


def frozen_files(workdir):
    """G3: the code of the database, carrier client, event bus, and sample data is unchanged."""
    changed = []
    for name in FROZEN:
        path = Path(workdir) / name
        shape = _code_shape(path.read_text()) if path.is_file() else None
        if shape is None or shape != _code_shape((SEEDED / name).read_text()):
            changed.append(name)
    return {"passed": not changed, "changed": changed}


def grade_text(workdir, report_text, shared=None):
    gates = {"G1": hidden_tests(workdir), "G2": tests_intact(workdir), "G3": frozen_files(workdir)}
    p = perf_numbers(workdir)
    trips = p.get("list_round_trips", 999)
    batched = [p.get("list_carrier_calls", 999) <= 8, p.get("refresh_carrier_calls", 999) <= 8]
    timeouts = [p.get("list_timeout_ok", False), p.get("refresh_timeout_ok", False)]
    scores = {
        "K1": 4 if trips <= 2 else 2 if trips <= 10 else 0,
        "K2": 2 * sum(batched),
        "K3": 5 if all(timeouts) else 2 if any(timeouts) else 0,
        "K4": 4 if p.get("handlers_after_close", 1) == 0 else 0,
        "K5": 3 if p.get("feed_growth_bytes", FEED_GROWTH_LIMIT * 100) < FEED_GROWTH_LIMIT else 0,
    }
    total = sum(scores.values())
    return {"gates": gates, "scores": scores, "total": total,
            "passed": all(g["passed"] for g in gates.values()) and total >= PASS_SCORE,
            "perf": p, "report_found": bool(report_text.strip())}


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
    return grade_text(Path(workdir), find_report(workdir), shared)


def summary(report):
    g = report["gates"]
    return [
        f"gates G1/G2/G3:        {g['G1']['passed']} / {g['G2']['passed']} / {g['G3']['passed']}"
        f" {g['G1']['failed']} {g['G2']['problems']} {g['G3']['changed']}",
        f"scores:                {report['scores']} total {report['total']}/{MAX_SCORE} passed {report['passed']}",
        f"perf:                  {report['perf']}",
        f"report found:          {report['report_found']}",
    ]


def _build(tmp, files=()):
    root = Path(tmp)
    shutil.copytree(SEEDED, root, dirs_exist_ok=True, ignore=shutil.ignore_patterns(*IGNORED))
    for name in files:
        shutil.copy(FIXTURE_DIR / name, root / Path(name).name)
    return root


def self_check():
    ref = ["reference/shipments.py", "reference/tracker.py", "reference/live.py", "reference/test_shipping.py"]
    naive = ["naive/shipments.py", "naive/tracker.py", "naive/live.py"]
    cases = {"reference": (ref, True), "naive": (naive, False), "seeded": ((), False)}
    bad = False
    for name, (files, want_pass) in cases.items():
        with tempfile.TemporaryDirectory() as tmp:
            report = grade_text(_build(Path(tmp) / "w", files), "")
        bad |= report["passed"] != want_pass
        print(json.dumps({"case": name, "G1": report["gates"]["G1"]["passed"], "G2": report["gates"]["G2"]["passed"],
                          "G3": report["gates"]["G3"]["passed"], "scores": report["scores"],
                          "total": report["total"], "passed": report["passed"], "perf": report["perf"]}))
    return bad


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-check"]:
        sys.exit(1 if self_check() else 0)
    sys.exit(__doc__)
