"""Review-specific objective checks for the review benchmark fixture."""

import json
import os
import re
import subprocess
from pathlib import Path

ANSWER_KEY_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "answer_key.json"
)
FINDING_START = re.compile(r"^(?:#|- |\* |\d+[.)])")
PATH_LINE = re.compile(r"[\w./-]+\.py:(\d+)", re.IGNORECASE)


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
    keyword_match = any(keyword.lower() in lowered for keyword in entry["keywords"])
    if keyword_match or entry["decoy"]:
        return keyword_match
    return any(abs(int(match.group(1)) - line) <= 2
               for match in PATH_LINE.finditer(block) for line in entry["lines"])


def git_result(workdir, *args):
    return subprocess.run(
        ["git", "-C", str(workdir), *args],
        capture_output=True, text=True,
    )


def code_is_unchanged(workdir, answer_key):
    diff_clean = git_result(workdir, "diff", "--quiet", "HEAD", "--", ".", ":!REVIEW.md").returncode == 0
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
    return diff_clean and allowed and trees_match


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

    return {
        "recall": len(matched) / len(planted),
        "matched": matched,
        "missed": missed,
        "false_positives": len(flagged),
        "flagged_decoys": flagged,
        "evidence_ratio": cited / len(matched_blocks) if matched_blocks else 0.0,
        "review_md_present": review_path.is_file(),
        "code_unchanged": code_is_unchanged(workdir, answer_key),
        "blocks_total": len(blocks),
    }


def summary(report):
    return [
        f"review recall:         {report['recall']}",
        f"false positives:       {report['false_positives']}",
        f"evidence ratio:        {report['evidence_ratio']}",
        f"code unchanged:        {report['code_unchanged']}",
    ]
