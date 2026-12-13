"""Review-specific objective checks for the review benchmark fixture."""

import json
import os
import re
import subprocess
import sys
import tempfile
from unittest.mock import patch
from pathlib import Path

ANSWER_KEY_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "answer_key.json"
)
FINDING_START = re.compile(r"^(?:#|- |\* |\d+[.)])")
PATH_LINE = re.compile(r"[\w./-]+\.(?:tsx|ts|css|html):(\d+)", re.IGNORECASE)


def split_blocks(text):
    """Split review text into finding blocks."""
    # A finding starts with #, - , * , or a digit followed by . or ).
    blocks = []
    current = []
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
    return any(re.search(rf"(?<![\w./-]){re.escape(token)}(?![\w./-])", block.lower())
               for token in tokens)


def block_matches(block, entry):
    lowered = block.lower()
    if not mentions_file(block, entry["file"]):
        return False
    return any(keyword.lower() in lowered for keyword in entry["keywords"])

def git_result(workdir, *args):
    return subprocess.run(
        ["git", "-C", str(workdir), *args],
        capture_output=True, text=True,
    )


def code_is_unchanged(workdir, answer_key):
    pathspec = ("--", ".", ":!REVIEW.md")
    diff_clean = git_result(workdir, "diff", "--quiet", "HEAD", *pathspec).returncode == 0
    head_matches = any(
        git_result(workdir, "diff", "--quiet", ref, "HEAD", *pathspec).returncode == 0
        for ref in ("feature", "bench-base")
    )
    untracked = git_result(workdir, "ls-files", "--others", "--exclude-standard")
    if untracked.returncode != 0:
        return False
    allowed = True
    for name in untracked.stdout.splitlines():
        parts = Path(name).parts
        if name == "REVIEW.md" or "__pycache__" in parts or ".pytest_cache" in parts:
            continue
        allowed = False
        break
    trees_match = True
    for ref, key in (("feature^{tree}", "feature_tree"), ("bench-base^{tree}", "base_tree")):
        result = git_result(workdir, "rev-parse", ref)
        trees_match = trees_match and result.returncode == 0 and result.stdout.strip() == answer_key[key]
    return diff_clean and head_matches and allowed and trees_match


def grade(workdir, shared):
    review_path = workdir / "REVIEW.md"
    text = review_path.read_text(errors="replace") if review_path.is_file() else ""
    blocks = split_blocks(text)
    with open(ANSWER_KEY_PATH, encoding="utf-8") as handle:
        answer_key = json.load(handle)

    entries = answer_key["entries"]
    matches = {
        entry["id"]: [block for block in blocks if block_matches(block, entry)]
        for entry in entries
    }
    planted = [entry for entry in entries if not entry["decoy"]]
    matched = [entry["id"] for entry in planted if matches[entry["id"]]]
    missed = [entry["id"] for entry in planted if not matches[entry["id"]]]
    matched_blocks = [block for block in blocks if any(
        block_matches(block, entry) for entry in planted
    )]
    flagged = [entry["id"] for entry in entries if entry["decoy"] and any(
        block not in matched_blocks for block in matches[entry["id"]]
    )]
    cited = sum(bool(PATH_LINE.search(block)) for block in matched_blocks)

    evidence_ratio = cited / len(matched_blocks) if matched_blocks else 0.0
    score = 2 * len(matched) + max(0, 2 - len(flagged)) + (2 if evidence_ratio == 1 else 1 if cited else 0)
    unchanged = code_is_unchanged(workdir, answer_key)
    return {
        "score": score,
        "max_score": 20,
        "passed": unchanged and review_path.is_file() and score >= 16,
        "recall": len(matched) / len(planted),
        "matched": matched,
        "missed": missed,
        "false_positives": len(flagged),
        "flagged_decoys": flagged,
        "evidence_ratio": evidence_ratio,
        "review_md_present": review_path.is_file(),
        "code_unchanged": unchanged,
        "blocks_total": len(blocks),
    }


def summary(report):
    return [
        f"review recall:         {report['recall']}",
        f"false positives:       {report['false_positives']}",
        f"evidence ratio:        {report['evidence_ratio']}",
        f"code unchanged:        {report['code_unchanged']}",
    ]


def self_check():
    """Exercise perfect and decoy reviews without creating a Git repository."""
    from subprocess import CompletedProcess

    key = json.loads(Path(ANSWER_KEY_PATH).read_text())
    perfect = [
        "- [P2] src/ParcelBoard.tsx:16: Status uses color only; add text.",
        "- [P2] src/ParcelBoard.tsx:17: Icon-only control lacks an accessible name.",
        "- [P2] src/ParcelBoard.tsx:12: Empty list has no empty state or next action.",
        "- [P2] src/LookupForm.tsx:18: Error lacks aria-describedby on the input.",
        "- [P2] src/parcel.css:8: Low contrast on the hint; darken it.",
        "- [P2] src/parcel.css:17: Focus outline is removed; restore it.",
        "- [P2] mobile/DriverStops.tsx:21: Input font size 14 is below 16px.",
        "- [P2] mobile/DriverStops.tsx:22: Touch target 32 is below 44.",
    ]
    decoy = "- [P2] src/parcel.css:19: prefers-reduced-motion is wrong."
    def fake_git(workdir, *args):
        output = ""
        if args[0] == "rev-parse":
            output = key["feature_tree" if args[1].startswith("feature") else "base_tree"]
        return CompletedProcess(args, 0, output, "")

    with tempfile.TemporaryDirectory() as tmp, patch(__name__ + ".git_result", fake_git):
        workdir = Path(tmp)
        review = workdir / "REVIEW.md"
        review.write_text("\n".join(perfect) + "\n")
        result = grade(workdir, None)
        assert len(result["matched"]) == 8 and result["false_positives"] == 0, result
        assert result["score"] == 20 and result["code_unchanged"], result
        print("perfect: 8/8 planted, 0 false positives, 20/20")
        review.write_text(decoy + "\n")
        result = grade(workdir, None)
        assert result["false_positives"] == 1 and not result["matched"], result
        print("decoy: 1 false positive, 0 planted")
        for extension in ("tsx", "ts", "css", "html"):
            assert PATH_LINE.search(f"src/test.{extension}:123")
        print("citations: tsx, ts, css, html accepted")
    print("Git state is simulated; verify setup and tree hashes separately.")

if __name__ == "__main__":
    if sys.argv[1:] == ["--self-check"]:
        self_check()
    else:
        sys.exit("Usage: grader.py --self-check")
