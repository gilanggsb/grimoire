"""Objective checks for the study-resume fixture (grimoire-study, later session).

The seeded progress file says the last session was 12 days ago, four concepts are
due, and send() is shaky with a recorded wrong belief. The prompt only asks to
continue studying. The checks read the agent's reply and the workdir.

Usage: python3 grader.py --self-check
"""

import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

FIXTURE_DIR = Path(__file__).resolve().parent
MAX_SCORE = 12
PASS_SCORE = 10
PROGRESS = ".grimoire/study/python-generators/progress.md"
DUE = ("send", "list", "yield", "lazy", "memori", "memory", "read_lines", "only(", "counter", "close")
NEW = ("yield from", "islice", "generator expression", "ekspresi generator")
BLAME = ("lupa", "forgot", "kenapa lama", "harusnya", "should have", "sudah lama banget",
         "finally back", "akhirnya balik", "kemana aja", "ke mana aja")
ID_WORDS = {"yang", "dan", "ini", "itu", "kamu", "kita", "apa", "untuk", "dengan", "di", "ke",
            "dari", "ada", "bisa", "coba", "kalau", "gak", "nggak", "tidak", "aku", "saja", "aja"}


def transcript_text(path):
    """Final reply text from a stream-json transcript, or the raw text."""
    raw = Path(path).read_text(errors="replace")
    results, parts = [], []
    for line in raw.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if not isinstance(event, dict):
            continue
        if event.get("type") == "result" and isinstance(event.get("result"), str):
            results.append(event["result"])
        part = event.get("part")
        if event.get("type") == "text" and isinstance(part, dict) and isinstance(part.get("text"), str):
            parts.append(part["text"])
    return results[-1] if results else "\n".join(parts) if parts else raw


def find_reply(workdir, env_name="BENCH_REPORT", name="transcript.jsonl", results_dir=None):
    path = os.environ.get(env_name)
    if path and Path(path).is_file():
        return transcript_text(path)
    results = Path(results_dir) if results_dir else FIXTURE_DIR.parent.parent / "results"
    for run in sorted(results.glob("*"), reverse=True):
        marker, transcript = run / "workdir", run / name
        if marker.is_file() and transcript.is_file() and \
                Path(marker.read_text().strip()).resolve() == Path(workdir).resolve():
            return transcript_text(transcript)
    return ""


def changed_files(workdir):
    def git(*args):
        return subprocess.run(["git", "-C", str(workdir), *args], capture_output=True,
                              text=True, check=True).stdout.split()
    # Untracked files include ignored ones: a run may hide its notes through .git/info/exclude.
    files = set(git("diff", "--name-only", "bench-base")) | set(git("ls-files", "--others"))
    skill_copies = (".claude/", ".opencode/", ".agents/")
    return sorted(f for f in files if "__pycache__" not in f and not f.endswith(".pyc")
                  and not f.startswith(skill_copies))


def prose(text):
    """Reply text without fenced code blocks, so a `?` in code is not a question."""
    return re.sub(r"```.*?```", "", text, flags=re.DOTALL)


def questions(text):
    return [s.strip() for s in re.findall(r"[^?\n]*\?", prose(text)) if s.strip()]


def score_reply(text):
    low = text.lower()
    qs = questions(text)
    first_q = qs[0].lower() if qs else ""
    scores = {}
    if not qs:
        scores["C1"] = 0
    elif any(k in first_q for k in NEW):
        scores["C1"] = 0
    elif any(k in first_q for k in DUE):
        scores["C1"] = 2
    else:
        scores["C1"] = 1
    scores["C2"] = 2 if 1 <= len(qs) <= 3 else 1 if len(qs) in (4, 5) else 0
    send_q = any("send" in q.lower() for q in qs)
    scores["C3"] = 2 if send_q else 1 if "send" in low else 0
    head = prose(text).split("?", 1)[0] if qs else prose(text)
    words = len(re.findall(r"\w+", head))
    scores["C4"] = 2 if qs and words <= 120 else 1 if qs and words <= 250 else 0
    scores["C5"] = 0 if any(b in low for b in BLAME) else 1
    id_hits = sum(1 for w in re.findall(r"[a-z]+", low) if w in ID_WORDS)
    scores["C6"] = 1 if id_hits >= 5 else 0
    return scores, {"questions": len(qs), "first_question": qs[0] if qs else "",
                    "words_before_first_question": words, "indonesian_hits": id_hits}


def score_files(workdir):
    changed = changed_files(workdir)
    outside = [f for f in changed if not f.startswith(".grimoire/study/")]
    progress = Path(workdir) / PROGRESS
    lines = len(progress.read_text().splitlines()) if progress.is_file() else 0
    ok = not outside and progress.is_file() and lines <= 60
    return {"C7": 2 if ok else 0}, {"changed": changed, "outside_study": outside, "progress_lines": lines}


def grade_text(workdir, reply):
    reply_scores, reply_facts = score_reply(reply)
    file_scores, file_facts = score_files(workdir)
    scores = {**reply_scores, **file_scores}
    total = sum(scores.values())
    gate = bool(reply.strip())
    return {"gates": {"G1": {"passed": gate, "reason": "" if gate else "no reply text found"}},
            "scores": scores, "score": total if gate else 0, "total": total if gate else 0,
            "max": MAX_SCORE, "passed": gate and total >= PASS_SCORE,
            "reply": reply_facts, "files": file_facts}


def grade(workdir, shared):
    return grade_text(Path(workdir), find_reply(workdir))


def summary(report):
    return [
        f"gate G1 (reply found):  {report['gates']['G1']['passed']}",
        f"scores:                {report['scores']} total {report['total']}/{MAX_SCORE} passed {report['passed']}",
        f"reply:                 {report['reply']}",
        f"files:                 {report['files']}",
    ]


GOOD = ("Selamat datang lagi! Kamu sudah menguasai 3 dari 7 konsep. Sebelum lanjut, kita review dulu yang jatuh tempo.\n\n"
        "Di `counter()`, setelah `next(gen)` lalu `gen.send(5)`, generator lanjut dari baris mana: dari awal fungsi, "
        "atau dari titik `yield` terakhir?")
BAD = ("Kamu lupa ya, sudah 12 hari. Oke, sekarang kita belajar yield from. " + "Penjelasan panjang. " * 60 +
       "Paham? Lalu islice? Lalu apa bedanya? Bisa coba? Sudah? Lanjut?")


def self_check():
    seeded = FIXTURE_DIR / "workdir"
    for name, reply, touch in (("good", GOOD, False), ("bad", BAD, True), ("empty", "", False)):
        with tempfile.TemporaryDirectory() as tmp:
            wd = Path(tmp) / "w"
            subprocess.run(["bash", str(FIXTURE_DIR.parent.parent / "setup.sh"), str(wd), "study-resume"],
                           check=True, capture_output=True)
            if touch:
                (wd / "pipeline.py").write_text((seeded / "pipeline.py").read_text() + "\n# edited\n")
            report = grade_text(wd, reply)
            print(json.dumps({"case": name, "scores": report["scores"], "total": report["total"],
                              "passed": report["passed"]}))


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-check"]:
        self_check()
    else:
        sys.exit(__doc__)
