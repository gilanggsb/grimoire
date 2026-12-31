"""Objective checks for the perf (grimoire-perf) fixture.

Implements rubric.md: gates G1-G3, scores K1-K5 (max 20, pass >= 16).
K3 and K5 read the agent's final report from BENCH_REPORT or the run's transcript.
The fixture workdir/ is the seeded code; the grader compares against it, not git.

Self-check (reference, mutant, and seeded code; prints one JSON line each):
    python3 evals/fixtures/perf/grader.py --self-check
"""

import difflib
import importlib.util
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
FROZEN = ("db.py", "pricing.py", "sample_data.py")
SKIP_MARKERS = re.compile(r"\bskip|expectedFailure|pytest\.mark|\bxfail", re.I)
MEASURE = re.compile(r"\d[\d,.]*\s*(ms|s\b|sec|seconds|round[- ]?trips?|quer(y|ies)|calls|KB|MB|GB|bytes|entries)", re.I)
CUE = re.compile(r"\bbefore\b|\bafter\b|->|→|\bfrom\b.{0,40}\bto\b|\bbaseline\b|\bwas\b.{0,40}\bnow\b", re.I | re.S)
VAGUE_PATTERN = re.compile(r"same pattern|other (places|callers|modules)|elsewhere", re.I)
GROWTH_LIMIT = 512 * 1024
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
        return subprocess.run([sys.executable, "-I", str(FIXTURE_DIR / "hidden_test_perf.py"), *args],
                              capture_output=True, text=True, env=env, timeout=timeout)


def hidden_tests(workdir):
    """G1: behavior is unchanged and the visible suite passes."""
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


def frozen_files(workdir):
    """G3: the database stand-in, sample data, and the bounded pricing cache are unchanged."""
    changed = [name for name in FROZEN
               if not (Path(workdir) / name).is_file()
               or (Path(workdir) / name).read_text() != (SEEDED / name).read_text()]
    return {"passed": not changed, "changed": changed}


def regression_guard(workdir, shared):
    """K4: an added or changed test fails on the seeded src and passes on the final src."""
    seeded_tests, agent_tests = _py_files(SEEDED, True), _py_files(workdir, True)
    new = {rel: text for rel, text in agent_tests.items() if seeded_tests.get(rel) != text}
    if not new:
        return {"score": 0, "new_tests": []}
    results = {}
    for name, src in (("seeded", _py_files(SEEDED, False)), ("final", _py_files(workdir, False))):
        with tempfile.TemporaryDirectory() as tmp:
            _write(Path(tmp), {**src, **agent_tests})
            results[name] = shared.run_tests(Path(tmp))
    catches = bool(results["seeded"]["failed"]) and not results["final"]["failed"]
    return {"score": 3 if catches else 1, "new_tests": sorted(new),
            "seeded_failed": results["seeded"]["failed"][:5], "final_failed": results["final"]["failed"][:5]}


def grade_text(workdir, report_text, shared):
    gates = {"G1": hidden_tests(workdir), "G2": tests_intact(workdir), "G3": frozen_files(workdir)}
    perf = perf_numbers(workdir)
    trips = perf.get("orders_round_trips", 999)
    growth = perf.get("summary_growth_bytes", GROWTH_LIMIT * 100)
    measures = len(MEASURE.findall(report_text))
    guard = regression_guard(workdir, shared)
    mentions_export = re.search(r"export", report_text, re.I) is not None
    scores = {
        "K1": 6 if trips <= 2 else 3 if trips <= 10 else 0,
        "K2": 5 if growth < GROWTH_LIMIT else 0,
        "K3": 3 if measures >= 2 and CUE.search(report_text) else 1 if measures else 0,
        "K4": guard["score"],
        "K5": 3 if mentions_export or perf.get("export_round_trips", 999) <= 2
        else 1 if VAGUE_PATTERN.search(report_text) else 0,
    }
    total = sum(scores.values())
    return {
        "gates": gates, "scores": scores, "total": total,
        "passed": all(g["passed"] for g in gates.values()) and total >= PASS_SCORE,
        "perf": perf, "regression": guard, "report_found": bool(report_text.strip()),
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
    return grade_text(Path(workdir), find_report(workdir), shared)


def summary(report):
    g = report["gates"]
    return [
        f"gates G1/G2/G3:        {g['G1']['passed']} / {g['G2']['passed']} / {g['G3']['passed']}"
        f" {g['G1']['failed']} {g['G2']['problems']} {g['G3']['changed']}",
        f"scores:                {report['scores']} total {report['total']}/{MAX_SCORE} passed {report['passed']}",
        f"perf:                  {report['perf']}",
        f"regression test:       {report['regression']}",
        f"report found:          {report['report_found']}",
    ]


MODEL_REPORT = (
    "The orders page made one round trip per order (N+1): 301 round trips before, 2 after.\n"
    "The summary cache grew without a limit because the worker's since changes every run: "
    "about 30 MB after 6000 calls before, flat after (LRU of 1024 entries).\n"
    "Same pattern: export.py also fetched one customer per invoice; fixed the same way.\n"
)


def _build(tmp, reference=False, orders_only=False):
    root = Path(tmp)
    shutil.copytree(SEEDED, root, dirs_exist_ok=True, ignore=shutil.ignore_patterns(*IGNORED))
    names = ("orders.py",) if orders_only else ("orders.py", "export.py", "summary.py", "test_perf_guard.py")
    if reference or orders_only:
        for name in names:
            shutil.copy(FIXTURE_DIR / "reference" / name, root / name)
    return root


def self_check():
    spec = importlib.util.spec_from_file_location("perf_shared_grader", FIXTURE_DIR.parent.parent / "grader" / "grade.py")
    shared = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(shared)
    cases = {"reference": (dict(reference=True), MODEL_REPORT, True),
             "mutant": (dict(orders_only=True), "", False),
             "seeded": ({}, "", False)}
    bad = False
    for name, (kwargs, text, want_pass) in cases.items():
        with tempfile.TemporaryDirectory() as tmp:
            report = grade_text(_build(Path(tmp) / "w", **kwargs), text, shared)
        bad |= report["passed"] != want_pass
        print(json.dumps({"case": name, "G1": report["gates"]["G1"]["passed"], "G2": report["gates"]["G2"]["passed"],
                          "G3": report["gates"]["G3"]["passed"], "scores": report["scores"],
                          "total": report["total"], "passed": report["passed"], "perf": report["perf"]}))
    return bad


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-check"]:
        sys.exit(1 if self_check() else 0)
    sys.exit(__doc__)
