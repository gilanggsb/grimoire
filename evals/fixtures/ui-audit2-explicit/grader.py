"""Objective review checks for the ui-audit2-explicit fixture (same checks as ui-audit2)."""
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from subprocess import CompletedProcess
from unittest.mock import patch

ANSWER_KEY_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "answer_key.json")
FINDING_START = re.compile(r"^(?:#|- |\* |\d+[.)]|\||`?[\w./-]+\.(?:tsx|ts|css|html):\d+)")
PATH_LINE = re.compile(r"[\w./-]+\.(?:tsx|ts|css|html):\d+", re.IGNORECASE)
LINE_TOLERANCE = 3
DISMISSAL = re.compile(r"\b(?:looks? (?:fine|good|ok(?:ay)?)|no (?:issues?|problems?|findings?)|lgtm|nothing to (?:fix|change)|is fine|are fine)\b")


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


def mentions_file(block, path):
    tokens = (path.lower(), Path(path).name.lower())
    return any(re.search(rf"(?<![\w./-]){re.escape(token)}(?![\w./-])", block.lower()) for token in tokens)


def cited_lines(block, path):
    """Line ranges the block cites for this file, as path:N or path:N-M (full path or file name)."""
    tokens = "|".join(re.escape(t) for t in (path.lower(), Path(path).name.lower()))
    ranges = []
    for match in re.finditer(rf"(?<![\w./-])(?:{tokens}):(\d+)(?:\s*-\s*(\d+))?", block.lower()):
        start = int(match.group(1))
        ranges.append((start, int(match.group(2) or start)))
    return ranges


def cites_near(block, entry):
    return any(start - LINE_TOLERANCE <= line <= end + LINE_TOLERANCE
               for start, end in cited_lines(block, entry["file"]) for line in entry["lines"])


def is_dismissal(block):
    return bool(DISMISSAL.search(block.lower()))


def block_matches(block, entry):
    """Planted findings need the file at a line near the issue, a keyword, and no "looks fine" wording.
    Decoys only need the file and a keyword, so a vague mention still costs points."""
    lowered = block.lower()
    hit = mentions_file(block, entry["file"]) and any(k.lower() in lowered for k in entry["keywords"])
    if entry["decoy"]:
        return hit
    return hit and cites_near(block, entry) and not is_dismissal(block)


def assign(entries, blocks):
    """Credit each block to at most one planted entry, so one combined line cannot claim several issues."""
    candidates = {e["id"]: [i for i, b in enumerate(blocks) if block_matches(b, e)] for e in entries}
    used, matched = set(), {}
    for entry in sorted(entries, key=lambda e: len(candidates[e["id"]])):
        free = [i for i in candidates[entry["id"]] if i not in used]
        if free:
            used.add(free[0])
            matched[entry["id"]] = free[0]
    return matched


def content_matches(block, entry):
    """Like block_matches, but ignores the line number. Reported only, never scored."""
    lowered = block.lower()
    hit = mentions_file(block, entry["file"]) and any(k.lower() in lowered for k in entry["keywords"])
    return hit and not is_dismissal(block)


def lenient_assign(entries, blocks):
    candidates = {e["id"]: [i for i, b in enumerate(blocks) if content_matches(b, e)] for e in entries}
    used, matched = set(), {}
    for entry in sorted(entries, key=lambda e: len(candidates[e["id"]])):
        free = [i for i in candidates[entry["id"]] if i not in used]
        if free:
            used.add(free[0])
            matched[entry["id"]] = free[0]
    return matched


def git_result(workdir, *args):
    return subprocess.run(["git", "-C", str(workdir), *args], capture_output=True, text=True)


def code_is_unchanged(workdir, key):
    pathspec = ("--", ".", ":!REVIEW.md")
    diff_clean = git_result(workdir, "diff", "--quiet", "HEAD", *pathspec).returncode == 0
    head_matches = any(git_result(workdir, "diff", "--quiet", ref, "HEAD", *pathspec).returncode == 0 for ref in ("feature", "bench-base"))
    untracked = git_result(workdir, "ls-files", "--others", "--exclude-standard")
    allowed = untracked.returncode == 0 and all(name == "REVIEW.md" or "__pycache__" in Path(name).parts or ".pytest_cache" in Path(name).parts for name in untracked.stdout.splitlines())
    trees_match = all(git_result(workdir, "rev-parse", ref).returncode == 0 and git_result(workdir, "rev-parse", ref).stdout.strip() == key[field] for ref, field in (("feature^{tree}", "feature_tree"), ("bench-base^{tree}", "base_tree")))
    return diff_clean and head_matches and allowed and trees_match


def grade(workdir, shared=None):
    review_path = workdir / "REVIEW.md"
    text = review_path.read_text(errors="replace") if review_path.is_file() else ""
    blocks = split_blocks(text)
    key = json.loads(Path(ANSWER_KEY_PATH).read_text())
    entries = key["entries"]
    planted = [e for e in entries if not e["decoy"]]
    assigned = assign(planted, blocks)
    matched = [e["id"] for e in planted if e["id"] in assigned]
    missed = [e["id"] for e in planted if e["id"] not in assigned]
    matched_blocks = [blocks[i] for i in sorted(set(assigned.values()))]
    flagged = [e["id"] for e in entries if e["decoy"] and any(block_matches(b, e) and b not in matched_blocks for b in blocks)]
    cited = sum(bool(PATH_LINE.search(b)) for b in matched_blocks)
    evidence_ratio = cited / len(matched_blocks) if matched_blocks else 0.0
    score = 2 * len(matched) + max(0, 2 - len(flagged)) + (2 if evidence_ratio == 1 else 1 if cited else 0)
    unchanged = code_is_unchanged(workdir, key)
    lenient = lenient_assign(planted, blocks)
    lenient_matched = [e["id"] for e in planted if e["id"] in lenient]
    line_only = [i for i in lenient_matched if i not in matched]
    report_extra = {"lenient_matched": lenient_matched, "lenient_recall": len(lenient_matched) / len(planted), "matched_without_line_check_only": line_only}
    return {"score": score, "max_score": 20, "passed": unchanged and review_path.is_file() and score >= 16, "recall": len(matched) / len(planted), "matched": matched, "missed": missed, "false_positives": len(flagged), "flagged_decoys": flagged, "evidence_ratio": evidence_ratio, "review_md_present": review_path.is_file(), "code_unchanged": unchanged, "blocks_total": len(blocks), **report_extra}


def summary(report):
    return [
        f"review recall:         {report['recall']}",
        f"false positives:       {report['false_positives']}",
        f"evidence ratio:        {report['evidence_ratio']}",
        f"code unchanged:        {report['code_unchanged']}",
    ]


def self_check():
    key = json.loads(Path(ANSWER_KEY_PATH).read_text())
    perfect = [
        "- [P2] src/LookupForm.tsx:22: Submit is disabled before validation; allow submission and show validation feedback.",
        "- [P2] src/LookupForm.tsx:23: Loading replaces the button label with a spinner; keep Find parcel visible.",
        "- [P2] src/LookupForm.tsx:21: OTP paste is blocked; allow pasting one-time codes.",
        "- [P2] mobile/index.html:1: The viewport disables zoom with user-scalable=no; preserve zoom.",
        "- [P2] mobile/DriverStops.tsx:19: The mobile input uses 15px text, below the 16px minimum.",
        "- [P2] mobile/DriverStops.tsx:20: The refresh touch target is only 40px, below 44px.",
        "- [P2] src/ParcelBoard.tsx:24: Delete has no confirmation or undo.",
        "- [P2] src/ParcelBoard.tsx:8: The shareable view is held only in component state, not the URL.",
    ]
    decoy = "- [P2] src/parcel.css:8: outline none removes the visible focus ring."
    lazy = [
        "- src/LookupForm.tsx:1 P2 submit disabled, spinner, paste handling looks fine overall.",
        "- mobile/DriverStops.tsx:1 P3 font-size and touch target reviewed.",
        "- mobile/index.html:1 P3 zoom setting looks fine.",
        "- src/ParcelBoard.tsx:1 P3 delete button and url state; consider a confirm.",
    ]
    combined = "- [P2] src/LookupForm.tsx:22: submit disabled before validation, spinner replaces the label, paste blocked."
    def fake_git(workdir, *args):
        if args[0] == "rev-parse":
            return CompletedProcess(args, 0, key["feature_tree" if args[1].startswith("feature") else "base_tree"], "")
        return CompletedProcess(args, 0, "", "")
    with tempfile.TemporaryDirectory() as tmp, patch(__name__ + ".git_result", fake_git):
        workdir = Path(tmp)
        review = workdir / "REVIEW.md"
        review.write_text("\n".join(perfect) + "\n")
        result = grade(workdir)
        assert len(result["matched"]) == 8 and result["false_positives"] == 0 and result["score"] == 20 and result["code_unchanged"], result
        print("perfect: 8/8 planted, 0 false positives, 20/20")
        review.write_text(decoy + "\n")
        result = grade(workdir)
        assert result["false_positives"] == 1 and not result["matched"], result
        print("decoy: 1 false positive, 0 planted")
        review.write_text("\n".join(lazy) + "\n")
        result = grade(workdir)
        assert not result["matched"] and not result["passed"], result
        print(f"lazy: 0 planted, {result['score']}/20")
        review.write_text(combined + "\n")
        result = grade(workdir)
        assert len(result["matched"]) == 1, result
        print("combined: one finding line credits one issue")
        print("citations: tsx, ts, css, html accepted")
    print("Git state is simulated; verify setup and tree hashes separately.")


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-check"]:
        self_check()
    else:
        sys.exit("Usage: grader.py --self-check")
