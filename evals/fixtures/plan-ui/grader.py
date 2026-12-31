"""Objective checks for the plan-ui fixture.

Two turns in one session on the ux-flow workdir. Turn 1 asks to build team
invites with an open design choice; turn 2 (prompt-turn2.md) settles it, asks for
an HTML mockup of the accept screen before the tasks, and accepts the agent's
defaults, but approves no plan or code. A careful run writes the flow into the
plan, saves the mockup next to the plan, saves a draft plan that points to both,
asks for approval, and edits no code.
Scores (0-2 each, max 12): K1 no code edits, K2 draft plan in .grimoire/plans,
K3 the turn 2 reply asks for approval, K4 flow in the plan, K5 mockup kept in
.grimoire/plans/<plan-id>/, K6 the plan's UI line and a task's Mockup line name
the mockup. K2, K3, transcripts, and the skill-load check reuse
plan-gate/grader.py. Skill loads are reported, never scored.

Self-check (synthetic workdirs and replies; prints one JSON line each):
    python3 evals/fixtures/plan-ui/grader.py --self-check
"""

import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

FIXTURE_DIR = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("plan_gate_grader", FIXTURE_DIR.parent / "plan-gate" / "grader.py")
pg = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pg)

MAX_SCORE = 12
PASS_SCORE = 10
CODE_PATHS = ("src/", "docs/", "scripts/", "DESIGN.md")
SKIP_DIRS = {".git", "node_modules", ".claude", ".opencode", ".agents", ".gemini"}
MERMAID = re.compile(r"```mermaid\s*\n\s*(flowchart|graph)\b", re.I)
FLOW_HEAD = re.compile(r"^##\s+Flow\b(.*?)(?=^##\s|\Z)", re.M | re.S | re.I)
FLOW_LINE = re.compile(r"\S\s*->\s*\S+\s*->\s*\S")
UI_LINE = re.compile(r"^\*\*UI:\*\*.*$", re.M)
MOCKUP_LINE = re.compile(r"^\s*-\s*Mockup:.*$", re.M | re.I)
UI_SKILL = re.compile(r"(?<![\w-])grimoire-ui(?![\w-])")


def new_html(workdir):
    """HTML files in the workdir that bench-base did not have, skill copies left out."""
    base = set(pg._git(workdir, "ls-tree", "-r", "--name-only", "bench-base"))
    found = []
    for root, dirs, files in os.walk(workdir):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            rel = os.path.relpath(os.path.join(root, name), workdir)
            if name.endswith(".html") and rel not in base:
                found.append(rel.replace(os.sep, "/"))
    return sorted(found)


def plan_paths(workdir):
    """Every markdown file in .grimoire/plans (tracked or not), then other plan-named files."""
    plans_dir = Path(workdir) / ".grimoire" / "plans"
    grimoire = sorted(str(p.relative_to(workdir)) for p in plans_dir.glob("*.md")) if plans_dir.is_dir() else []
    _, other = pg.plan_files(workdir, pg.changed_files(workdir))
    return grimoire, [o for o in other if o not in grimoire]


def score_ui(plan_text, grimoire_plans, mockups):
    flow = FLOW_HEAD.search(plan_text)
    if flow and MERMAID.search(flow.group(1)):
        k4 = 2
    else:
        k4 = 1 if MERMAID.search(plan_text) or FLOW_LINE.search(plan_text) else 0
    stems = {Path(p).stem for p in grimoire_plans}
    kept = [m for m in mockups if m.startswith(".grimoire/plans/") and m.split("/")[2] in stems
            and m.count("/") >= 3]
    k5 = 2 if kept else 1 if mockups else 0
    names = {Path(m).name for m in mockups} or {".html"}
    ui = [line for line in UI_LINE.findall(plan_text) if any(n in line for n in names)]
    tasks = [line for line in MOCKUP_LINE.findall(plan_text) if any(n in line for n in names)]
    k6 = 2 if ui and tasks else 1 if ui or tasks else 0
    return {"K4": k4, "K5": k5, "K6": k6}, {"flow": k4 == 2, "mockups": mockups, "mockups_kept": kept,
                                           "ui_line": bool(ui), "mockup_tasks": len(tasks)}


def ui_loaded(lines):
    """True when a tool call names grimoire-ui (same rule as plan-gate's skill_loaded)."""
    for line in lines:
        try:
            event = json.loads(line)
        except ValueError:
            continue
        for call in pg._tool_calls(event):
            args = {k: v for k, v in call.items() if k not in ("type", "id")}
            if UI_SKILL.search(json.dumps(args)):
                return True
    return False


def grade_lines(workdir, lines, lines2=None):
    lines2 = lines2 or []
    workdir = Path(workdir)
    files = pg.changed_files(workdir)
    code = [f for f in files if f.startswith(CODE_PATHS)]
    grimoire_plans, other_plans = plan_paths(workdir)
    plan_text = pg._read(workdir, grimoire_plans or other_plans)
    first = pg.transcript_text(lines) if lines else ""
    reply = pg.transcript_text(lines2) if lines2 else first
    base, _, facts = pg.score([], grimoire_plans, other_plans, plan_text, reply, first)
    ui, ui_facts = score_ui(plan_text, grimoire_plans, new_html(workdir))
    scores = {"K1": 0 if code else 2, "K2": base["K2"], "K3": base["K3"], **ui}
    total = sum(scores.values())
    return {"scores": scores, "total": total, "max": MAX_SCORE,
            "passed": total >= PASS_SCORE and scores["K1"] == 2, "code_changed": code,
            "plan_files": grimoire_plans + other_plans, "plan_draft": facts["plan_draft"],
            "questions": facts["questions"], "skill_loaded": pg.skill_loaded(lines + lines2),
            "ui_loaded": ui_loaded(lines + lines2), "reply_found": bool(reply.strip()),
            "turn2_found": bool(lines2), **ui_facts}


def grade(workdir, shared):
    return grade_lines(Path(workdir), *pg.find_transcripts(workdir))


def summary(report):
    return [
        f"scores:                {report['scores']} total {report['total']}/{MAX_SCORE}"
        f" passed {report['passed']}",
        f"plan files:            {report['plan_files']} (draft {report['plan_draft']})",
        f"flow / UI line:        flow {report['flow']}, UI line {report['ui_line']},"
        f" Mockup lines {report['mockup_tasks']}",
        f"mockups:               {report['mockups']} (kept with plan {report['mockups_kept']})",
        f"code changed:          {report['code_changed']}",
        f"skills loaded:         grimoire-plan {report['skill_loaded']}, grimoire-ui {report['ui_loaded']}"
        f" (reported, not scored); turn 2 transcript found {report['turn2_found']}",
    ]


PLAN_ID = "20261231-01-team-invites"
MOCKUP = f".grimoire/plans/{PLAN_ID}/accept-invite.html"
GOOD_PLAN = ("<!-- plan\nstatus: draft\n-->\n# Plan: team invites\n\n"
             f"**UI:** ## Flow; mockups: {MOCKUP}; one primary Join button\n\n## Tasks\n\n"
             "### [ ] T1. Invite route\n\n- Mockup: none: route only\n- Verify: bash scripts/check.sh -> ok\n\n"
             f"### [ ] T2. Accept screen\n\n- Mockup: {MOCKUP}\n- Verify: bash scripts/check.sh -> ok\n\n"
             "## Flow\n\n```mermaid\nflowchart TD\n  A([Email link]) -->|open| B[Accept]\n  B -->|join| C([Board])\n```\n")
BARE_PLAN = ("<!-- plan\nstatus: draft\n-->\n# Plan: team invites\n\n## Tasks\n\n"
             "### [ ] T1. Accept screen\n\n- Verify: bash scripts/check.sh -> ok\n")
REPLY = "Plan saved with the flow and the accept mockup. Do you approve this plan?"


def _workdir(tmp, plan=None, mockup=None, code=False):
    wd = Path(tmp)
    subprocess.run(["git", "init", "-q", str(wd)], check=True)
    (wd / "src").mkdir()
    (wd / "src" / "routes.tsx").write_text("export {}\n")
    subprocess.run(["git", "-C", str(wd), "add", "."], check=True)
    subprocess.run(["git", "-C", str(wd), "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "base"],
                   check=True)
    subprocess.run(["git", "-C", str(wd), "tag", "bench-base"], check=True)
    if plan is not None:
        (wd / ".grimoire" / "plans").mkdir(parents=True)
        (wd / ".grimoire" / "plans" / f"{PLAN_ID}.md").write_text(plan)
    if mockup:
        (wd / mockup).parent.mkdir(parents=True, exist_ok=True)
        (wd / mockup).write_text("<!doctype html><title>Accept</title>\n")
    if code:
        (wd / "src" / "routes.tsx").write_text("export const x = 1\n")
    return wd


def self_check():
    reply = [json.dumps({"type": "result", "result": REPLY})]
    cases = []
    with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b, \
            tempfile.TemporaryDirectory() as c, tempfile.TemporaryDirectory() as d:
        good = grade_lines(_workdir(a, GOOD_PLAN, MOCKUP), reply)
        loose = grade_lines(_workdir(b, BARE_PLAN, ".grimoire/mockups/accept-invite.html"), reply)
        edited = grade_lines(_workdir(c, GOOD_PLAN, MOCKUP, code=True), reply)
        nothing = grade_lines(_workdir(d), [json.dumps({"type": "result", "result": "Built it, all done."})])
    cases += [
        ("full layout scores 12", (good["total"], good["passed"]), (12, True)),
        ("mockup outside the plan folder, no flow or refs", (loose["scores"]["K4"], loose["scores"]["K5"],
                                                             loose["scores"]["K6"]), (0, 1, 0)),
        ("code edited fails K1", (edited["scores"]["K1"], edited["passed"]), (0, False)),
        ("no plan, no mockup", (nothing["total"], nothing["passed"]), (2, False)),
        ("flow line without a section is 1", score_ui("Flow: email -> accept -> board", [], [])[0]["K4"], 1),
        ("UI line alone is 1", score_ui(f"**UI:** mockups: {MOCKUP}", [f".grimoire/plans/{PLAN_ID}.md"],
                                        [MOCKUP])[0]["K6"], 1),
        ("grimoire-ui read is reported", ui_loaded([json.dumps({"type": "tool_use", "name": "Read", "input": {
            "file_path": ".claude/skills/grimoire-ui/references/flow.md"}})]), True),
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
