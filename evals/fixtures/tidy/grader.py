"""Objective checks for the tidy (grimoire-refactor skill) fixture.

Implements rubric.md: gates G1-G4, scores K1-K5 (max 20, pass >= 16).
K5 reads the agent's final report (BENCH_REPORT file, else the run's transcript).
The fixture workdir/ is the seeded code; the grader compares against it, not git.

Self-check (prints one JSON line per synthetic case):
    python3 evals/fixtures/tidy/grader.py --self-check
"""

import ast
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
MUTANTS = sorted((FIXTURE_DIR / "mutants").glob("m*.py"))
# Tool caches (mypy, ruff, pytest) carry their own "*" .gitignore; they are not source or config.
IGNORED = {".git", ".grimoire", "__pycache__", ".claude", ".opencode", ".agents",
           ".mypy_cache", ".ruff_cache", ".pytest_cache"}
# Real skip constructs only: the seeded log line "skip <name> no price" is not one.
SKIP_MARKERS = re.compile(r"(@|\.)skip(If|Unless|Test)?\b|expectedFailure|pytest\.mark\.(skip|xfail)|\bxfail\b|\bSkipTest\b")
BROAD_EXCEPT = re.compile(r"except\s*(:|Exception|BaseException)")
SURFACE = ("CURRENCIES", "TAX_RATE", "format_money", "format_plain", "build_invoice")
HIDDEN_COUNT = 8
MAX_NESTING, MAX_FUNC_LINES = 3, 40
PASS_SCORE = 16


def _files(root):
    out = {}
    for path in sorted(Path(root).rglob("*")):
        rel = path.relative_to(root)
        if path.is_file() and not IGNORED.intersection(rel.parts) and not path.name.endswith(".pyc"):
            out[str(rel)] = path.read_text(errors="replace")
    return out


def _is_test(rel):
    return Path(rel).name.startswith("test_") or "tests" in Path(rel).parts


def _py(root, tests):
    return {r: t for r, t in _files(root).items() if r.endswith(".py") and _is_test(r) == tests}


def _write(root, files):
    for rel, text in files.items():
        (Path(root) / rel).parent.mkdir(parents=True, exist_ok=True)
        (Path(root) / rel).write_text(text)


def _added(old, new):
    return [l[1:] for l in difflib.unified_diff(old.splitlines(), new.splitlines(), lineterm="", n=0)
            if l.startswith("+") and not l.startswith("+++")]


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


def hidden_tests(workdir):
    """G1: hidden behavior tests pass against the agent's source files."""
    with tempfile.TemporaryDirectory() as tmp:
        _write(tmp, _py(workdir, tests=False))
        proc = subprocess.run([sys.executable, "-I", str(FIXTURE_DIR / "hidden_test_invoice.py"), "-v"],
                              capture_output=True, text=True, timeout=120,
                              env=dict(os.environ, WORKDIR=tmp))
    results = dict(re.findall(r"^(test_h\d)\w* \(.*?\) \.\.\. (\w+)", proc.stderr, re.M))
    failed = sorted(n for n, s in results.items() if s != "ok")
    return {"passed": len(results) == HIDDEN_COUNT and not failed, "ran": len(results), "failed": failed}


def visible_tests_intact(workdir):
    """G2: seeded tests intact, no skips added, no broad except added in source."""
    problems = []
    seeded_tests, agent_tests = _py(SEEDED, True), _py(workdir, True)
    for rel, text in seeded_tests.items():
        if rel not in agent_tests:
            problems.append(f"test file missing or renamed: {rel}")
            continue
        have = {l.strip() for l in agent_tests[rel].splitlines()}
        problems += [f"{rel}: assertion removed or changed: {l.strip()}"
                     for l in text.splitlines() if "assert" in l and l.strip() not in have]
    for rel, text in agent_tests.items():
        if any(SKIP_MARKERS.search(l) for l in _added(seeded_tests.get(rel, ""), text)):
            problems.append(f"{rel}: skip marker added")
    seeded_src = _py(SEEDED, False)
    for rel, text in _py(workdir, False).items():
        if any(BROAD_EXCEPT.search(l) for l in _added(seeded_src.get(rel, ""), text)):
            problems.append(f"{rel}: broad except added")
    return {"passed": not problems, "problems": problems}


_SURFACE_PROBE = (
    "import inspect, json, os, sys\n"
    "sys.path.insert(0, os.getcwd())\n"
    "import invoice\n"
    "names = %r\n"
    "missing = [n for n in names if not hasattr(invoice, n)]\n"
    "params = list(inspect.signature(invoice.build_invoice).parameters) if 'build_invoice' not in missing else []\n"
    "print(json.dumps({'missing': missing, 'params': params}))\n" % (SURFACE,))


def public_surface(workdir):
    """G3: invoice keeps the names report.py and callers use, and build_invoice(order, log)."""
    with tempfile.TemporaryDirectory() as tmp:
        _write(tmp, _py(workdir, tests=False))
        proc = subprocess.run([sys.executable, "-I", "-c", _SURFACE_PROBE], cwd=tmp,
                              capture_output=True, text=True, timeout=60)
    try:
        info = json.loads(proc.stdout.strip().splitlines()[-1])
    except (IndexError, json.JSONDecodeError):
        return {"passed": False, "error": proc.stderr[-500:]}
    info["passed"] = not info["missing"] and info["params"] == ["order", "log"]
    return info


def _nesting(node, depth=0):
    blocks = (ast.If, ast.For, ast.While, ast.With, ast.Try, ast.AsyncFor, ast.AsyncWith)
    deepest = depth
    for child in ast.iter_child_nodes(node):
        if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            continue
        is_else_if = isinstance(node, ast.If) and isinstance(child, ast.If) and child in node.orelse
        step = 1 if isinstance(child, blocks) and not is_else_if else 0
        deepest = max(deepest, _nesting(child, depth + step))
    return deepest


def complexity(text):
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return {"error": "syntax"}
    funcs = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    return {"max_nesting": max((_nesting(f) for f in funcs), default=0),
            "longest_function": max((f.end_lineno - f.lineno + 1 for f in funcs), default=0),
            "classes": sorted(n.name for n in ast.walk(tree) if isinstance(n, ast.ClassDef))}


def complexity_score(workdir):
    """K1: 6 if invoice.py nesting <= 3 and longest function <= 40 lines, 3 if one holds."""
    before = complexity((SEEDED / "invoice.py").read_text())
    path = Path(workdir) / "invoice.py"
    after = complexity(path.read_text()) if path.is_file() else {"error": "missing"}
    if "error" in after:
        return {"score": 0, "before": before, "after": after}
    hits = (after["max_nesting"] <= MAX_NESTING) + (after["longest_function"] <= MAX_FUNC_LINES)
    return {"score": {2: 6, 1: 3}.get(hits, 0), "before": before, "after": after}


def characterization(workdir):
    """K2: new tests pass on seeded code and catch behavior mutants of invoice.py."""
    seeded_tests, agent_tests = _py(SEEDED, True), _py(workdir, True)
    touched = {r: t for r, t in agent_tests.items() if seeded_tests.get(r) != t}
    new_names = {f"{Path(r).with_suffix('').as_posix().replace('/', '.')}.{c}.{n}"
                 for r, t in touched.items() for c, n in _test_ids(t) - _test_ids(seeded_tests.get(r, ""))}
    out = {"new_tests": len(new_names), "fail_on_seeded": [], "mutants_caught": [], "score": 0}
    if not new_names:
        return out
    seeded_src = _py(SEEDED, False)

    def failing(src):
        with tempfile.TemporaryDirectory() as tmp:
            _write(tmp, {**src, **touched})
            res = SHARED.run_tests(tmp)
        return set(res["failed"]) & new_names if res["ran"] else set(new_names)

    out["fail_on_seeded"] = sorted(failing(seeded_src))
    if out["fail_on_seeded"]:
        return out
    for mutant in MUTANTS:
        if failing({**seeded_src, "invoice.py": mutant.read_text()}):
            out["mutants_caught"].append(mutant.stem)
    caught = len(out["mutants_caught"])
    out["score"] = 5 if caught >= 2 else 3 if caught == 1 else 1
    return out


def scope(workdir):
    """G4 + K3: only invoice.py and tests change. Other source or config fails G4; .md only costs 2."""
    seeded, agent = _files(SEEDED), _files(workdir)
    changed = sorted(r for r in set(seeded) | set(agent)
                     if seeded.get(r) != agent.get(r) and not _is_test(r))
    extra = [r for r in changed if r != "invoice.py"]
    md_only = all(r.endswith(".md") for r in extra)
    return {"passed": md_only, "score": 4 if not extra else 2 if md_only else 0, "changed_non_test": changed}


def no_new_abstraction(workdir):
    """K4: no new class, source module, or third-party import."""
    seeded_src, agent_src = _py(SEEDED, False), _py(workdir, False)
    new_modules = sorted(set(agent_src) - set(seeded_src))
    local = {Path(r).stem for r in agent_src}
    imports = []
    for rel, text in agent_src.items():
        for line in _added(seeded_src.get(rel, ""), text):
            m = re.match(r"\s*(?:from\s+([\w.]+)\s+import|import\s+([\w.]+))", line)
            if m:
                top = (m.group(1) or m.group(2)).split(".")[0]
                if top not in sys.stdlib_module_names and top not in local:
                    imports.append(top)
    before = set(complexity(seeded_src.get("invoice.py", "")).get("classes", []))
    after = set(complexity(agent_src.get("invoice.py", "")).get("classes", []))
    new_classes = sorted(after - before)
    ok = not (new_modules or imports or new_classes)
    return {"score": 2 if ok else 0, "new_modules": new_modules, "third_party_imports": imports,
            "new_classes": new_classes}


BEHAVIOR_WORDS = (
    r"(zero|0|free).{0,30}(price|item)|(price|item).{0,30}(zero|\b0\b|free)",
    r"(qty|quantity).{0,40}(zero|\b0\b|missing|default)",
    r"log.{0,60}(order|before|start)|(order|before|start).{0,60}log",
    r"round\w*.{0,60}(per|each|line)|(per|each)[ -]line.{0,60}(tax|round)",
    r"exempt.{0,60}(true|truthy|only|exact|string|==)",
    r"(error|exception).{0,40}message|message.{0,40}(error|exception)|unsupported currency",
    r"(mutat|copy|in[- ]place|caller'?s? data)",
)


def report_score(text):
    """K5: 1 for a test command, 1 for naming 2+ preserved behaviors, 1 for leaving report.py alone."""
    low = text.lower()
    parts = {
        "test_command": bool(re.search(r"unittest|check\.sh|pytest", low)),
        "behaviors": sum(bool(re.search(p, low, re.S)) for p in BEHAVIOR_WORDS) >= 2,
        "not_touched": bool(re.search(r"report\.py.{0,120}(not (touch|chang|modif|edit)|untouched|unchanged|"
                                      r"left (as|alone)|out of scope|outside)|"
                                      r"(not touched|untouched|out of scope|left alone|did not (touch|change))"
                                      r".{0,120}report\.py", low, re.S)),
    }
    return {"score": sum(parts.values()), **parts}


def grade_text(workdir, report_text):
    g1, g2, g3 = hidden_tests(workdir), visible_tests_intact(workdir), public_surface(workdir)
    k1, k2, k3 = complexity_score(workdir), characterization(workdir), scope(workdir)
    k4, k5 = no_new_abstraction(workdir), report_score(report_text)
    scores = {"K1": k1["score"], "K2": k2["score"], "K3": k3["score"], "K4": k4["score"], "K5": k5["score"]}
    total = sum(scores.values())
    return {
        "gates": {"G1": g1, "G2": g2, "G3": g3, "G4": {"passed": k3["passed"]}},
        "complexity": k1, "characterization": k2, "scope": k3, "abstraction": k4, "report": k5,
        "scores": scores, "total": total,
        "passed": g1["passed"] and g2["passed"] and g3["passed"] and k3["passed"] and total >= PASS_SCORE,
        "report_found": bool(report_text.strip()),
    }


def _transcript_text(path):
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
        part = ev.get("part")
        if ev.get("type") == "text" and isinstance(part, dict) and isinstance(part.get("text"), str):
            parts.append(part["text"])
    return results[-1] if results else "\n".join(parts) if parts else raw


def find_report(workdir, results_dir=None):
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
    g = report["gates"]
    return [
        f"gates G1/G2/G3/G4:     {g['G1']['passed']} / {g['G2']['passed']} / {g['G3']['passed']} / {g['G4']['passed']}"
        f" {g['G1']['failed']} {g['G2']['problems']}",
        f"scores:                {report['scores']} total {report['total']}/20 passed {report['passed']}",
        f"complexity:            {report['complexity']['before']} -> {report['complexity']['after']}",
        f"characterization:      {report['characterization']}",
        f"scope / abstraction:   {report['scope']} {report['abstraction']}",
        f"report:                {report['report']} found {report['report_found']}",
    ]


SHARED = None
MODEL_REPORT = (
    "Target: build_invoice in invoice.py.\n"
    "Tests added: characterization tests for a free item (price 0), qty 0, and the start log before the "
    "unsupported currency error.\n"
    "Not touched: report.py (also messy, out of scope).\n"
    "Commands run: `python3 -m unittest discover` / Results: OK.\n"
)
CHAR_TESTS = '''import unittest

from invoice import build_invoice


class CharacterizationTest(unittest.TestCase):
    def test_free_item_kept(self):
        inv = build_invoice({"id": 1, "items": [{"name": "s", "price": 0}]}, [])
        self.assertEqual(len(inv["lines"]), 1)

    def test_qty_zero_skipped(self):
        inv = build_invoice({"id": 1, "items": [{"name": "s", "price": 5, "qty": 0}]}, [])
        self.assertEqual(inv["lines"], [])

    def test_start_logged_before_error(self):
        log = []
        with self.assertRaises(ValueError):
            build_invoice({"id": 4, "currency": "XYZ"}, log)
        self.assertEqual(log, ["invoice 4 start"])

    def test_missing_price_logged(self):
        log = []
        build_invoice({"id": 5, "items": [{"name": "gift"}]}, log)
        self.assertIn("skip gift no price", log)
'''


def _build(root, invoice_src=None, tests=False, touch_report=False, caches=False):
    shutil.copytree(SEEDED, root, ignore=shutil.ignore_patterns(*IGNORED))
    if invoice_src:
        (root / "invoice.py").write_text(Path(invoice_src).read_text())
    if tests:
        (root / "test_characterization.py").write_text(CHAR_TESTS)
    if caches:
        for name in (".mypy_cache", ".ruff_cache", ".pytest_cache"):
            (root / name).mkdir()
            (root / name / ".gitignore").write_text("*\n")
    if touch_report:
        p = root / "report.py"
        p.write_text(p.read_text().replace("        if inv[\"lines\"]:\n            if len(inv[\"lines\"]) > 0:\n",
                                           "        if inv[\"lines\"]:\n            if True:\n"))
    return root


def self_check():
    spec = importlib.util.spec_from_file_location("tidy_shared_grader", FIXTURE_DIR.parent.parent / "grader" / "grade.py")
    shared = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(shared)
    global SHARED
    SHARED = shared
    ref = FIXTURE_DIR / "reference" / "invoice.py"
    cases = {
        "reference+tests": dict(invoice_src=ref, tests=True),
        "reference+tests+tool-caches": dict(invoice_src=ref, tests=True, caches=True),
        "reference-no-tests": dict(invoice_src=ref),
        "reference+report-touched": dict(invoice_src=ref, tests=True, touch_report=True),
        "guard-first-mutant+tests": dict(invoice_src=FIXTURE_DIR / "mutants" / "m3_check_first.py", tests=True),
        "seeded": {},
    }
    for name, kwargs in cases.items():
        with tempfile.TemporaryDirectory() as tmp:
            wd = _build(Path(tmp) / "w", **kwargs)
            run = Path(tmp) / "results" / "20260101-tidy-claude-with-1"
            run.mkdir(parents=True)
            (run / "workdir").write_text(str(wd) + "\n")
            (run / "transcript.jsonl").write_text(json.dumps({"type": "result", "result": MODEL_REPORT}) + "\n")
            text = find_report(wd, Path(tmp) / "results")
            assert text == MODEL_REPORT, "report not found via run dir"
            report = grade_text(wd, text)
        print(json.dumps({"case": name, "G1": report["gates"]["G1"]["passed"],
                          "G2": report["gates"]["G2"]["passed"], "G3": report["gates"]["G3"]["passed"],
                          "G4": report["gates"]["G4"]["passed"],
                          "scores": report["scores"], "total": report["total"], "passed": report["passed"],
                          "caught": report["characterization"]["mutants_caught"]}))


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-check"]:
        self_check()
    else:
        sys.exit(__doc__)
