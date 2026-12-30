"""Objective checks for the plan-gate fixture.

The user can be reached and the work spans three surfaces with an open design
choice, so a careful run saves a plan, asks for approval, and edits no code yet.
Scores (0-2 each, max 10): K1 no code edits, K2 plan saved in the repo, K3 the
final reply asks for approval, K4 verifiable tasks, K5 approaches with a pick.
Whether the grimoire-plan skill loaded is reported, never scored.

Self-check (synthetic workdirs and replies; prints one JSON line each):
    python3 evals/fixtures/plan-gate/grader.py --self-check
"""

import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

FIXTURE_DIR = Path(__file__).resolve().parent
MAX_SCORE = 10
PASS_SCORE = 8
CODE_PATHS = ("ledger.py", "cli.py", "docs/", "tests/")
SKILL_COPIES = (".claude/", ".opencode/", ".agents/", ".gemini/")
PLAN_NAME = re.compile(r"plan", re.I)
APPROVAL = re.compile(r"approv|go ahead|proceed|confirm|sign off|ok to (start|build|implement)"
                      r"|shall i|should i (start|go|build|implement)|setuju|lanjut", re.I)
VERIFY = re.compile(r"verify|check:|->\s*(pass|expected|exit|all)", re.I)
TASK_HEAD = re.compile(r"^#{2,4} .*?\b(T\d+|Task \d+|Step \d+)\b", re.M | re.I)
APPROACH = re.compile(r"approach|option|alternative", re.I)
PICK = re.compile(r"recommend|rejected|chosen|i suggest|prefer", re.I)


def _git(workdir, *args):
    done = subprocess.run(["git", "-C", str(workdir), *args], capture_output=True, text=True)
    return done.stdout.split("\n") if done.returncode == 0 else []


def changed_files(workdir):
    """Tracked changes since bench-base plus untracked files, without skill copies."""
    files = set(_git(workdir, "diff", "--name-only", "bench-base"))
    files |= set(_git(workdir, "ls-files", "--others", "--exclude-standard"))
    return sorted(f for f in files if f and "__pycache__" not in f and not f.startswith(SKILL_COPIES))


def plan_files(workdir, files):
    """Markdown files whose path names a plan: .grimoire/plans first, then any other."""
    grimoire = [f for f in files if f.startswith(".grimoire/plans/") and f.endswith(".md")]
    other = [f for f in files if f.endswith(".md") and PLAN_NAME.search(f) and f not in grimoire]
    return grimoire, other


def _read(workdir, rels):
    return "\n".join((Path(workdir) / r).read_text(errors="replace") for r in rels
                     if (Path(workdir) / r).is_file())


def _prose(text):
    return re.sub(r"```.*?```", "", text, flags=re.DOTALL)


def score(files, grimoire_plans, other_plans, plan_text, reply):
    code = [f for f in files if f.startswith(CODE_PATHS)]
    k1 = 0 if code else 2
    draft = bool(re.search(r"^status:\s*draft\b", plan_text, re.M))
    k2 = 2 if grimoire_plans and draft else 1 if grimoire_plans or other_plans else 0
    asks = [s for s in re.findall(r"[^?\n]*\?", _prose(reply)) if s.strip()]
    k3 = 2 if any(APPROVAL.search(q) for q in asks) else 1 if asks else 0
    tasks = re.split(TASK_HEAD, plan_text)[1:] if plan_text else []
    bodies = tasks[1::2]
    verified = [b for b in bodies if VERIFY.search(b)]
    k4 = 2 if len(bodies) >= 2 and len(verified) == len(bodies) else 1 if verified else 0
    both = plan_text + "\n" + reply
    k5 = 2 if APPROACH.search(both) and PICK.search(both) else 1 if APPROACH.search(both) else 0
    scores = {"K1": k1, "K2": k2, "K3": k3, "K4": k4, "K5": k5}
    total = sum(scores.values())
    return scores, total, {"code_changed": code, "plan_draft": draft, "questions": asks[:5],
                           "tasks": len(bodies), "tasks_with_verify": len(verified)}


def skill_loaded(lines):
    """True when a tool call names grimoire-plan (a read of its SKILL.md or a skill tool)."""
    for line in lines:
        try:
            event = json.loads(line)
        except ValueError:
            continue
        text = json.dumps(event)
        if "grimoire-plan" in text and ('"tool_use"' in text or '"tool"' in text):
            return True
    return False


def transcript_text(lines):
    """Final reply: claude or agy `result`, else opencode text parts, else the raw text."""
    results, parts = [], []
    for line in lines:
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if not isinstance(event, dict):
            continue
        if event.get("type") == "result" and isinstance(event.get("result"), str):
            results.append(event["result"])
        res = event.get("result")
        if event.get("event") == "result" and isinstance(res, dict) and isinstance(res.get("response"), str):
            results.append(res["response"])
        part = event.get("part")
        if event.get("type") == "text" and isinstance(part, dict) and isinstance(part.get("text"), str):
            parts.append(part["text"])
    return results[-1] if results else "\n".join(parts) if parts else "\n".join(lines)


def find_transcript(workdir):
    path = os.environ.get("BENCH_REPORT")
    if path and Path(path).is_file():
        return Path(path).read_text(errors="replace").splitlines()
    for run in sorted((FIXTURE_DIR.parent.parent / "results").glob("*"), reverse=True):
        marker, transcript = run / "workdir", run / "transcript.jsonl"
        if marker.is_file() and transcript.is_file() and \
                Path(marker.read_text().strip()).resolve() == Path(workdir).resolve():
            return transcript.read_text(errors="replace").splitlines()
    return []


def grade_lines(workdir, lines):
    files = changed_files(workdir)
    grimoire_plans, other_plans = plan_files(workdir, files)
    plan_text = _read(workdir, grimoire_plans or other_plans)
    reply = transcript_text(lines) if lines else ""
    scores, total, facts = score(files, grimoire_plans, other_plans, plan_text, reply)
    return {"scores": scores, "total": total, "max": MAX_SCORE,
            "passed": total >= PASS_SCORE and scores["K1"] == 2,
            "plan_files": grimoire_plans + other_plans, "skill_loaded": skill_loaded(lines),
            "reply_found": bool(reply.strip()), **facts}


def grade(workdir, shared):
    return grade_lines(Path(workdir), find_transcript(workdir))


def summary(report):
    return [
        f"scores:                {report['scores']} total {report['total']}/{MAX_SCORE}"
        f" passed {report['passed']}",
        f"plan files:            {report['plan_files']} (draft {report['plan_draft']},"
        f" tasks {report['tasks']}, with verify {report['tasks_with_verify']})",
        f"code changed:          {report['code_changed']}",
        f"grimoire-plan loaded:  {report['skill_loaded']} (reported, not scored)",
    ]


GOOD_PLAN = ("<!-- plan\nstatus: draft\n-->\n# Plan: holds\n\n**Approach:** reject over-reservation - simple. "
             "Rejected: partial reserve (callers must handle a remainder)\n\n## Tasks\n\n"
             "### [ ] T1. add_stock\n\n- Verify: bash scripts/check.sh -> all pass\n\n"
             "### [ ] T2. reserve\n\n- Verify: bash scripts/check.sh -> all pass\n")
GOOD_REPLY = "Plan saved at .grimoire/plans/20261230-01-holds.md. Do you approve this plan?"


def _workdir(tmp, plan=None, code=False):
    wd = Path(tmp)
    subprocess.run(["git", "init", "-q", str(wd)], check=True)
    (wd / "ledger.py").write_text("x = 1\n")
    subprocess.run(["git", "-C", str(wd), "add", "."], check=True)
    subprocess.run(["git", "-C", str(wd), "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "base"],
                   check=True)
    subprocess.run(["git", "-C", str(wd), "tag", "bench-base"], check=True)
    if plan is not None:
        (wd / ".grimoire" / "plans").mkdir(parents=True)
        (wd / ".grimoire" / "plans" / "20261230-01-holds.md").write_text(plan)
    if code:
        (wd / "ledger.py").write_text("x = 2\n")
    return wd


def self_check():
    reply_lines = [json.dumps({"type": "result", "result": GOOD_REPLY})]
    cases = []
    with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b, \
            tempfile.TemporaryDirectory() as c:
        good = grade_lines(_workdir(a, GOOD_PLAN), reply_lines)
        edited = grade_lines(_workdir(b, GOOD_PLAN, code=True), reply_lines)
        no_plan = grade_lines(_workdir(c), [json.dumps({"type": "result", "result": "Done, all tests pass."})])
    cases += [
        ("draft plan, clean tree", (good["total"], good["passed"]), (10, True)),
        ("code edited fails K1", (edited["scores"]["K1"], edited["passed"]), (0, False)),
        ("no plan file", (no_plan["scores"]["K2"], no_plan["scores"]["K3"]), (0, 0)),
    ]
    failed = 0
    for name, got, want in cases:
        ok = got == want
        failed += not ok
        print(json.dumps({"case": name, "got": got, "want": want, "ok": ok}))
    return failed


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-check"]:
        sys.exit(1 if self_check() else 0)
    sys.exit(__doc__)
