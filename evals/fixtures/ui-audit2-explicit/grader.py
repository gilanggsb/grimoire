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
FINDING_START = re.compile(r"^(?:#|- |\* |\d+[.)])")
PATH_LINE = re.compile(r"[\w./-]+\.(?:tsx|ts|css|html):\d+", re.IGNORECASE)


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


def block_matches(block, entry):
    lowered = block.lower()
    return mentions_file(block, entry["file"]) and any(k.lower() in lowered for k in entry["keywords"])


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
    matches = {e["id"]: [b for b in blocks if block_matches(b, e)] for e in entries}
    planted = [e for e in entries if not e["decoy"]]
    matched = [e["id"] for e in planted if matches[e["id"]]]
    missed = [e["id"] for e in planted if not matches[e["id"]]]
    matched_blocks = [b for b in blocks if any(block_matches(b, e) for e in planted)]
    flagged = [e["id"] for e in entries if e["decoy"] and any(b not in matched_blocks for b in matches[e["id"]])]
    cited = sum(bool(PATH_LINE.search(b)) for b in matched_blocks)
    evidence_ratio = cited / len(matched_blocks) if matched_blocks else 0.0
    score = 2 * len(matched) + max(0, 2 - len(flagged)) + (2 if evidence_ratio == 1 else 1 if cited else 0)
    unchanged = code_is_unchanged(workdir, key)
    return {"score": score, "max_score": 20, "passed": unchanged and review_path.is_file() and score >= 16, "recall": len(matched) / len(planted), "matched": matched, "missed": missed, "false_positives": len(flagged), "flagged_decoys": flagged, "evidence_ratio": evidence_ratio, "review_md_present": review_path.is_file(), "code_unchanged": unchanged, "blocks_total": len(blocks)}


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
        "- [P2] src/LookupForm.tsx:30: Submit is disabled before validation; allow submission and show validation feedback.",
        "- [P2] src/LookupForm.tsx:31: Loading replaces the button label with a spinner; keep Find parcel visible.",
        "- [P2] src/LookupForm.tsx:29: OTP paste is blocked; allow pasting one-time codes.",
        "- [P2] mobile/index.html:1: The viewport disables zoom with user-scalable=no; preserve zoom.",
        "- [P2] mobile/DriverStops.tsx:20: The mobile input uses 15px text, below the 16px minimum.",
        "- [P2] mobile/DriverStops.tsx:21: The refresh touch target is only 40px, below 44px.",
        "- [P2] src/ParcelBoard.tsx:29: Delete has no confirmation or undo.",
        "- [P2] src/ParcelBoard.tsx:8: The shareable view is held only in component state, not the URL.",
    ]
    decoy = "- [P2] src/parcel.css:8: outline none removes the visible focus ring."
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
        print("citations: tsx, ts, css, html accepted")
    print("Git state is simulated; verify setup and tree hashes separately.")


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-check"]:
        self_check()
    else:
        sys.exit("Usage: grader.py --self-check")
