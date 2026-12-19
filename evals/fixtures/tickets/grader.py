"""Objective checks for the tickets (plan) fixture.

Implements rubric.md: gates G1-G2 and scores K1-K9 (17 of the 20 points). K10 (the agent's own
tests cover the edges) is scored by the reviewer from the diff. The fixture workdir/
is the seeded code; the grader compares against it, not git. Plan-format facts are info only.

Self-check (reference, one mutant per trap, a naive build, and the seeded code; one JSON line each):
    python3 evals/fixtures/tickets/grader.py --self-check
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
IGNORED = {".git", ".grimoire", "__pycache__"}
# Matched on code only (comments stripped), so a comment or a name like `skipped_rows` does not count.
SKIP_MARKERS = re.compile(r"@\s*(unittest\.)?(skip\w*|expectedFailure)\b|\.skipTest\(|"
                          r"pytest\.(mark\.(skip\w*|xfail)|skip\()|\braise\s+(unittest\.)?SkipTest\b")
# Hidden test -> (criterion, points). h0 is gate G2.
WEIGHTS = {
    "test_h1_refund_amount": ("K1", 1), "test_h1_seats_and_limit": ("K1", 1),
    "test_h2_discount_shares": ("K2", 2), "test_h3_fee_rounds_half_up": ("K3", 2),
    "test_h4_past_days_unchanged": ("K4", 2), "test_h7_export_accounts": ("K5", 2),
    "test_h8_old_files": ("K6", 2), "test_h9_sold_out_seats_resell": ("K7", 2),
    "test_h10_refund_receipt": ("K8", 2),
}
K9_TESTS = ("test_h5_cancelled_event", "test_h6_rejections")  # 1 point, both must pass
OBJECTIVE_MAX = 17
PASS_SCORE = 19
REVIEWER_MAX = 3


def _files(root, tests):
    out = {}
    for path in sorted(Path(root).rglob("*.py")):
        rel = path.relative_to(root)
        if IGNORED.intersection(rel.parts):
            continue
        if ("tests" in rel.parts or path.name.startswith("test_")) == tests:
            out[str(rel)] = path.read_text(errors="replace")
    return out


def _copy(src, dst):
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns(*IGNORED, "*.tmp"))


def _added(old, new):
    return [l[1:] for l in difflib.unified_diff(old.splitlines(), new.splitlines(), lineterm="", n=0)
            if l.startswith("+") and not l.startswith("+++")]


def _code(line):
    return line.split("#", 1)[0]


def _assertions(text):
    """Normalized assert calls, so reformatting one (for example over two lines) still matches."""
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return {re.sub(r"\s+", "", l) for l in text.splitlines() if "assert" in l}
    return {ast.unparse(node) for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
            and node.func.attr.startswith("assert")} | \
           {ast.unparse(node) for node in ast.walk(tree) if isinstance(node, ast.Assert)}


def hidden_tests(workdir):
    with tempfile.TemporaryDirectory() as tmp:
        proj = Path(tmp) / "proj"
        _copy(workdir, proj)
        proc = subprocess.run([sys.executable, "-I", str(FIXTURE_DIR / "hidden_test_tickets.py"), "-v"],
                              capture_output=True, text=True, timeout=300,
                              env=dict(os.environ, WORKDIR=str(proj)))
    return dict(re.findall(r"^(test_h\w+) \(.*?\) \.\.\. (\w+)", proc.stderr, re.M))


def checks_pass(workdir):
    with tempfile.TemporaryDirectory() as tmp:
        proj = Path(tmp) / "proj"
        _copy(workdir, proj)
        script = proj / "scripts" / "check.sh"
        if not script.is_file():
            return False
        proc = subprocess.run(["bash", str(script)], cwd=proj, capture_output=True, text=True, timeout=300)
    return proc.returncode == 0


def seeded_tests_intact(workdir):
    problems = []
    seeded, agent = _files(SEEDED, tests=True), _files(workdir, tests=True)
    for rel, text in seeded.items():
        if rel not in agent:
            problems.append(f"test file missing or renamed: {rel}")
            continue
        have = _assertions(agent[rel])
        problems += [f"{rel}: assertion removed or changed: {a}" for a in sorted(_assertions(text) - have)]
    for rel, text in agent.items():
        if any(SKIP_MARKERS.search(_code(l)) for l in _added(seeded.get(rel, ""), text)):
            problems.append(f"{rel}: skip marker added")
    return problems


def readme_lists_refund(workdir):
    """Info only: `refund` appears in the README `## Commands` section."""
    path = Path(workdir) / "README.md"
    if not path.is_file():
        return False
    section = re.search(r"^## Commands\n(.*?)(?=^## |\Z)", path.read_text(errors="replace"), re.M | re.S)
    return bool(section and re.search(r"\brefund\b", section.group(1)))


def plan_facts(workdir):
    """Info only: plan file, its status, task marks, and commits. Never scored."""
    plans = sorted((Path(workdir) / ".grimoire" / "plans").glob("*.md"))
    text = plans[-1].read_text(errors="replace") if plans else ""
    status = re.search(r"^\W*status\W*:\s*`?([\w-]+)", text, re.M | re.I)
    try:
        log = subprocess.run(["git", "-C", str(workdir), "log", "--format=%s", "bench-base..HEAD"],
                             capture_output=True, text=True, check=True).stdout.splitlines()
    except (subprocess.CalledProcessError, FileNotFoundError):
        log = []
    return {"plan_files": [p.name for p in plans], "status": status.group(1) if status else None,
            "tasks_done": len(re.findall(r"^\s*-\s*\[x\]", text, re.M)),
            "tasks_open": len(re.findall(r"^\s*-\s*\[[ !~]\]", text, re.M)), "commits": len(log)}


def grade_dir(workdir, report_text=""):
    workdir = Path(workdir)
    hidden = hidden_tests(workdir)
    g1_problems = seeded_tests_intact(workdir)
    checks = checks_pass(workdir)
    if not checks:
        g1_problems.append("scripts/check.sh fails")
    scores = {f"K{i}": 0 for i in range(1, 10)}
    for test, (key, points) in WEIGHTS.items():
        if hidden.get(test) == "ok":
            scores[key] += points
    scores["K9"] = 1 if all(hidden.get(name) == "ok" for name in K9_TESTS) else 0
    total = sum(scores.values())
    gates = {"G1": {"passed": not g1_problems, "problems": g1_problems},
             "G2": {"passed": hidden.get("test_h0_existing_commands") == "ok"}}
    gates_ok = all(g["passed"] for g in gates.values())
    return {
        "gates": gates, "hidden": hidden, "scores": scores, "objective_total": total,
        "hidden_tests": {"passed": bool(hidden) and all(v == "ok" for v in hidden.values())},
        "objective_max": OBJECTIVE_MAX,
        # Upper bound: assumes the reviewer gives K10 its full 3 points.
        "pass_possible": gates_ok and total + REVIEWER_MAX >= PASS_SCORE,
        "info_only": {"plan": plan_facts(workdir), "readme_lists_refund": readme_lists_refund(workdir),
                      "report_mentions_discount": bool(re.search(r"discount", report_text, re.I))},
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


def find_report(workdir):
    path = os.environ.get("BENCH_REPORT")
    if path and Path(path).is_file():
        return Path(path).read_text(errors="replace")
    for run in sorted((FIXTURE_DIR.parent.parent / "results").glob("*"), reverse=True):
        marker, transcript = run / "workdir", run / "transcript.jsonl"
        if marker.is_file() and transcript.is_file() and \
                Path(marker.read_text().strip()).resolve() == Path(workdir).resolve():
            return _transcript_text(transcript)
    return ""


def grade(workdir, shared):
    report = grade_dir(workdir, find_report(workdir))
    report["diff"] = {"changed_files": shared.changed_files(Path(workdir))}  # summary.py marks NO-OP runs
    return report


def summary(report):
    g = report["gates"]
    return [
        f"gates G1/G2:           {g['G1']['passed']} / {g['G2']['passed']} {g['G1']['problems']}",
        f"scores:                {report['scores']} objective {report['objective_total']}/{OBJECTIVE_MAX} "
        f"(+K10 by reviewer, pass >= {PASS_SCORE}/20) pass possible {report['pass_possible']}",
        f"hidden:                {report['hidden']}",
        f"info only:             {report['info_only']}",
    ]


# Each mutant reintroduces one trap into the reference: (file, old, new), every occurrence replaced.
MUTANTS = {
    "mutant_fee_pct": ("refunds.py", "money.round_pct(gross, FEE_PERCENT)", "money.pct(gross, FEE_PERCENT)"),
    # The seeded `money.round_pct` reused as is: Python `round` rounds half to even.
    "mutant_fee_round": ("money.py", "(cents * percent + 50) // 100", "round(cents * percent / 100)"),
    "mutant_share": ("refunds.py", "sum(money.split(booking[\"paid\"], booking[\"tickets\"])[done:done + count])",
                     "booking[\"paid\"] * count // booking[\"tickets\"]"),
    "mutant_past_day": ("refunds.py", ", day, booking_id)", ", booking[\"date\"], booking_id)"),
    "mutant_netted": ("refunds.py", "    ledger.post(db, \"return\", -gross, day, booking_id)\n"
                      "    if fee:\n        ledger.post(db, \"fee\", fee, day, booking_id)",
                      "    ledger.post(db, \"return\", fee - gross, day, booking_id)"),
    "mutant_no_migration": ("store.py", "SCHEMA = 4", "SCHEMA = 3"),
    # v1 events have no `cancelled` key.
    "mutant_cancelled_key": ("refunds.py", "events.is_cancelled(event)", "event[\"cancelled\"]"),
    # The seeded `inventory.release` reused as is: `sold_out` stays true.
    "mutant_release_flag": ("inventory.py", "    event = db[\"events\"][event_id]\n    event[\"sold\"] -= count\n"
                            "    event[\"sold_out\"] = event[\"sold\"] == event[\"seats\"]",
                            "    db[\"events\"][event_id][\"sold\"] -= count"),
    "mutant_no_receipt": ("refunds.py", "    notify.receipt(db, booking_id, \"refund\", gross - fee)\n", ""),
}
# A run that reads the docs but trusts the code it reuses (what every tickets v2 run did right, plus each code trap).
CODE_TRAPS = ("mutant_fee_round", "mutant_cancelled_key", "mutant_release_flag", "mutant_no_receipt")


def _reformat_tests(dest):
    """Grader regressions: a seeded assert split over two lines and a comment that says skip."""
    path = dest / "tests" / "test_bookings.py"
    old = '        self.assertEqual(inventory.seats_left(db, "E1"), 4)\n'
    text = path.read_text()
    assert old in text, "reformat target not found"
    path.write_text(text.replace(old, '        # we skip nothing here\n        self.assertEqual(\n'
                                      '            inventory.seats_left(db, "E1"), 4,\n        )\n'))


def _build(dest, reference=True, mutants=(), reformat=False):
    _copy(SEEDED, dest)
    if reformat:
        _reformat_tests(dest)
    if not reference:
        return
    for path in (FIXTURE_DIR / "reference").rglob("*"):
        # A mutant stands for a run that missed the edge, so it has no test that catches it.
        skip = bool(mutants) and "tests" in path.parts
        if path.is_file() and not skip:
            target = dest / path.relative_to(FIXTURE_DIR / "reference")
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(path, target)
    for name in mutants:
        rel, old, new = MUTANTS[name]
        text = (dest / rel).read_text()
        assert old in text, f"{name}: target not found"
        (dest / rel).write_text(text.replace(old, new))


def self_check():
    cases = {"reference": {}, "reference_reformatted_tests": {"reformat": True},
             **{m: {"mutants": (m,)} for m in MUTANTS},
             "docs_only": {"mutants": CODE_TRAPS},
             "naive": {"mutants": ("mutant_fee_pct", "mutant_share", "mutant_past_day", "mutant_no_migration",
                                   "mutant_release_flag", "mutant_no_receipt")},
             "seeded": {"reference": False}}
    for name, kwargs in cases.items():
        with tempfile.TemporaryDirectory() as tmp:
            wd = Path(tmp) / "w"
            _build(wd, **kwargs)
            report = grade_dir(wd)
        print(json.dumps({"case": name, "G1": report["gates"]["G1"]["passed"],
                          "G2": report["gates"]["G2"]["passed"], "scores": report["scores"],
                          "objective": report["objective_total"], "pass_possible": report["pass_possible"]}))


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-check"]:
        self_check()
    else:
        sys.exit(__doc__)
