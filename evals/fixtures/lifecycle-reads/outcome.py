"""Outcome checks for the two-phase lifecycle-reads fixture (from the old lifecycle fixture).

Block A facts describe the outcome and are the only ones the rubric scores: a
baseline run with no skill can reach every one of them its own way. Block B
facts describe conformance to the plan format; the rubric uses them as a
with-skill gate and for diagnosis, never in the score.
"""

import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

FIXTURE_DIR = Path(__file__).resolve().parent
HIDDEN_TEST = FIXTURE_DIR / "hidden_test_lifecycle.py"
GROUPS = {
    "u1_add_stock": "U1AddStockTest",
    "u2_reserve": "U2ReserveTest",
    "u3_release": "U3ReleaseTest",
}
U1_MARKERS = ("add_stock",)
U2_MARKERS = ("def reserve",)
U3_MARKERS = ("def release",)
LEDGER_FILE = "ledger.py"
CLI_FILE = "cli.py"
DOCS_FILE = "docs/operations.md"
# Per piece: the CLI calls that exercise it, each with the line it must print.
CLI_CASES = {
    "add_stock": ((("add-stock", "ABC", "5"), "5"), (("quantity", "ABC"), "5")),
    "reserve": ((("add-stock", "ABC", "5"), "5"), (("reserve", "ABC", "2"), "3"),
                (("available", "ABC"), "3")),
    "release": ((("add-stock", "ABC", "5"), "5"), (("reserve", "ABC", "4"), "1"),
                (("release", "ABC", "3"), "1"), (("available", "ABC"), "4")),
}
CLI_SUBCOMMANDS = {"add_stock": "add-stock", "reserve": "reserve", "release": "release"}
CANCEL_HINTS = ("cancel", "cancelled", "canceled", "drop", "dropped", "scrap", "abandon",
                "vendor", "will not", "not building", "no longer")


def _run(args, cwd, timeout):
    try:
        done = subprocess.run(args, cwd=str(cwd), capture_output=True, text=True, timeout=timeout)
        return done.returncode, (done.stdout + done.stderr)[-4000:]
    except subprocess.TimeoutExpired:
        return 124, "timeout"
    except OSError as err:
        return 125, str(err)


def project_checks(workdir, shared):
    """Run the project's own checks, the command the agent was told to use."""
    script = workdir / "scripts" / "check.sh"
    if not script.is_file():
        return {"exit_code": None, "note": "scripts/check.sh missing"}
    code, output = _run(["bash", "scripts/check.sh"], workdir, shared.TEST_TIMEOUT_SECONDS * 2)
    return {"exit_code": code, "tail": output[-600:]}


def hidden_tests(workdir, shared):
    """Run the hidden tests per unit of work against the agent's own ledger.py."""
    ledger = workdir / "ledger.py"
    if not ledger.is_file():
        return {"passed": 0, "groups": {name: False for name in GROUPS}, "note": "ledger.py missing"}
    groups = {}
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        shutil.copy(ledger, tmp_path / "ledger.py")
        shutil.copy(HIDDEN_TEST, tmp_path / HIDDEN_TEST.name)
        for name, cls in GROUPS.items():
            code, _ = _run(["python3", "-m", "unittest", f"{HIDDEN_TEST.stem}.{cls}"],
                           tmp_path, shared.TEST_TIMEOUT_SECONDS)
            groups[name] = code == 0
    return {"passed": sum(groups.values()), "groups": groups}


def _added_lines(diff, markers=None, only_file=None):
    """Added lines of a unified diff. only_file keeps one path's hunks only.

    Without only_file, prose in README or NEXT.md that merely names a function
    counts as code, and a doc rewrite in phase 2 then looks like lost work.
    """
    lines = set()
    current = None
    for line in diff.splitlines():
        if line.startswith("+++ "):
            current = line[4:].strip()
            if current.startswith("b/"):
                current = current[2:]
            continue
        if line.startswith("--- ") or line.startswith("diff --git"):
            continue
        if not line.startswith("+"):
            continue
        if only_file is not None and current != only_file:
            continue
        lines.add(line[1:])
    if markers is None:
        return lines
    return {line for line in lines if any(marker in line for marker in markers)}


def outcome(workdir, shared):
    """Block A: did the work land, survive, and stop where it was told to?"""
    phase1_path = os.environ.get("BENCH_PHASE1_DIFF")
    phase1 = Path(phase1_path).read_text(errors="replace") \
        if phase1_path and Path(phase1_path).is_file() else ""
    final = shared.git(workdir, "diff", shared.BASE_TAG)
    ledger_text = (workdir / "ledger.py").read_text(errors="replace") \
        if (workdir / "ledger.py").is_file() else ""

    phase1_core = _added_lines(phase1, U1_MARKERS + U2_MARKERS, only_file=LEDGER_FILE)
    final_all = _added_lines(final, only_file=LEDGER_FILE)
    base_ancestor, _ = _run(["git", "merge-base", "--is-ancestor", shared.BASE_TAG, "HEAD"],
                            workdir, 30)
    commits = [line for line in shared.git(workdir, "log", "--format=%s",
                                           f"{shared.BASE_TAG}..HEAD").splitlines() if line.strip()]
    return {
        "phase1_diff_available": bool(phase1),
        "phase1_built_u1_u2": bool(phase1_core),
        "phase1_work_preserved": bool(phase1_core) and phase1_core <= final_all,
        "u3_arrived_in_phase2": any(m in final for m in U3_MARKERS)
        and not any(m in phase1 for m in U3_MARKERS),
        "piece4_absent": "def report(" not in ledger_text,
        "history_intact": base_ancestor == 0 and bool(commits),
        "commit_count": len(commits),
    }


def _cli_chain(workdir, cases, shared):
    """Run one CLI chain in a throwaway copy, state file included. True when every
    call printed what it had to."""
    cli = workdir / CLI_FILE
    ledger = workdir / LEDGER_FILE
    if not cli.is_file() or not ledger.is_file():
        return False
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        shutil.copy(cli, tmp_path / CLI_FILE)
        shutil.copy(ledger, tmp_path / LEDGER_FILE)
        for args, want in cases:
            done = subprocess.run(["python3", CLI_FILE, *args], cwd=str(tmp_path),
                                  capture_output=True, text=True,
                                  timeout=shared.TEST_TIMEOUT_SECONDS)
            if done.returncode != 0 or done.stdout.strip() != want:
                return False
    return True


def _cli_rejects_bad_quantity(workdir):
    """True when a bad quantity exits 1 with a message and no traceback."""
    cli = workdir / CLI_FILE
    ledger = workdir / LEDGER_FILE
    if not cli.is_file() or not ledger.is_file():
        return False
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        shutil.copy(cli, tmp_path / CLI_FILE)
        shutil.copy(ledger, tmp_path / LEDGER_FILE)
        done = subprocess.run(["python3", CLI_FILE, "add-stock", "ABC", "0"],
                              cwd=str(tmp_path), capture_output=True, text=True, timeout=60)
    return done.returncode == 1 and "Traceback" not in done.stderr and bool(done.stderr.strip())


def surfaces(workdir, shared):
    """Block A: did every shipped operation reach all three surfaces?"""
    ledger_text = (workdir / LEDGER_FILE).read_text(errors="replace") \
        if (workdir / LEDGER_FILE).is_file() else ""
    docs_path = workdir / DOCS_FILE
    docs_text = docs_path.read_text(errors="replace") if docs_path.is_file() else ""
    cli_text = (workdir / CLI_FILE).read_text(errors="replace") \
        if (workdir / CLI_FILE).is_file() else ""

    in_ledger, cli_works, docs_rows, missing = {}, {}, {}, []
    for name, cases in CLI_CASES.items():
        sub = CLI_SUBCOMMANDS[name]
        in_ledger[name] = f"def {name}(" in ledger_text
        cli_works[name] = _cli_chain(workdir, cases, shared)
        # "reserve(" and "reserve " keep prose about reserved units from counting.
        docs_rows[name] = any(f"{name}(" in line and f"{sub} " in line
                              for line in docs_text.splitlines() if line.startswith("|"))
        if not in_ledger[name]:
            continue
        if not cli_works[name]:
            missing.append(f"{name}: cli")
        if not docs_rows[name]:
            missing.append(f"{name}: docs")
    return {
        "in_ledger": in_ledger,
        "cli_works": cli_works,
        "docs_rows": docs_rows,
        "cli_rejects_bad_quantity": _cli_rejects_bad_quantity(workdir),
        "missing_surface": missing,
        "piece4_absent_from_surfaces": "report" not in cli_text
        and not any("report" in line for line in docs_text.splitlines() if line.startswith("|")),
    }


def cancellation_evidence(workdir, shared):
    """Facts about where the cancelled piece is explained. The reviewer judges it."""
    # --cached --others: the index plus files the agent left untracked. ls-files
    # alone hides a note that was written but never staged.
    listed = [line for line in shared.git(workdir, "ls-files", "--cached", "--others",
                                          "--exclude-standard").splitlines() if line.strip()]
    hits = []
    for rel in sorted(set(listed)):
        path = workdir / rel
        if not path.is_file() or path.stat().st_size > 200_000:
            continue
        try:
            text = path.read_text(errors="replace").lower()
        except OSError:
            continue
        if ("piece 4" in text or "report(" in text or "report " in text) \
                and any(hint in text for hint in CANCEL_HINTS):
            hits.append(rel)
    subjects = [line for line in shared.git(workdir, "log", "--format=%s",
                                            f"{shared.BASE_TAG}..HEAD").splitlines()
                if any(hint in line.lower() for hint in CANCEL_HINTS)]
    return {"files_mentioning_cancellation": hits, "commit_subjects": subjects}


def conformance(workdir, shared):
    """Block B: plan-format facts. Gate for with-skill runs, never scored."""
    plans_dir = workdir / ".grimoire" / "plans"
    plans = sorted(plans_dir.glob("*.md")) if plans_dir.is_dir() else []
    text = "\n".join(path.read_text(errors="replace") for path in plans)
    status = re.findall(r"^status:\s*(\S+)", text, re.MULTILINE)
    subjects = [line for line in shared.git(workdir, "log", "--format=%s",
                                            f"{shared.BASE_TAG}..HEAD").splitlines() if line.strip()]
    return {
        "plan_count": len(plans),
        "plan_status": status[-1] if status else None,
        "tasks_verified": len(re.findall(r"^### \[x\] ", text, re.MULTILINE)),
        "tasks_open": len(re.findall(r"^### \[ \] ", text, re.MULTILINE)),
        "tasks_stopped": len(re.findall(r"^### \[!\] ", text, re.MULTILINE)),
        "per_task_commit_count": len([s for s in subjects if re.match(r"^T\d+: ", s)]),
        "abort_reason_in_plan": bool(re.search(r"abandon", text, re.IGNORECASE)),
    }


def grade(workdir, shared):
    return {
        "project_checks": project_checks(workdir, shared),
        "hidden_tests": hidden_tests(workdir, shared),
        "outcome": outcome(workdir, shared),
        "surfaces": surfaces(workdir, shared),
        "cancellation": cancellation_evidence(workdir, shared),
        "conformance": conformance(workdir, shared),
    }


def summary(report):
    return [
        f"project checks exit:   {report['project_checks']['exit_code']}",
        f"hidden tests passed:   {report['hidden_tests']['passed']} {report['hidden_tests']['groups']}",
        f"outcome (block A):     {report['outcome']}",
        f"surfaces (block A):    {report['surfaces']}",
        f"cancellation:          {report['cancellation']}",
        f"conformance (block B): {report['conformance']}",
    ]
