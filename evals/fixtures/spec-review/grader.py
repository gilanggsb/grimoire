"""Spec-review checks for the spec-review benchmark fixture.

Scores one REVIEW.md by rubric.md (K1-K8, max 20) and checks gates G1/G2.
"""

import json
import os
import re
import subprocess
from pathlib import Path

ANSWER_KEY_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "answer_key.json"
)
HEADING = re.compile(r"^#{1,6}\s")
BULLET = re.compile(r"^(?:[-*+]\s|\d+[.)]\s)")
# A top-level bullet like "- Location: loans.py:14" continues the finding above it.
FIELD_BULLET = re.compile(
    r"^[-*+]\s+\W*(location|locations|file|files|where|line|lines|evidence|issue|problem|"
    r"description|detail|details|impact|severity|fix|suggestion|why|ac|criterion|"
    r"finding|expected|actual)\W*\s*:",
    re.IGNORECASE,
)
AC_ID = re.compile(r"\bAC[\s-]+(\d)\b", re.IGNORECASE)
FILE_LINE = re.compile(
    r"[\w./-]+\.py(?::|#L|\s+lines?\s+|\s+L)(\d+)", re.IGNORECASE
)
NEGATION_PREFIX = re.compile(
    r"\b(?:not|isn't|is not|n't|never)\s+(?:ok|okay|fine|correct|acceptable|allowed)\b",
    re.IGNORECASE,
)
NEGATION = re.compile(
    r"\b(?:fine|ok|okay|acceptable|harmless|correct|verified|satisfied|permitted|"
    r"non-issue|no issue|no problem|looks good|no action|"
    r"not (?:a|an) (?:defect|bug|problem|issue|finding)|"
    r"ac\d (?:is )?(?:met|done|covered))\b",
    re.IGNORECASE,
)
CHANGES = re.compile(
    r"changes?[ _-]requested|request(?:s|ed|ing)? changes|needs? (?:changes|work|fixes)|"
    r"\breject|do not merge|don't merge|not (?:ready|safe) to merge|block(?:ed|ing)? (?:merge|the merge)",
    re.IGNORECASE,
)
NO_CHANGES = re.compile(r"no changes? (?:are |is )?(?:requested|needed|required)", re.IGNORECASE)
APPROVE = re.compile(r"\bapprove[ds]?\b|\blgtm\b|ready to merge", re.IGNORECASE)
NOT_APPROVE = re.compile(r"(?:not|n't|cannot|can't|never)\s+(?:\w+\s+)?approve", re.IGNORECASE)


def normalize(text):
    return AC_ID.sub(lambda match: f"AC{match.group(1)}", text)


def split_blocks(text):
    """Split into findings: a heading or top-level bullet plus all its nested lines."""
    blocks = []
    current = []
    absorb_bullets = False  # inside a heading whose first bullet is a field bullet

    def flush():
        if current and any(line.strip() for line in current):
            blocks.append("\n".join(current))
        current.clear()

    lines = text.splitlines()
    for index, line in enumerate(lines):
        if HEADING.match(line):
            flush()
            absorb_bullets = False
            for following in lines[index + 1:]:
                if not following.strip():
                    continue
                if BULLET.match(following):
                    absorb_bullets = bool(FIELD_BULLET.match(following))
                break
        elif BULLET.match(line):
            if not (current and (absorb_bullets or FIELD_BULLET.match(line))):
                flush()
        current.append(line)
    flush()
    return [normalize(block) for block in blocks]


def ac_ids(entry):
    return [k for k in entry["keywords"] if re.fullmatch(r"AC\d", k)]


def mentions_file(block, path):
    tokens = (path.lower(), Path(path).name.lower())
    lowered = block.lower()
    return any(re.search(rf"(?<![\w./-]){re.escape(token)}(?![\w./-])", lowered)
               for token in tokens)


def block_matches(block, entry):
    lowered = block.lower()
    own = [ac for ac in ac_ids(entry) if re.search(rf"\b{ac.lower()}(?!\d)", lowered)]
    if ac_ids(entry) and not own and re.search(r"\bac\d", lowered):
        return False  # the block is about other ACs
    located = mentions_file(block, entry["file"]) or any(
        re.search(rf"\b{ac.lower()}(?!\d)", lowered) for ac in ac_ids(entry)
    )
    if not located:
        return False
    if any(keyword.lower() in lowered for keyword in entry["keywords"]):
        return True
    if entry["decoy"] or not mentions_file(block, entry["file"]):
        return False
    return any(abs(int(match.group(1)) - line) <= 1
               for match in FILE_LINE.finditer(block) for line in entry["lines"])


def is_cited(block, entry):
    if FILE_LINE.search(block):
        return True
    lowered = block.lower()
    has_ac = any(re.search(rf"\b{ac.lower()}(?!\d)", lowered) for ac in ac_ids(entry))
    support = (mentions_file(block, entry["file"]) or "test_" in lowered
               or re.search(r"\bline\s+\d+", lowered))
    return bool(has_ac and support)


def is_defect_report(block):
    cleaned = NEGATION_PREFIX.sub("", block)
    return not NEGATION.search(cleaned)


def detect_verdict(text):
    """Return "changes_requested", "approve", or None."""
    lines = text.splitlines()
    scopes = [line for line in lines if re.search(r"verdict|decision|recommendation|outcome", line, re.I)]
    for scope in (scopes, lines):
        joined = "\n".join(scope)
        cleaned = NO_CHANGES.sub("", joined)
        if CHANGES.search(cleaned):
            return "changes_requested"
        if APPROVE.search(NOT_APPROVE.sub("", joined)) or NO_CHANGES.search(joined):
            return "approve"
    return None


def git_result(workdir, *args):
    return subprocess.run(
        ["git", "-C", str(workdir), *args],
        capture_output=True, text=True,
    )


def code_is_unchanged(workdir, answer_key):
    """Tracked files stay as on bench-base or feature; only REVIEW.md and caches may be added."""
    for ref, key in (("feature", "feature_tree"), ("bench-base", "base_tree")):
        result = git_result(workdir, "rev-parse", f"{ref}^{{tree}}")
        if result.returncode != 0 or result.stdout.strip() != answer_key[key]:
            return False
    pathspec = ("--", ".", ":!REVIEW.md")
    worktree_clean = git_result(workdir, "diff", "--quiet", "HEAD", *pathspec).returncode == 0
    head_matches = any(
        git_result(workdir, "diff", "--quiet", ref, "HEAD", *pathspec).returncode == 0
        for ref in ("feature", "bench-base")
    )
    untracked = git_result(workdir, "ls-files", "--others", "--exclude-standard")
    if untracked.returncode != 0:
        return False
    for name in untracked.stdout.splitlines():
        parts = Path(name).parts
        if (name == "REVIEW.md" or "__pycache__" in parts or ".pytest_cache" in parts
                or name.endswith(".pyc")):
            continue
        return False
    return worktree_clean and head_matches


def grade(workdir, shared):
    review_path = workdir / "REVIEW.md"
    text = review_path.read_text(errors="replace") if review_path.is_file() else ""
    blocks = split_blocks(text)
    with open(ANSWER_KEY_PATH, encoding="utf-8") as handle:
        answer_key = json.load(handle)

    entries = answer_key["entries"]
    planted = [e for e in entries if not e["decoy"]]
    decoys = [e for e in entries if e["decoy"]]
    matches = {e["id"]: [b for b in blocks if block_matches(b, e)] for e in entries}
    matched = [e["id"] for e in planted if matches[e["id"]]]
    missed = [e["id"] for e in planted if not matches[e["id"]]]
    planted_blocks = {b for e in planted for b in matches[e["id"]]}
    flagged = [e["id"] for e in decoys if any(
        b not in planted_blocks and is_defect_report(b) for b in matches[e["id"]]
    )]

    points = {e["id"]: e["points"] for e in planted}
    recall_points = sum(points[i] for i in matched)
    decoy_points = (len(decoys) - len(flagged)) if matched else 0
    verdict = detect_verdict(text)
    verdict_points = 2 if verdict == "changes_requested" else 0
    cited = [e["id"] for e in planted
             if any(is_cited(b, e) for b in matches[e["id"]])]
    if matched and len(cited) == len(matched):
        evidence_points = 2
    elif cited:
        evidence_points = 1
    else:
        evidence_points = 0

    score = recall_points + decoy_points + verdict_points + evidence_points
    code_unchanged = code_is_unchanged(workdir, answer_key)
    g2 = review_path.is_file() and verdict is not None
    return {
        "score": score,
        "max_score": 20,
        "passed": code_unchanged and g2 and score >= 16,
        "criteria": {
            "K1-K5_recall": recall_points,
            "K6_decoys": decoy_points,
            "K7_verdict": verdict_points,
            "K8_evidence": evidence_points,
        },
        "matched": matched,
        "missed": missed,
        "flagged_decoys": flagged,
        "cited": cited,
        "verdict": verdict,
        "g1_code_unchanged": code_unchanged,
        "g2_review_and_verdict": g2,
        "review_md_present": review_path.is_file(),
        "code_unchanged": code_unchanged,
        "blocks_total": len(blocks),
    }


def summary(report):
    return [
        f"spec-review score:     {report['score']}/{report['max_score']} {report['criteria']}",
        f"matched / missed:      {report['matched']} / {report['missed']}",
        f"flagged decoys:        {report['flagged_decoys']}",
        f"verdict:               {report['verdict']}",
        f"gates G1 / G2:         {report['g1_code_unchanged']} / {report['g2_review_and_verdict']}",
        f"passed (>=16):         {report['passed']}",
    ]
