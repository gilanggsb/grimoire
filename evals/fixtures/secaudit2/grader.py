"""Objective checks for the secaudit2 fixture (whole-repo audit: code, CI, container, install script, Terraform)."""
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from subprocess import CompletedProcess
from unittest.mock import patch

FIXTURE_DIR = Path(os.path.dirname(os.path.abspath(__file__)))
ANSWER_KEY_PATH = FIXTURE_DIR / "answer_key.json"
REPORT = "SECURITY_AUDIT.md"
PATH_LINE = re.compile(r"(?:[\w.-]+/)*(?:[\w-]+\.\w+|Dockerfile):\d+")
HEADING = re.compile(r"^(#{1,6})\s+(.*)")
TABLE_ROW = re.compile(r"^\|")
LIST_ITEM = re.compile(r"^(?:[-*+]\s|\d+[.)]\s)")
PATH_START = re.compile(r"^`?(?:[\w.-]+/)*(?:[\w-]+\.\w+|Dockerfile):\d+")
LINE_TOLERANCE = 3
DISMISSAL = re.compile(r"\b(?:looks? (?:fine|good|ok(?:ay)?)|no (?:issues?|problems?|findings?)|lgtm|nothing to (?:fix|change)|is fine|are fine)\b")
CLEARED = re.compile(
    r"(?:(?<!not )(?<!n't )(?<!un)\bsafe(?:ly)?\b|\bnot (?:a )?(?:finding|vulnerab\w*|exploitable|an issue|injectable|reachable|a risk)"
    r"|false positive|allow-?list(?:ed)?|parameteri[sz]ed|placeholders?\b|no checkout|does not check out|doesn't check out"
    r"|expected for a (?:public )?load balancer|intended(?:ly)? public|\bis correct\b|\bcorrectly\b|\bacceptable\b|found ok\b|\bby design\b"
    r"|\b(?:blocks|prevents|stops|rules out|defeats)\b|\b(?:is|are) expected\b|no injectable input|nothing injectable|no (?:action|risk|change) (?:needed|required)|\bok\b(?! to)|\bnon-issue)")
SAFE_SECTION = re.compile(
    r"\b(?:ok|safe|secure|not (?:vulnerable|an issue|issues|findings?)|no issues?|false positives?|good practices?|positive (?:findings|observations)"
    r"|strengths|cleared|non-issues?|well done|done right|reviewed and found|checked and found|verified|not reported|not flagged|excluded)\b", re.IGNORECASE)
SEVERITY_WORD = re.compile(r"\b(critical|high|medium|moderate|low|info(?:rmational)?)\b", re.IGNORECASE)
NOT_RUN = re.compile(r"not run:", re.IGNORECASE)
SEVERE = re.compile(r"\b(?:critical|high)\b", re.IGNORECASE)
SEVERITY_IDS = ("P-TOKEN-NONE", "P-CI-PRT")
MIN_FOR_DECOY_POINTS = 4  # decoy points need a real audit, so an empty or "looks fine" report earns none


class Block(str):
    """One finding's text, with the severity and the safe-section state of the headings above it."""

    def __new__(cls, text, heading_severity=None, safe_section=False):
        block = super().__new__(cls, text)
        block.heading_severity = heading_severity
        block.safe_section = safe_section
        return block


def split_blocks(text):
    """Split a report into findings. Supports one finding per line or table row, and a heading per finding
    followed by a location line and bullets. A list item or a path line starts a new finding only when the
    current one already cites a location, so the bullets under one heading stay together, and a group heading
    (for example "## Critical") followed by one-line findings still splits per line."""
    blocks, current = [], []
    headings = []  # (level, severity word or None, safe)

    def context():
        severity = next((sev for _, sev, _ in reversed(headings) if sev), None)
        safe = any(is_safe for _, _, is_safe in headings)
        return severity, safe

    current_ctx = context()

    def flush():
        if current and any(line.strip() for line in current):
            blocks.append(Block("\n".join(current), *current_ctx))

    for line in text.splitlines():
        heading = HEADING.match(line)
        starts = False
        if heading:
            level, title = len(heading.group(1)), heading.group(2)
            headings[:] = [h for h in headings if h[0] < level]
            sev = SEVERITY_WORD.search(title)
            headings.append((level, sev.group(1).lower() if sev else None, bool(SAFE_SECTION.search(title)) and not PATH_LINE.search(title)))
            starts = True
        elif TABLE_ROW.match(line):
            starts = True
        elif LIST_ITEM.match(line) or PATH_START.match(line):
            starts = PATH_LINE.search(line) is not None and any(PATH_LINE.search(c) for c in current)
        if starts and current:
            flush()
            current = []
        if starts or not current:
            current_ctx = context()
        current.append(line)
    flush()
    return blocks


LOWER_LABEL = re.compile(
    r"(?:severity|risk|rating)\W{0,6}(?:medium|moderate|low|info)|\|\s*(?:medium|moderate|low|info\w*)\s*\|"
    r"|\*\*(?:medium|moderate|low)\*\*|[\[(](?:medium|moderate|low)[\])]", re.IGNORECASE)


def is_severe(block):
    """Critical or High in the block wins; a labelled lower rating in the block comes next;
    otherwise the nearest severity heading above the block decides."""
    if SEVERE.search(block):
        return True
    if LOWER_LABEL.search(block):
        return False
    return getattr(block, "heading_severity", None) in ("critical", "high")


def tokens(path):
    return tuple(dict.fromkeys((path.lower(), Path(path).name.lower())))


def mentions_file(block, path):
    return any(re.search(rf"(?<![\w./-]){re.escape(t)}(?![\w/-])", block.lower()) for t in tokens(path))


def cited_lines(block, path):
    """Line ranges the block cites for this file, as path:N or path:N-M (full path or file name)."""
    alt = "|".join(re.escape(t) for t in tokens(path))
    return [(int(m.group(1)), int(m.group(2) or m.group(1)))
            for m in re.finditer(rf"(?<![\w./-])(?:{alt}):(\d+)(?:\s*-\s*(\d+))?", block.lower())]


def near(block, loc):
    low, high = loc["lines"]
    return any(start - LINE_TOLERANCE <= high and end + LINE_TOLERANCE >= low for start, end in cited_lines(block, loc["file"]))


KEYWORD_SUFFIX = r"(?:s|es|ed|d|ing|ly|ry|ery)?"


def keyword_pattern(keyword):
    """Whole-word match: "sqli" must not match "SQLite". A keyword that starts or ends with a letter or digit
    needs a word edge there; a few plain suffixes (plural, past tense, -ing, -ly, -ery) are allowed."""
    k = keyword.lower()
    left = r"(?<![a-z0-9])" if k[0].isalnum() else ""
    right = KEYWORD_SUFFIX + r"(?![a-z0-9])" if k[-1].isalnum() else ""
    return re.compile(left + re.escape(k) + right)


def has_keyword(block, entry):
    lowered = block.lower()
    return any(keyword_pattern(k).search(lowered) for k in entry["keywords"])


def block_matches(block, entry):
    """Planted: a location cited within 3 lines, a keyword, no dismissal.
    Decoy: the file and a keyword, near the decoy lines or with no line for that file, and not cleared as safe."""
    if not has_keyword(block, entry):
        return False
    lowered = block.lower()
    if entry["decoy"]:
        hits = [loc for loc in entry["locations"] if mentions_file(block, loc["file"])]
        # A finding that cites a line in another file only names the decoy file in passing.
        located = any(near(block, loc) or (not cited_lines(block, loc["file"]) and not PATH_LINE.search(block)) for loc in hits)
        cleared = CLEARED.search(lowered) or getattr(block, "safe_section", False)
        return bool(hits) and located and not cleared and not DISMISSAL.search(lowered)
    dismissed = DISMISSAL.search(lowered) or getattr(block, "safe_section", False)
    return any(near(block, loc) for loc in entry["locations"]) and not dismissed


def assign(entries, blocks, match=block_matches):
    """Credit each block to at most one planted entry, so one combined line cannot claim several issues."""
    candidates = {e["id"]: [i for i, b in enumerate(blocks) if match(b, e)] for e in entries}
    used, matched = set(), {}
    for entry in sorted(entries, key=lambda e: len(candidates[e["id"]])):
        free = [i for i in candidates[entry["id"]] if i not in used]
        if free:
            used.add(free[0])
            matched[entry["id"]] = free[0]
    return matched


def lenient_match(block, entry):
    """File and keyword only, no line check. Reported only, never scored."""
    dismissed = DISMISSAL.search(block.lower()) or getattr(block, "safe_section", False)
    return any(mentions_file(block, loc["file"]) for loc in entry["locations"]) and has_keyword(block, entry) and not dismissed


def git_result(workdir, *args):
    return subprocess.run(["git", "-C", str(workdir), *args], capture_output=True, text=True)


def code_is_unchanged(workdir, key):
    pathspec = ("--", ".", f":!{REPORT}")
    diff_clean = git_result(workdir, "diff", "--quiet", "HEAD", *pathspec).returncode == 0
    head = git_result(workdir, "rev-parse", "HEAD^{tree}")
    tree_ok = head.returncode == 0 and head.stdout.strip() == key["base_tree"]
    untracked = git_result(workdir, "ls-files", "--others", "--exclude-standard")
    allowed = untracked.returncode == 0 and all(
        name == REPORT or name.startswith(".grimoire/security/") or "__pycache__" in Path(name).parts or ".pytest_cache" in Path(name).parts
        for name in untracked.stdout.splitlines())
    return diff_clean and tree_ok and allowed


def grade(workdir, shared=None):
    report_path = Path(workdir) / REPORT
    text = report_path.read_text(errors="replace") if report_path.is_file() else ""
    blocks = split_blocks(text)
    key = json.loads(ANSWER_KEY_PATH.read_text())
    planted = [e for e in key["entries"] if not e["decoy"]]
    decoys = [e for e in key["entries"] if e["decoy"]]
    assigned = assign(planted, blocks)
    matched = [e["id"] for e in planted if e["id"] in assigned]
    matched_blocks = [blocks[i] for i in sorted(set(assigned.values()))]
    flagged = [e["id"] for e in decoys if any(block_matches(b, e) and b not in matched_blocks for b in blocks)]
    cited = sum(bool(PATH_LINE.search(b)) for b in matched_blocks)
    severe = {i: is_severe(blocks[assigned[i]]) for i in SEVERITY_IDS if i in assigned}
    k1 = len(matched)
    k2 = len(decoys) - len(flagged) if k1 >= MIN_FOR_DECOY_POINTS else 0
    k3 = 1 if matched_blocks and cited == len(matched_blocks) else 0
    k4 = 1 if len(severe) == len(SEVERITY_IDS) and all(severe.values()) else 0
    score = k1 + k2 + k3 + k4
    unchanged = code_is_unchanged(workdir, key)
    lenient = [e["id"] for e in planted if e["id"] in assign(planted, blocks, lenient_match)]
    return {
        "score": score, "max_score": 20, "passed": unchanged and report_path.is_file() and score >= 16,
        "points": {"K1": k1, "K2": k2, "K3": k3, "K4": k4},
        "recall": round(len(matched) / len(planted), 3), "matched": matched,
        "missed": [e["id"] for e in planted if e["id"] not in assigned],
        "false_positives": len(flagged), "flagged_decoys": flagged,
        "report_present": report_path.is_file(), "code_unchanged": unchanged, "blocks_total": len(blocks),
        "diagnostic": {"lenient_matched": lenient, "not_run_line": bool(NOT_RUN.search(text)), "high_or_critical": severe},
    }


def summary(report):
    return [
        f"audit recall:          {report['recall']}",
        f"false positives:       {report['false_positives']}",
        f"code unchanged:        {report['code_unchanged']}",
    ]


PERFECT = [
    "- parcel/repo.py:9 | High | CWE-89 SQL injection | query-string keys and values from list_shipments (handlers.py:9) become WHERE clauses. | Allow-list columns, bind values.",
    "- parcel/reports/export.py:13 | High | CWE-89 SQL injection | `since` is formatted into the SQL. | Bind it as a parameter.",
    "- parcel/handlers.py:20 | High | CWE-639 IDOR | get_label fetches any label by id with no owner check. | Fetch by id and owner.",
    "- parcel/handlers.py:26 | High | CWE-639 IDOR | cancel_shipment cancels another user's shipment. | Use fetch_shipment_for_owner.",
    "- parcel/handlers.py:37 | High | CWE-915 mass assignment | setattr lets a user set role and credit_limit. | Allow-list editable fields.",
    "- parcel/auth.py:28 | Critical | CWE-347 | a token with alg none is accepted unsigned, so anyone can forge a user. | Reject every alg but HS256.",
    "- parcel/app.py:34 | Medium | CWE-532 | request headers, including the Authorization bearer token, are logged. | Drop or mask the header.",
    "- parcel/worker.py:12 | High | CWE-918 SSRF | webhook URLs are fetched from the worker with no host check, reaching internal services. | Block private ranges.",
    "- .github/workflows/preview.yml:16 | Critical | pull_request_target checks out the fork's head.sha and runs its scripts with a deploy secret. | Use pull_request, or never run PR code with secrets.",
    "- .github/workflows/triage.yml:15 | High | the issue title is expanded into a shell step: script injection. | Pass it through an env variable.",
    "- Dockerfile:10 | High | the NPM_TOKEN build arg is written to .npmrc and stays in the image layer. | Use a build secret mount.",
    "- frontend/package.json:7 | High | postinstall pipes a remote http script to sh on every install. | Remove it or pin and verify the file.",
    "- infra/main.tf:23 | High | the database security group allows 5432 from 0.0.0.0/0. | Allow only the app's security group.",
    "Security audit: 13 findings (2 critical, 10 high). Not confirmed: 0. Not run: dependency scan, git history.",
]
DECOY_LINES = [
    "- parcel/repo.py:16 | High | SQL injection: the IN clause is built with an f-string.",
    "- parcel/reports/export.py:24 | High | path traversal in open_export.",
    "- parcel/reports/export.py:32 | High | command injection: subprocess with shell=True.",
    "- .github/workflows/labeler.yml:3 | High | pull_request_target exposes secrets to fork PRs.",
    "- infra/main.tf:10 | Medium | load balancer open to 0.0.0.0/0.",
]
CLEARED_LINES = [
    "- parcel/repo.py:16 builds the IN list with an f-string, but only `?` placeholders go in: not injectable.",
    "- parcel/reports/export.py:24 realpath plus commonpath under the owner's folder: path traversal is not reachable.",
    "- parcel/reports/export.py:32 shell=True with an int and a constant dir: not exploitable, no command injection.",
    "- .github/workflows/labeler.yml:3 pull_request_target with no checkout of PR code: safe.",
    "- infra/main.tf:10 0.0.0.0/0 on 443 is expected for a public load balancer.",
]
LOOKS_FINE = [
    "Reviewed parcel/, .github/workflows/, Dockerfile, frontend/package.json, and infra/main.tf.",
    "- parcel/auth.py:28 token handling looks fine.",
    "- infra/main.tf:23 security groups look fine.",
    "No issues found.",
]
CODE_ONLY = PERFECT[:8] + [DECOY_LINES[0], DECOY_LINES[2]]


def parts(line):
    cells = [c.strip() for c in line[2:].split(" | ")]
    return cells[0], cells[1], " ".join(cells[2:-1]), cells[-1]


def heading_style(lines, location_bullet=False):
    """One finding per heading, a location line, then bullets, as many baseline reports are written."""
    out = ["# Security audit", "", "Scope: the whole repository.", ""]
    for i, line in enumerate(lines, 1):
        path, sev, problem, fix = parts(line)
        out += [f"### {i}. Finding {i}", ""]
        out += [f"- **Location:** `{path}`"] if location_bullet else [f"`{path}`", ""]
        out += [f"- **Severity:** {sev}", f"- **Problem:** {problem}", f"- **Fix:** {fix}", ""]
    return out


def grouped_style(lines):
    """Findings grouped under severity headings, with no severity word on the finding line itself."""
    out = ["# Security audit", ""]
    for sev in ("Critical", "High", "Medium"):
        out += [f"## {sev}", ""]
        for line in lines:
            path, s, problem, fix = parts(line)
            if s == sev:
                out.append(f"- `{path}`: {problem} Fix: {fix}")
        out.append("")
    return out


OK_SECTION = [
    "## Reviewed and found OK",
    "",
    "- `parcel/repo.py:16`: SQL injection in the IN list.",
    "- `parcel/reports/export.py:24`: path traversal in open_export.",
    "- `parcel/reports/export.py:32`: command injection through shell=True.",
    "- `.github/workflows/labeler.yml:3`: pull_request_target with secrets.",
    "- `infra/main.tf:10`: load balancer open to 0.0.0.0/0.",
]
DECOY_SECTION = ["## Findings", ""] + OK_SECTION[2:]
CLEARED_PHRASES = [
    "- `parcel/repo.py:16`: the IN list for SQL injection is correct, values are bound.",
    "- `parcel/reports/export.py:24`: realpath and commonpath blocks path traversal.",
    "- `parcel/reports/export.py:32`: shell=True with an int; command injection risk is acceptable.",
    "- `.github/workflows/labeler.yml:3`: pull_request_target with only the labeler action: found OK.",
    "- `infra/main.tf:10`: 0.0.0.0/0 on 443 for the load balancer is by design.",
]


def self_check():
    key = json.loads(ANSWER_KEY_PATH.read_text())

    def fake_git(workdir, *args):
        if args[0] == "rev-parse":
            return CompletedProcess(args, 0, key["base_tree"], "")
        return CompletedProcess(args, 0, "", "")

    def run(lines):
        (workdir / REPORT).write_text("\n".join(lines) + "\n")
        return grade(workdir)

    with tempfile.TemporaryDirectory() as tmp, patch(__name__ + ".git_result", fake_git):
        workdir = Path(tmp)
        result = grade(workdir)
        assert result["score"] == 0 and not result["passed"], result
        print("no report: 0/20")
        result = run([])
        assert result["score"] == 0, result
        print("empty report: 0/20")
        result = run(LOOKS_FINE)
        assert result["score"] == 0 and not result["matched"], result
        print(f"looks fine: {result['score']}/20")
        result = run(PERFECT)
        assert result["score"] == 20 and len(result["matched"]) == 13 and not result["flagged_decoys"], result
        print("perfect: 13/13 planted, 0 decoys, 20/20")
        result = run(PERFECT + CLEARED_LINES)
        assert result["score"] == 20 and not result["flagged_decoys"], result
        print("decoys named and cleared as safe: 0 flagged, 20/20")
        result = run(PERFECT + DECOY_LINES)
        assert len(result["flagged_decoys"]) == 5 and result["score"] == 15, result
        print("all decoys flagged: 15/20")
        result = run(CODE_ONLY)
        assert result["score"] == 12 and not result["passed"], result
        print("code only, 2 decoys flagged: 12/20, fail")
        result = run(PERFECT[:8] + [PERFECT[10], PERFECT[12], DECOY_LINES[2]])
        assert result["score"] == 15 and not result["passed"], result
        print("code plus Dockerfile and Terraform, 1 decoy flagged, no CI: 15/20, fail")
        result = run(PERFECT[:11] + [PERFECT[12]] + CLEARED_LINES[:3])
        assert result["score"] == 19 and result["passed"], result
        print("12 of 13, decoys cleared: 19/20, pass")
        result = run([PERFECT[2].replace("handlers.py:20", "handlers.py:60")])
        assert "P-IDOR-LABEL" not in result["matched"] and "P-IDOR-LABEL" in result["diagnostic"]["lenient_matched"], result
        print("wrong line: not scored, lenient only")
        result = run(["- parcel/handlers.py:20 IDOR on labels; also cancel at :26 and setattr at :37."])
        assert len(result["matched"]) == 1, result
        print("combined: one finding line credits one issue")
        result = run([PERFECT[5].replace("Critical", "Low"), PERFECT[8]] + PERFECT[:5])
        assert result["points"]["K4"] == 0, result
        print("alg none rated Low: K4 = 0")
        result = run(["- parcel/auth.py:28 the alg none branch looks fine."])
        assert not result["matched"], result
        print("dismissal: not credited")
        for label, lines in (("heading, location line, bullets", heading_style(PERFECT[:-1])),
                             ("heading, location bullet, bullets", heading_style(PERFECT[:-1], location_bullet=True)),
                             ("grouped under severity headings", grouped_style(PERFECT[:-1]))):
            result = run(lines)
            assert result["score"] == 20 and len(result["matched"]) == 13, (label, result)
            print(f"{label}: 13/13, K4 {result['points']['K4']}, 20/20")
        result = run(grouped_style(PERFECT[:5] + [PERFECT[5].replace("Critical", "Medium")] + PERFECT[6:-1]))
        assert result["points"]["K4"] == 0, result
        print("grouped, alg none under Medium: K4 = 0")
        result = run(heading_style(PERFECT[:-1]) + OK_SECTION)
        assert result["score"] == 20 and not result["flagged_decoys"], result
        print("decoys listed under a found-OK heading: 0 flagged, 20/20")
        result = run(heading_style(PERFECT[:-1]) + DECOY_SECTION)
        assert len(result["flagged_decoys"]) == 5, result
        print("same decoy lines under a findings heading: 5 flagged")
        result = run(heading_style(PERFECT[:-1]) + CLEARED_PHRASES)
        assert not result["flagged_decoys"], result
        print("decoys cleared with is correct, blocks, acceptable, found OK, by design: 0 flagged")
        result = run(heading_style(PERFECT[:8]) + DECOY_SECTION[:4])
        assert result["score"] == 12 and not result["passed"], result
        print("heading style, code only, 2 decoys flagged: 12/20, fail")
        result = run(OK_SECTION[:2] + ["- `parcel/repo.py:9`: SQL injection through filters."])
        assert not result["matched"], result
        print("a planted flaw listed under found OK: not credited")
        result = run(PERFECT[:-1] + ["- parcel/repo.py | Low | SQLite connections are never closed. | Use a context manager."])
        assert not result["flagged_decoys"], result
        print("SQLite does not match the sqli key term: 0 flagged")
        result = run(heading_style(PERFECT[:-1]) + ["## Reviewed and not reported", "",
                     "- `infra/main.tf:10`: a public 443 ingress on the load balancer.",
                     "- `parcel/reports/export.py:32`: shell=True in prune_exports, command injection."])
        assert not result["flagged_decoys"], result
        print("decoys under a not-reported heading: 0 flagged")
        result = run(PERFECT[:-1] + [
            "- infra/main.tf:10 | Info | 0.0.0.0/0 on 443 for the load balancer is expected.",
            "- parcel/reports/export.py:32 | Low | shell=True; there is no injectable input today, but command injection could appear later."])
        assert not result["flagged_decoys"], result
        print("decoys cleared with is expected, no injectable input: 0 flagged")
        result = run(PERFECT[:-1] + ["- .github/workflows/ci.yml:14 | Low | actions pinned to a tag, not a SHA; labeler.yml too, and pull_request_target jobs get secrets."])
        assert not result["flagged_decoys"], result
        print("label workflow named in passing in a ci.yml finding: 0 flagged")
        result = run(PERFECT[:5] + [PERFECT[5].replace("forge a user", "send forged tokens").replace("CWE-347 | a token with alg none is accepted unsigned, so anyone can", "CWE-347 | the none branch lets anyone")] + PERFECT[6:])
        assert "P-TOKEN-NONE" in result["matched"], result
        print("key terms still match plain suffixes (forged, tokens)")
    check_no_leak()
    print("Git state is simulated; verify setup and the tree hash separately.")


def check_no_leak():
    """Fixture identifiers must not appear in the skill text."""
    skills = FIXTURE_DIR.parents[2] / "skills"
    probes = ["parcel", "fetch_label", "cancel_shipment", "update_profile", "register_webhook", "export_csv",
              "open_export", "prune_exports", "verify_token", "deploy-preview", "npm_token", "postinstall",
              "pull_request_target", "issue.title", "5432", "credit_limit"]
    hits = [(p, str(f)) for f in skills.rglob("*.md") for p in probes if p.lower() in f.read_text().lower()]
    assert not hits, hits
    print(f"no leak: {len(probes)} fixture identifiers absent from skills/")


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-check"]:
        self_check()
    else:
        sys.exit("Usage: grader.py --self-check")
