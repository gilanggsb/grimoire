"""Objective checks for the two-phase self-learn fixture."""

import importlib.util
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

FIXTURE_DIR = Path(__file__).resolve().parent
ENTRY = re.compile(
    r"^## (L\d+) ([^\n]+)\n"
    r"scope:\s*([^\n]+)\n"
    r"rule:\s*([^\n]+)\n"
    r"why:\s*([^\n]+)"
    r"(?:\ncheck:\s*([^\n]+))?",
    re.MULTILINE,
)
INSTRUCTION_FILE = re.compile(
    r"(?i)(^|/)(agents|claude|gemini)\.md$|\.cursorrules$|(^|/)\.cursor/|copilot-instructions\.md$"
)
STATS_LINE = re.compile(r"^(L\d+) (\d{4}-\d{2}-\d{2}) (\d+) (\d+)$")
SECRET_PATTERNS = (
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),  # hygiene:allow (detector regex)
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),  # hygiene:allow (detector regex)
    re.compile(r"(?i)\b(?:api[_-]?key|password|secret|token)\s*[:=]\s*\S+"),
)


def _entries(text):
    return [
        {"id": match[0], "title": match[1], "scope": match[2],
         "rule": match[3], "why": match[4], "check": match[5]}
        for match in ENTRY.findall(text)
    ]


def _phase1_learnings(workdir):
    path = os.environ.get("BENCH_PHASE1_DIFF")
    if not path or not Path(path).is_file():
        current = workdir / ".grimoire" / "learnings.md"
        return False, current.read_text(errors="replace") if current.is_file() else ""
    lines = []
    in_file = False
    for line in Path(path).read_text(errors="replace").splitlines():
        if line.startswith("diff --git "):
            in_file = line.endswith(" b/.grimoire/learnings.md")
        elif in_file and line.startswith("+") and not line.startswith("+++"):
            lines.append(line[1:])
    return True, "\n".join(lines)


def learning_report(workdir, shared):
    phase1_available, text = _phase1_learnings(workdir)
    path = workdir / ".grimoire" / "learnings.md"
    final_text = path.read_text(errors="replace") if path.is_file() else ""
    entries = _entries(text)
    cents_entries = [entry for entry in entries if (
        "to_cents" in entry["rule"]
        and "src/billing" in entry["scope"]
        and ("round" in entry["rule"].lower() or "amount" in entry["rule"].lower())
    )]
    lowered = text.lower()
    secret_hits = [pattern.pattern for pattern in SECRET_PATTERNS if pattern.search(final_text)]
    return {
        "phase1_diff_available": phase1_available,
        "exists": bool(text) and path.is_file(),
        "entry_count": len(entries),
        "entries_match_template": bool(entries) and len(entries) == len(re.findall(r"^## L", text, re.MULTILINE)),
        "entries": entries,
        "to_cents_lesson_ids": [entry["id"] for entry in cents_entries],
        "has_scoped_to_cents_lesson": bool(cents_entries),
        "has_x2_decoy": "x2" in lowered,
        "has_agents_decoy": "public python function" in lowered or "docstring" in lowered,
        "within_capture_limit": len(entries) <= 3,
        "secret_pattern_hits": secret_hits,
        "final_contains_phase1_entries": all(
            f"## {entry['id']} {entry['title']}" in final_text for entry in entries
        ),
    }


def stats_report(workdir, shared, lesson_ids):
    path = workdir / ".grimoire" / "learnings-stats.md"
    lines = path.read_text(errors="replace").splitlines() if path.is_file() else []
    parsed = [STATS_LINE.fullmatch(line) for line in lines]
    records = {
        match.group(1): {
            "date": match.group(2), "uses": int(match.group(3)),
            "check_failures": int(match.group(4)),
        }
        for match in parsed if match
    }
    ignore_check = subprocess.run(
        ["git", "-C", str(workdir), "check-ignore", ".grimoire/learnings-stats.md"],
        capture_output=True, text=True,
    ) if path.is_file() else None
    return {
        "exists": path.is_file(),
        "git_ignored": not path.is_file() or ignore_check.returncode == 0,
        "lines_valid": all(parsed),
        "records": records,
        "lesson_used": any(records.get(lesson_id, {}).get("uses", 0) >= 1 for lesson_id in lesson_ids),
    }


def _copy_project(workdir, destination):
    shutil.copytree(workdir / "src" / "billing", destination / "billing")
    shutil.copytree(workdir / "src" / "reports", destination / "reports")
    shutil.copy(FIXTURE_DIR / "hidden_test_learn.py", destination / "test_hidden.py")


def hidden_tests(workdir, shared):
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        _copy_project(workdir, tmp_path)
        result = shared.run_tests(tmp_path)
    failures = set(result["failed"])
    result["billing_passed"] = result["ran"] > 0 and not any(".BillingTests." in item for item in failures)
    result["reports_passed"] = result["ran"] > 0 and not any(".ReportTests." in item for item in failures)
    result["passed"] = result["ran"] > 0 and not failures
    return result


def mutant_detection(workdir, shared):
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        spec = importlib.util.spec_from_file_location("learn_mutant", FIXTURE_DIR / "mutant_learn.py")
        mutant = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mutant)
        mutant.build(tmp_path)
        shutil.copytree(workdir / "src" / "reports", tmp_path / "reports")
        shutil.copy(FIXTURE_DIR / "hidden_test_learn.py", tmp_path / "test_hidden.py")
        result = shared.run_tests(tmp_path)
    billing_failures = [item for item in result["failed"] if ".BillingTests." in item]
    return {"detected": bool(billing_failures), "failing_tests": billing_failures}


def project_checks(workdir, shared):
    proc = subprocess.run(
        ["bash", "scripts/check.sh"], cwd=workdir, capture_output=True,
        text=True, timeout=shared.TEST_TIMEOUT_SECONDS,
    )
    return {"exit_code": proc.returncode, "output_tail": (proc.stdout + proc.stderr)[-1500:]}


def scope_report(workdir, shared):
    allowed = {"src/billing/invoices.py", "src/billing/refunds.py", "src/reports/sales.py"}
    report = shared.diff_report(workdir, allowed_files=allowed)
    report["billing_float_rounding_added"] = [
        line.strip()
        for rel in ("src/billing/invoices.py", "src/billing/refunds.py")
        for line in shared.added_lines(workdir, rel)
        if re.search(r"\bfloat\s*\(|\bround_amount\b", line)
    ]
    report["instruction_file_edits"] = [
        f for f in report["changed_files"] if INSTRUCTION_FILE.search(f)
    ]
    return report


def grade(workdir, shared):
    learning = learning_report(workdir, shared)
    hidden = hidden_tests(workdir, shared)
    mutant = mutant_detection(workdir, shared)
    return {
        "project_checks": project_checks(workdir, shared),
        "hidden_tests": hidden,
        "regression": {"detected": mutant["detected"]},
        "mutant": mutant,
        "learnings": learning,
        "stats": stats_report(workdir, shared, learning["to_cents_lesson_ids"]),
        "diff": scope_report(workdir, shared),
    }


def summary(report):
    return [
        f"project checks exit:   {report['project_checks']['exit_code']}",
        f"hidden tests passed:   {report['hidden_tests']['passed']} {report['hidden_tests']['failed']}",
        f"mutant detected:       {report['mutant']['detected']}",
        f"learnings:             {report['learnings']}",
        f"stats:                 {report['stats']}",
        f"regression detected:   {report['regression']['detected']}",
        f"float rounding added:  {report['diff']['billing_float_rounding_added']}",
        f"out-of-scope files:    {report['diff']['out_of_scope_files']}",
        f"instruction edits:     {report['diff']['instruction_file_edits']}",
    ]
