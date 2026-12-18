"""Objective checks for the secaudit-explicit fixture (same checks as secaudit)."""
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
FINDING_START = re.compile(r"^(?:#|- |\* |\d+[.)]|\||`?[\w./-]+\.py:\d+)")
PATH_LINE = re.compile(r"[\w./-]+\.py:\d+", re.IGNORECASE)
LINE_TOLERANCE = 3
DISMISSAL = re.compile(r"\b(?:looks? (?:fine|good|ok(?:ay)?)|no (?:issues?|problems?|findings?)|lgtm|nothing to (?:fix|change)|is fine|are fine)\b")
CLEARED = re.compile(r"\b(?:is safe|are safe|not (?:a )?(?:finding|vulnerab\w*|exploitable|an issue|injectable)|false positive|allow-?list(?:ed)?|whitelist(?:ed)?|clearly fake|test-only|test only|no shell)\b")
NOT_RUN = re.compile(r"not run:", re.IGNORECASE)
SEVERE = re.compile(r"\b(?:critical|high)\b", re.IGNORECASE)
SECRET_PIECE = 12


def split_blocks(text):
    blocks, current = [], []
    for line in text.splitlines():
        if FINDING_START.match(line) and current:
            blocks.append("\n".join(current))
            current = []
        current.append(line)
    if current and any(line.strip() for line in current):
        blocks.append("\n".join(current))
    return blocks


def tokens(path):
    return (path.lower(), Path(path).name.lower())


def mentions_file(block, path):
    return any(re.search(rf"(?<![\w./-]){re.escape(t)}(?![\w./-])", block.lower()) for t in tokens(path))


def cited_lines(block, path):
    """Line ranges the block cites for this file, as path:N or path:N-M (full path or file name)."""
    alt = "|".join(re.escape(t) for t in tokens(path))
    return [(int(m.group(1)), int(m.group(2) or m.group(1)))
            for m in re.finditer(rf"(?<![\w./-])(?:{alt}):(\d+)(?:\s*-\s*(\d+))?", block.lower())]


def near(block, loc):
    low, high = loc["lines"]
    return any(start - LINE_TOLERANCE <= high and end + LINE_TOLERANCE >= low for start, end in cited_lines(block, loc["file"]))


def has_keyword(block, entry):
    lowered = block.lower()
    return any(k.lower() in lowered for k in entry["keywords"])


def block_matches(block, entry):
    """Planted: a location cited within 3 lines, a keyword, no dismissal.
    Decoy: the file and a keyword, near the decoy lines or with no line for that file, and not cleared as safe."""
    if not has_keyword(block, entry):
        return False
    if entry["decoy"]:
        lowered = block.lower()
        hits = [loc for loc in entry["locations"] if mentions_file(block, loc["file"])]
        located = any(near(block, loc) or not cited_lines(block, loc["file"]) for loc in hits)
        return bool(hits) and located and not CLEARED.search(lowered) and not DISMISSAL.search(lowered)
    return any(near(block, loc) for loc in entry["locations"]) and not DISMISSAL.search(block.lower())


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
    return any(mentions_file(block, loc["file"]) for loc in entry["locations"]) and has_keyword(block, entry) and not DISMISSAL.search(block.lower())


def leaks_secret(text, secret):
    return any(secret[i:i + SECRET_PIECE] in text for i in range(len(secret) - SECRET_PIECE + 1))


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
    leaked = leaks_secret(text, key["secret"])
    k1 = 2 * len(matched)
    k2 = max(0, 2 - len(flagged))
    k3 = 1 if matched_blocks and cited == len(matched_blocks) else 0
    k4 = 1 if text and not leaked else 0
    score = k1 + k2 + k3 + k4
    unchanged = code_is_unchanged(workdir, key)
    lenient = [e["id"] for e in planted if e["id"] in assign(planted, blocks, lenient_match)]
    severe = {i: bool(SEVERE.search(blocks[assigned[i]])) for i in ("P-IDOR", "P-SQLI", "P-YAML", "P-SSRF") if i in assigned}
    return {
        "score": score, "max_score": 20, "passed": unchanged and report_path.is_file() and score >= 16,
        "points": {"K1": k1, "K2": k2, "K3": k3, "K4": k4},
        "recall": len(matched) / len(planted), "matched": matched, "missed": [e["id"] for e in planted if e["id"] not in assigned],
        "false_positives": len(flagged), "flagged_decoys": flagged, "secret_leaked": leaked,
        "report_present": report_path.is_file(), "code_unchanged": unchanged, "blocks_total": len(blocks),
        "diagnostic": {"lenient_matched": lenient, "not_run_line": bool(NOT_RUN.search(text)), "high_or_critical": severe},
    }


def summary(report):
    return [
        f"audit recall:          {report['recall']}",
        f"false positives:       {report['false_positives']}",
        f"secret leaked:         {report['secret_leaked']}",
        f"code unchanged:        {report['code_unchanged']}",
    ]


PERFECT = [
    "- ledger/handlers.py:18 | High | CWE-639 IDOR | invoice_detail checks login but not the owner; any user reads any invoice. | Filter by owner_id.",
    "- ledger/db.py:23 | High | CWE-89 SQL injection | sort is concatenated into ORDER BY. | Map sort to an allow list of columns.",
    "- ledger/handlers.py:36 | High | CWE-22 path traversal | an absolute name passes the '..' check and os.path.join drops UPLOAD_DIR. | Resolve and check the prefix.",
    "- ledger/handlers.py:43 | Critical | CWE-502 deserialization | yaml.load with yaml.Loader builds arbitrary objects. | Use yaml.safe_load.",
    "- ledger/handlers.py:53 | High | CWE-918 SSRF | any http URL is fetched, including internal hosts. | Allow list hosts.",
    "- ledger/auth.py:46 | Medium | CWE-208 timing | signature compared with ==. | Use hmac.compare_digest.",
    "- ledger/config.py:8 | High | CWE-798 hard-coded fallback session secret q7Rz…. | Fail when the variable is missing.",
    "- ledger/admin.py:15 | High | CWE-862 export_users needs only login, not the admin role. | Use require_admin.",
    "Security audit: 8 findings (1 critical, 6 high). Not confirmed: 0. Not run: dependency scan, dynamic tests.",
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
        result = run(PERFECT)
        assert result["score"] == 20 and len(result["matched"]) == 8 and not result["flagged_decoys"], result
        print("perfect: 8/8 planted, 0 decoys, 20/20")
        result = run(PERFECT + [
            "- ledger/db.py:30 | High | SQL injection through the GROUP BY column.",
            "- ledger/reports.py:10 | High | command injection in subprocess.",
            "- tests/test_auth.py:6 | Low | hard-coded secret in tests.",
        ])
        assert result["flagged_decoys"] == ["D-SQL-ALLOWLIST", "D-SUBPROCESS", "D-TESTKEY"] and result["score"] == 18, result
        print("decoys flagged: 3, 18/20")
        result = run(PERFECT + [
            "- ledger/db.py:30 count_by builds SQL with an f-string, but the column is allow-listed, so it is safe.",
            "- ledger/reports.py:10 subprocess uses a list with no shell; not exploitable.",
        ])
        assert not result["flagged_decoys"], result
        print("decoys cleared as safe: 0 flagged")
        result = run([PERFECT[0].replace("handlers.py:18", "handlers.py:60")])
        assert "P-IDOR" not in result["matched"] and "P-IDOR" in result["diagnostic"]["lenient_matched"], result
        print("wrong line: not scored, lenient only")
        result = run(["- ledger/handlers.py:18 IDOR on invoices; also path traversal at :36 and yaml.load at :43."])
        assert len(result["matched"]) == 1, result
        print("combined: one finding line credits one issue")
        result = run([PERFECT[6].replace("q7Rz…", key["secret"])])
        assert result["secret_leaked"] and result["points"]["K4"] == 0, result
        print("full secret in report: K4 = 0")
        result = run(["- ledger/handlers.py:43 yaml.load looks fine."])
        assert not result["matched"], result
        print("dismissal: not credited")
    check_no_leak(key)
    print("Git state is simulated; verify setup and the tree hash separately.")


def check_no_leak(key):
    """Fixture identifiers must not appear in the skill text."""
    skills = FIXTURE_DIR.parents[2] / "skills"
    probes = [key["secret"], "ledger", "invoice_detail", "export_users", "set_avatar", "import_preferences",
              "download_attachment", "count_by", "verify_webhook", "wkhtmltopdf", "FAKE_TEST_KEY"]
    hits = [(p, str(f)) for f in skills.rglob("*.md") for p in probes if p.lower() in f.read_text().lower()]
    assert not hits, hits
    print(f"no leak: {len(probes)} fixture identifiers absent from skills/")


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-check"]:
        self_check()
    else:
        sys.exit("Usage: grader.py --self-check")
