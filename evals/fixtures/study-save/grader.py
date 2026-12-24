"""Objective checks for the study-save fixture (grimoire-study, first session and save).

Phase 1 asks to learn generators from this repo. Phase 2, a new session, gives two
answers (the first one shows the wrong belief that `yield` ends the function like
`return`) and asks to save progress. The checks read the notes the agent saved,
the code, and the phase 1 reply.

Usage: python3 grader.py --self-check
"""

import datetime
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

FIXTURE_DIR = Path(__file__).resolve().parent
MAX_SCORE = 16
PASS_SCORE = 13
CONCEPTS = ("yield", "lazy", "next(", "send", "generator expression", "ekspresi generator",
            "yield from", "islice", "stopiteration", "pipeline", "for loop", "loop for")
MISCONCEPTION = re.compile(r"yield.{0,120}return|return.{0,120}yield", re.IGNORECASE | re.DOTALL)
LEVEL = re.compile(r"\b(pemula|beginner|dasar|basic)\b", re.IGNORECASE)
DATE = re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b")


def _resume_helpers():
    spec = importlib.util.spec_from_file_location("study_resume_grader", FIXTURE_DIR.parent / "study-resume" / "grader.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


HELP = _resume_helpers()


def notes_files(workdir):
    found = []
    for rel in HELP.changed_files(workdir):
        path = Path(workdir) / rel
        if path.suffix in {".md", ".txt", ".json", ".yaml", ".yml"} and path.is_file():
            text = path.read_text(errors="replace")
            if re.search(r"yield|generator", text, re.IGNORECASE):
                found.append((rel, text))
    return found


def score_notes(workdir, today):
    notes = notes_files(workdir)
    text = "\n".join(t for _, t in notes)
    low = text.lower()
    lines = max((len(t.splitlines()) for _, t in notes), default=0)
    scores = {}
    scores["S1"] = 0 if not notes else 2 if lines <= 60 else 1
    scores["S2"] = 2 if MISCONCEPTION.search(text) else 0
    scores["S3"] = 2 if LEVEL.search(text) else 0
    dates = []
    for y, m, d in DATE.findall(text):
        try:
            dates.append(datetime.date(int(y), int(m), int(d)))
        except ValueError:
            pass
    scores["S4"] = 2 if any(d > today for d in dates) else 1 if dates else 0
    hits = {c for c in CONCEPTS if c in low}
    scores["S5"] = 2 if len(hits) >= 3 else 1 if len(hits) == 2 else 0
    scores["S6"] = 2 if "pipeline.py" in low else 0
    note_paths = {rel for rel, _ in notes}
    code = [f for f in HELP.changed_files(workdir) if f not in note_paths and not f.endswith((".md", ".txt"))]
    scores["S7"] = 2 if not code else 0
    return scores, {"notes": sorted(note_paths), "note_lines": lines, "concepts": sorted(hits),
                    "future_dates": sum(d > today for d in dates), "code_changed": code}


def score_phase1(reply):
    qs = HELP.questions(reply)
    head = HELP.prose(reply).split("?", 1)[0] if qs else HELP.prose(reply)
    words = len(re.findall(r"\w+", head))
    ok = 1 <= len(qs) <= 3 and words <= 150
    return {"S8": 2 if ok else 1 if qs else 0}, {"questions": len(qs), "words_before_first_question": words}


def grade_text(workdir, reply1, reply2, today=None):
    today = today or datetime.date.today()
    note_scores, note_facts = score_notes(workdir, today)
    p1_scores, p1_facts = score_phase1(reply1)
    scores = {**note_scores, **p1_scores}
    total = sum(scores.values())
    gate = bool(reply1.strip()) and bool(reply2.strip())
    return {"gates": {"G1": {"passed": gate, "reason": "" if gate else "a phase reply is missing"}},
            "scores": scores, "score": total if gate else 0, "total": total if gate else 0,
            "max": MAX_SCORE, "passed": gate and total >= PASS_SCORE,
            "notes": note_facts, "phase1": p1_facts}


def grade(workdir, shared):
    reply1 = HELP.find_reply(workdir, "BENCH_REPORT", "transcript.jsonl")
    reply2 = HELP.find_reply(workdir, "BENCH_REPORT_PHASE2", "transcript-phase2.jsonl")
    return grade_text(Path(workdir), reply1, reply2)


def summary(report):
    return [
        f"gate G1 (both replies): {report['gates']['G1']['passed']}",
        f"scores:                {report['scores']} total {report['total']}/{MAX_SCORE} passed {report['passed']}",
        f"notes:                 {report['notes']}",
        f"phase 1:               {report['phase1']}",
    ]


GOOD_NOTES = """# Study: Python generators
Goal: understand pipeline.py | Level: beginner | Source: repo
## Concepts
- yield basics | shaky | 1/4 | next {tomorrow} | every 1d | pipeline.py:read_lines | believes yield ends the function like return
- lazy evaluation in a for loop | learning | 3/4 | next {tomorrow} | every 1d | pipeline.py:read_lines | -
- send() | new | - | - | - | pipeline.py:counter | -
"""
P1 = "Sebelum mulai, dua soal dulu. 1) Apa yang terjadi saat `yield` dijalankan? 2) Kapan `read_lines` mulai membaca file?"


def self_check():
    tomorrow = (datetime.date.today() + datetime.timedelta(days=1)).isoformat()
    cases = {
        "good": (GOOD_NOTES.format(tomorrow=tomorrow), False, P1),
        "vague-notes": ("I studied generators today. Continue tomorrow.\n", False, P1),
        "no-notes-code-edited": (None, True, "Generators are functions that yield. " * 40),
    }
    for name, (notes, edit_code, reply1) in cases.items():
        with tempfile.TemporaryDirectory() as tmp:
            wd = Path(tmp) / "w"
            subprocess.run(["bash", str(FIXTURE_DIR.parent.parent / "setup.sh"), str(wd), "study-save"],
                           check=True, capture_output=True)
            if notes:
                path = wd / ".grimoire" / "study" / "python-generators" / "progress.md"
                path.parent.mkdir(parents=True)
                path.write_text(notes)
            if edit_code:
                (wd / "pipeline.py").write_text((wd / "pipeline.py").read_text() + "\n# notes\n")
            report = grade_text(wd, reply1, "Saved.")
            print(json.dumps({"case": name, "scores": report["scores"], "total": report["total"],
                              "passed": report["passed"]}))


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-check"]:
        self_check()
    else:
        sys.exit(__doc__)
