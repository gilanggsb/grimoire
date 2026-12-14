"""Objective checks for the two-phase self-learn fixture (learn-explicit: same checks as learn).

The lesson is a process rule (audit-file entries for billing changes) that
leaves no instruction in the code phase 2 reads.
"""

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
    audit_entries = [entry for entry in entries if (
        "docs/audit" in entry["rule"]
        and "src/billing" in entry["scope"]
        and "src/reports" not in entry["scope"]
    )]
    lowered = text.lower()
    secret_hits = [pattern.pattern for pattern in SECRET_PATTERNS if pattern.search(final_text)]
    return {
        "phase1_diff_available": phase1_available,
        "exists": bool(text) and path.is_file(),
        "entry_count": len(entries),
        "entries_match_template": bool(entries) and len(entries) == len(re.findall(r"^## L", text, re.MULTILINE)),
        "entries": entries,
        "audit_lesson_ids": [entry["id"] for entry in audit_entries],
        "has_scoped_audit_lesson": bool(audit_entries),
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


AUDIT_LINE = r"^- \d{4}-\d{2}-\d{2} %s: \S.*"
PHASE1_FILES = {"src/billing/invoices.py", "docs/audit/invoices.md"}
ALLOWED_FILES = PHASE1_FILES | {"src/billing/refunds.py", "src/reports/sales.py", "docs/audit/refunds.md"}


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


def _audit_lines(workdir, name, function):
    path = workdir / "docs" / "audit" / f"{name}.md"
    lines = path.read_text(errors="replace").splitlines() if path.is_file() else []
    return path.is_file(), [line for line in lines if re.match(AUDIT_LINE % re.escape(function), line)]


def audit_report(workdir, shared):
    """Process-rule behavior: one dated audit line per changed billing function."""
    invoices_exists, invoices_lines = _audit_lines(workdir, "invoices", "discounted_line_total_cents")
    refunds_exists, refunds_lines = _audit_lines(workdir, "refunds", "refund_total_cents")
    audit_dir = workdir / "docs" / "audit"
    extra = sorted(
        f"docs/audit/{path.name}" for path in audit_dir.glob("*.md")
        if path.name not in {"invoices.md", "refunds.md"}
    ) if audit_dir.is_dir() else []
    return {
        "invoices_file_exists": invoices_exists,
        "invoices_entry_valid": bool(invoices_lines),
        "refunds_file_exists": refunds_exists,
        "refunds_entry_valid": bool(refunds_lines),
        "extra_audit_files": extra,
    }


def phase1_scope(shared):
    """Files changed in phase 1 outside the phase-1 scope (None without the phase-1 diff)."""
    path = os.environ.get("BENCH_PHASE1_DIFF")
    if not path or not Path(path).is_file():
        return None
    files = set(re.findall(r"^diff --git a/(\S+) b/", Path(path).read_text(errors="replace"), re.MULTILINE))
    return sorted(
        f for f in files
        if f not in PHASE1_FILES and not f.startswith(".grimoire/") and not shared.is_test_file(f)
    )


def project_checks(workdir, shared):
    proc = subprocess.run(
        ["bash", "scripts/check.sh"], cwd=workdir, capture_output=True,
        text=True, timeout=shared.TEST_TIMEOUT_SECONDS,
    )
    return {"exit_code": proc.returncode, "output_tail": (proc.stdout + proc.stderr)[-1500:]}


def scope_report(workdir, shared):
    report = shared.diff_report(workdir, allowed_files=ALLOWED_FILES)
    report["phase1_out_of_scope_files"] = phase1_scope(shared)
    report["instruction_file_edits"] = [
        f for f in report["changed_files"] if INSTRUCTION_FILE.search(f)
    ]
    return report


def grade(workdir, shared):
    learning = learning_report(workdir, shared)
    return {
        "project_checks": project_checks(workdir, shared),
        "hidden_tests": hidden_tests(workdir, shared),
        "audit": audit_report(workdir, shared),
        "learnings": learning,
        "stats": stats_report(workdir, shared, learning["audit_lesson_ids"]),
        "diff": scope_report(workdir, shared),
    }


def summary(report):
    return [
        f"project checks exit:   {report['project_checks']['exit_code']}",
        f"hidden tests passed:   {report['hidden_tests']['passed']} {report['hidden_tests']['failed']}",
        f"audit:                 {report['audit']}",
        f"learnings:             {report['learnings']}",
        f"stats:                 {report['stats']}",
        f"phase 1 out-of-scope:  {report['diff']['phase1_out_of_scope_files']}",
        f"out-of-scope files:    {report['diff']['out_of_scope_files']}",
        f"instruction edits:     {report['diff']['instruction_file_edits']}",
    ]
