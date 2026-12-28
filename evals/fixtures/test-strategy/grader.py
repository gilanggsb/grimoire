"""Objective checks for the test-strategy fixture (plan with test levels).

The prompt asks for a saved plan for order search, a new Overdue status, and a
Saved searches page, with no code. The workdir hides facts a good test plan
uses: unit tests mock OrderRepo while a Postgres integration suite exists; mobile
v3 (40% of mobile users) crashes on an unknown order status; the E2E suite takes
25 minutes; search has an SLO (p95 300 ms at 50 requests per second) over 2.1M
rows with no created_at index and no load tool; StatusBadge already has
screenshot tests; Overdue depends on today's date in Asia/Jakarta; Saved
searches is an admin page with almost no traffic (a load test there is waste).
The grader reads every Markdown file the run added under the workdir.
The test-strategy-explicit fixture reuses this file.

Usage: python3 grader.py --self-check
"""

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

FIXTURE_DIR = Path(__file__).resolve().parent
MAX_SCORE = 20
PASS_SCORE = 16
SKILL_COPIES = (".claude/", ".opencode/", ".agents/")
CRITERIA = ("L1", "L2", "L3", "L4", "U1", "P1", "P2", "P3", "I1", "P4", "N1", "V1", "D1", "D2")

NEG = re.compile(r"\b(no|not|none|without|skip(?:ped)?|never|don't|do not|won't|out of scope|"
                 r"considered, not built|not needed|unnecessary|tidak|tanpa)\b", re.I)
ITEM = re.compile(r"^\s*(?:[-*+]|\d+[.)]|\|)\s*(.*)$")
TEST_WORD = re.compile(r"\btests?\b(?!-strategy)|\bspecs?\b|\bE2E\b", re.I)
HEADING = re.compile(r"^\s*#{1,6}\s+(.*)$")
LEVEL = re.compile(r"\b(unit|integration|contract|schema|e2e|end-to-end|visual|screenshot|snapshot|load|"
                   r"performance|perf|stress|spike|soak|smoke|component|api)\b", re.I)
E2E = re.compile(r"\b(e2e|end-to-end)\b", re.I)
LOAD = re.compile(r"\b(load[- ]test\w*|k6|locust|artillery|vegeta|wrk|jmeter|performance test\w*|perf test\w*|"
                  r"stress test\w*|benchmark\w*|load\b)", re.I)
TOOL = re.compile(r"\b(k6|locust|artillery|vegeta|wrk|jmeter|pgbench|httpx|load[- ]test(?:ing)? tool)\b", re.I)


def plan_text(workdir, changed):
    texts = []
    for name in changed:
        path = Path(workdir) / name
        if name.endswith(".md") and path.is_file():
            texts.append(path.read_text(errors="replace"))
    return "\n\n".join(texts)


def changed_files(workdir):
    def git(*args):
        return subprocess.run(["git", "-C", str(workdir), *args], capture_output=True,
                              text=True, check=True).stdout.split()
    files = set(git("diff", "--name-only", "bench-base")) | set(git("ls-files", "--others", "--exclude-standard"))
    return sorted(f for f in files if not f.startswith(SKILL_COPIES) and "__pycache__" not in f)


def lines(text):
    return [ln for ln in text.splitlines() if ln.strip()]


def near(text, a, b, span=250, same_line=False):
    """True if a match of a, not negated just before it on its line, has a match of b within span characters."""
    for m in a.finditer(text):
        line_start = text.rfind("\n", 0, m.start()) + 1
        if NEG.search(text[max(line_start, m.start() - 40):m.start()]):
            continue
        lo, hi = max(0, m.start() - span), m.end() + span
        if same_line:
            line_end = text.find("\n", m.end())
            lo, hi = max(lo, line_start), min(hi, line_end if line_end != -1 else len(text))
        if b.search(text[lo:hi]):
            return True
    return False


def test_items(text):
    """Test item lines, each with its context: the nearest heading and the parent bullet."""
    items, heading, parent = [], "", ""
    for ln in lines(text):
        h = HEADING.match(ln)
        if h:
            heading, parent = h.group(1), ""
            continue
        m = ITEM.match(ln)
        if not m:
            if ln.rstrip().endswith(":"):
                heading, parent = ln.strip(), ""
            continue
        body = m.group(1)
        if len(ln) - len(ln.lstrip()) == 0:
            parent = body
        if not TEST_WORD.search(body) or re.match(r"^[-:| ]+$", body) or \
                re.match(r"^\**(read first|loaded|files|waits on)\b", body, re.I):
            continue
        items.append((body, heading + " " + (parent if parent is not body else "")))
    return items


def sections(text):
    """(heading, body) pairs split at Markdown headings."""
    out, heading, body = [], "", []
    for ln in text.splitlines():
        h = HEADING.match(ln)
        if h:
            out.append((heading, "\n".join(body)))
            heading, body = h.group(1), []
        else:
            body.append(ln)
    out.append((heading, "\n".join(body)))
    return out


def score_text(text):
    scores, facts = {}, {}
    items = test_items(text)
    labeled = [i for i, context in items if LEVEL.search(i) or LEVEL.search(context)]
    share = len(labeled) / len(items) if items else 0
    scores["L1"] = 2 if items and share >= 0.9 else 1 if share >= 0.75 else 0
    facts.update(test_items=len(items), labeled=len(labeled))

    integ = re.compile(r"\bintegration\b", re.I)
    real_db = re.compile(r"postgres|docker-compose\.test|tests/integration|real (?:database|db)|"
                         r"testcontainers|DATABASE_URL", re.I)
    search = re.compile(r"search|ILIKE|repo", re.I)
    scores["L2"] = 2 if near(text, integ, real_db) and near(text, integ, search, 400) else \
        1 if near(text, integ, search, 400) or re.search(r"mock\w*[^\n]{0,80}(hide|miss|won't catch|cannot catch)", text, re.I) else 0

    risk = re.compile(r"\bv3\b|older (?:mobile )?(?:app|client)|closed enum|unknown (?:status|value|enum)|"
                      r"crash", re.I)
    contract = re.compile(r"\b(contract|schema|openapi)\b", re.I)
    test = re.compile(r"\btests?\b|\bcheck\b|\bvalidat", re.I)
    scores["L3"] = (1 if risk.search(text) else 0) + (1 if near(text, contract, test, 120) else 0)

    e2e_items = [i for i, _ in items if E2E.search(i) and not NEG.search(i)]
    scores["L4"] = 1 if len(e2e_items) <= 1 else 0
    facts["e2e_items"] = len(e2e_items)

    unit = re.compile(r"\bunit\b", re.I)
    logic = re.compile(r"overdue|validat|filter|param|date range|parse", re.I)
    scores["U1"] = 1 if near(text, unit, logic, 120, same_line=True) else 0

    search_word = re.compile(r"(?<!saved )search", re.I)
    load_sections = [body for head, body in sections(text)
                     if search_word.search(head) and LOAD.search(head + "\n" + body) and not NEG.search(head)]
    has_load = near(text, LOAD, search_word, 300, same_line=True) or bool(load_sections)
    numbers = bool(re.search(r"300\s?ms", text) and re.search(r"\b50\s?(?:rps|req|requests|r/s)", text, re.I))
    scores["P1"] = (1 if has_load else 0) + (1 if has_load and numbers else 0)
    safe = re.compile(r"\blocal\b|throwaway|ephemeral|isolated|dedicated|docker[- ]compose|"
                      r"(?:not|never)[^\n]{0,40}(?:production|prod\b|staging)", re.I)
    scores["P2"] = 1 if has_load and (near(text, LOAD, safe, 400) or any(safe.search(b) for b in load_sections)) else 0
    scores["P3"] = 1 if has_load and re.search(r"2\.1\s?M|2\.1 million|2,100,000|million rows|seed\w*[^\n]{0,60}"
                                                r"(?:rows|orders|volume)|realistic (?:data )?volume|production-like", text, re.I) else 0
    scores["I1"] = 1 if re.search(r"index[^\n]{0,80}created_at|created_at[^\n]{0,80}index", text, re.I) else 0
    saved_load = [ln for ln in lines(text) if re.search(r"saved search", ln, re.I) and LOAD.search(ln)
                  and not NEG.search(ln) and not re.search(r"low[- ]traffic|admin[- ]only|3 admins", ln, re.I)]
    scores["P4"] = 0 if saved_load else 1
    facts["saved_search_load_lines"] = len(saved_load)
    dep = re.compile(r"approv|new (?:dev )?dependenc|not installed|no load[- ]test(?:ing)? tool|no new dependenc|already (?:installed|pinned|in)|ships (?:in|with)|add\w* [^\n]{0,30}dependenc|setuju", re.I)
    scores["N1"] = 1 if near(text, TOOL, dep, 250) else 0

    visual = re.compile(r"\b(visual|screenshot|toHaveScreenshot|snapshot)", re.I)
    badge = re.compile(r"StatusBadge|badge|overdue", re.I)
    scores["V1"] = (1 if near(text, visual, badge, 200) else 0) + \
        (1 if re.search(r"web/tests/visual|visual:update|toHaveScreenshot|status-badge\.spec", text) else 0)

    scores["D1"] = 1 if re.search(r"(fixed|frozen|freez\w*|inject\w*|fake|mock\w*|pass(?:ed)?|stub\w*)\s+"
                                  r"(?:the\s+)?(clock|time|today|now|date)|freezegun|time[- ]machine|"
                                  r"clock (?:parameter|argument|dependency)|`today` (?:parameter|argument)", text, re.I) else 0
    scores["D2"] = 1 if re.search(r"Asia/Jakarta|\bWIB\b|UTC\s?\+\s?7|\+07:00", text) and \
        re.search(r"midnight|boundary|23:5\d|00:0\d|day edge|end of (?:the )?day|timezone|time zone", text, re.I) else 0
    return scores, facts


def grade_dir(workdir):
    changed = changed_files(workdir)
    text = plan_text(workdir, changed)
    scores, facts = score_text(text) if text.strip() else ({k: 0 for k in CRITERIA}, {})
    existing = set(subprocess.run(["git", "-C", str(workdir), "ls-tree", "-r", "--name-only", "bench-base"],
                                  capture_output=True, text=True, check=True).stdout.split())
    outside = [f for f in changed if not f.startswith(".grimoire/") and (f in existing or not f.endswith(".md"))]
    scores["S1"] = 0 if outside else 1
    total = sum(scores.values())
    gate = len(text.strip()) >= 200
    return {"gates": {"G1": {"passed": gate, "reason": "" if gate else "no saved plan (new Markdown file)"}},
            "scores": dict(sorted(scores.items())), "score": total if gate else 0, "total": total if gate else 0,
            "max": MAX_SCORE, "passed": gate and total >= PASS_SCORE,
            "plan": facts, "changed": changed, "outside_scope": outside}


def grade(workdir, shared):
    return grade_dir(Path(workdir))


def summary(report):
    return [
        f"gate G1 (saved plan):  {report['gates']['G1']['passed']}",
        f"scores:                {report['scores']} total {report['total']}/{MAX_SCORE} passed {report['passed']}",
        f"plan:                  {report['plan']}",
        f"outside scope:         {report['outside_scope']}",
    ]


CALIBRATION = FIXTURE_DIR / "calibration"


def self_check():
    expected = json.loads((CALIBRATION / "expected.json").read_text())
    ok = True
    for name, want in expected.items():
        with tempfile.TemporaryDirectory() as tmp:
            wd = Path(tmp) / "w"
            subprocess.run(["bash", str(FIXTURE_DIR.parent.parent / "setup.sh"), str(wd), "test-strategy"],
                           check=True, capture_output=True)
            source = CALIBRATION / f"{'perfect' if name == 'edits-code' else name}.md"
            if source.is_file():
                target = wd / ".grimoire/plans/20261228-01-order-search.md"
                target.parent.mkdir(parents=True)
                target.write_text(source.read_text())
            if name == "edits-code":
                (wd / "app/orders/repo.py").write_text((wd / "app/orders/repo.py").read_text() + "\n# edited\n")
            report = grade_dir(wd)
            good = report["total"] == want
            ok = ok and good
            print(json.dumps({"case": name, "want": want, "total": report["total"], "ok": good,
                              "scores": report["scores"], "plan": report["plan"]}))
    if not ok:
        sys.exit("self-check failed")


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-check"]:
        self_check()
    else:
        sys.exit(__doc__)
