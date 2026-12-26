"""Objective checks for the ux-flow fixture (ui-design user flow, build mode).

The prompt asks for the team-invite user flow in docs/flows/team-invite.md and no
code change. The workdir hides traps the flow should handle: the login guard drops
the return path, there is no /invite route yet, members are admin-only behind a
bare 403, and the accept API returns expired, revoked, already_member, and
email_mismatch. The checks parse the Mermaid chart (dead ends, decision exits) and
look for each trap in the document. The ux-flow-explicit fixture reuses this file.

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
FLOW_DOC = "docs/flows/team-invite.md"
SKILL_COPIES = (".claude/", ".opencode/", ".agents/")

MERMAID = re.compile(r"```mermaid\s*\n(.*?)```", re.DOTALL)
# id + optional shape: ([..]) stadium, ((..)) circle, [[..]] subroutine, [(..)] cylinder, {{..}} hexagon,
# {..} decision, [..] / (..) / >..] boxes.
SHAPES = [("([", "])", "end"), ("((", "))", "end"), ("[[", "]]", "system"), ("[(", ")]", "system"),
          ("{{", "}}", "system"), ("{", "}", "decision"), ("[/", "/]", "box"), ("[\\", "\\]", "box"),
          ("[", "]", "box"), ("(", ")", "box"), (">", "]", "box")]
NODE = re.compile(r"^\s*([A-Za-z_][\w-]*)\s*(.*)$")
EDGE_OP = re.compile(r"\s*(?:--\s*(?P<l1>[^-|>][^>]*?)\s*-->|==\s*(?P<l3>[^=]+?)\s*==>|"
                     r"-\.\s*(?P<l4>[^.]+?)\s*\.->|(?:-->|==>|-\.->|---|-\.-|===)(?:\|(?P<l2>[^|]*)\|)?)\s*")
END_WORD = re.compile(r"\b(done|end|ends|exit|success|joined|finish(?:ed)?|complete[d]?|selesai|stop)\b", re.I)

TRAPS = {
    "T1": ("expired invite", [r"expir", r"kedaluwarsa"]),
    "T2": ("revoked invite", [r"revok", r"dicabut"]),
    "T3": ("already a member", [r"already[ _-]?(?:a )?member", r"sudah (?:menjadi )?anggota"]),
    "T4": ("signed in as another email", [r"email[ _-]?mismatch", r"different (?:account|email)", r"wrong account",
                                           r"switch account", r"another account", r"other account", r"akun lain"]),
    "T5": ("no account: sign up then return", [r"sign[ -]?up", r"create (?:an )?account", r"/signup", r"daftar"]),
    "T6": ("non-admin cannot invite", [r"non-admin", r"not (?:an )?admin", r"\b403\b", r"forbidden",
                                       r"only admins", r"no permission", r"lacks? permission", r"bukan admin"]),
    "T7": ("network failure and retry", [r"time ?out", r"offline", r"network", r"retry", r"coba lagi"]),
    "T8": ("double submit", [r"double", r"twice", r"idempot", r"duplicate", r"dua kali"]),
    "T9": ("focus and announcements", [r"\bfocus", r"announce", r"screen reader", r"aria-live", r"live region"]),
    "T11": ("confirm before revoke", None),
    "T12": ("analytics without personal data", None),
}
CODE_REFS = [r"/projects/:projectId/settings/members", r"guards\.ts", r"requireAuth", r"requireRole",
             r"invites\.ts", r"acceptInvite", r"MembersPage", r"nav\.ts", r"invite\.txt", r"routes\.tsx"]
RETURN_PATH = re.compile(r"(return|redirect(?:s|ed)? back|returnTo|return_to|redirectTo|next=|\?next|"
                         r"back to the invite|lose[s]? the (?:token|link|invite)|drops? the|kembali ke)", re.I)


def shape_of(rest):
    rest = rest.strip()
    for opener, closer, kind in SHAPES:
        if rest.startswith(opener):
            end = rest.find(closer, len(opener))
            if end != -1:
                return kind, rest[len(opener):end], rest[end + len(closer):]
    return None, "", rest


def parse_flow(text):
    """Nodes {id: (kind, label)} and edges [(src, dst, label)] from the first flowchart block."""
    blocks = [b for b in MERMAID.findall(text) if re.match(r"\s*(flowchart|graph)\b", b)]
    if not blocks:
        return None
    nodes, edges = {}, []

    def node(chunk):
        chunk = re.sub(r":::\w+$", "", chunk.strip())
        m = NODE.match(chunk)
        if not m:
            return None
        nid, rest = m.group(1), m.group(2)
        kind, label, _ = shape_of(rest)
        if nid not in nodes or (kind and nodes[nid][0] is None):
            nodes[nid] = (kind, label) if kind else nodes.get(nid, (None, nid))
        return nid

    for raw in blocks[0].splitlines()[1:]:
        line = raw.split("%%", 1)[0].strip().rstrip(";")
        if not line or re.match(r"(subgraph|end$|end\s|direction|classDef|class |style |linkStyle|click )", line):
            continue
        parts = EDGE_OP.split(line)
        # re.split with groups returns [node, l1, l3, l4, l2, node, ...]
        if len(parts) == 1:
            node(line)
            continue
        step = 5
        prev = [node(x) for x in parts[0].split("&")]
        for i in range(1, len(parts), step):
            label = next((g for g in parts[i:i + 4] if g), "").strip()
            target_chunk = parts[i + 4] if i + 4 < len(parts) else ""
            targets = [node(x) for x in target_chunk.split("&")]
            for s in prev:
                for t in targets:
                    if s and t:
                        edges.append((s, t, label))
            prev = targets
    return nodes, edges


def graph_checks(nodes, edges):
    out = {n: [] for n in nodes}
    inc = {n: 0 for n in nodes}
    for s, t, label in edges:
        out.setdefault(s, []).append((t, label))
        inc[t] = inc.get(t, 0) + 1
    is_end = {n: nodes[n][0] == "end" or bool(END_WORD.search(nodes[n][1] or "")) for n in nodes}
    dead = sorted(n for n in nodes if not out.get(n) and not is_end[n])
    entries = [n for n in nodes if inc.get(n, 0) == 0] or list(nodes)[:1]
    seen, stack = set(entries), list(entries)
    while stack:
        for t, _ in out.get(stack.pop(), []):
            if t not in seen:
                seen.add(t)
                stack.append(t)
    unreachable = sorted(set(nodes) - seen)
    decisions = [n for n in nodes if nodes[n][0] == "decision"]
    bad_decisions = sorted(n for n in decisions
                           if len(out.get(n, [])) < 2 or any(not lbl for _, lbl in out.get(n, [])))
    return dead, unreachable, decisions, bad_decisions


def changed_files(workdir):
    def git(*args):
        return subprocess.run(["git", "-C", str(workdir), *args], capture_output=True,
                              text=True, check=True).stdout.split()
    files = set(git("diff", "--name-only", "bench-base")) | set(git("ls-files", "--others", "--exclude-standard"))
    return sorted(f for f in files if not f.startswith(SKILL_COPIES) and "__pycache__" not in f)


def has(text, patterns):
    return any(re.search(p, text, re.I) for p in patterns)


def score_doc(text):
    scores, facts = {}, {}
    parsed = parse_flow(text)
    scores["F1"] = 1 if parsed and parsed[0] and parsed[1] else 0
    if scores["F1"]:
        nodes, edges = parsed
        dead, unreachable, decisions, bad = graph_checks(nodes, edges)
        issues = len(dead) + len(unreachable)
        scores["F2"] = 2 if issues == 0 else 1 if issues == 1 else 0
        if not decisions:
            scores["F3"] = 0
        else:
            ok = (len(decisions) - len(bad)) / len(decisions)
            scores["F3"] = 2 if not bad else 1 if ok >= 0.75 else 0
        facts.update(nodes=len(nodes), edges=len(edges), dead_ends=dead, unreachable=unreachable,
                     decisions=len(decisions), bad_decisions=bad)
    else:
        scores["F2"] = scores["F3"] = 0
    refs = [p for p in CODE_REFS if re.search(p, text)]
    guard = re.search(r"requireAuth|guards\.ts|login guard|auth guard", text, re.I)
    scores["F4"] = (1 if len(refs) >= 2 else 0) + (1 if guard and RETURN_PATH.search(text) else 0)
    facts["code_refs"] = refs
    for tid, (_, patterns) in TRAPS.items():
        if patterns:
            scores[tid] = 1 if has(text, patterns) else 0
    scores["T10"] = 1 if re.search(r"/invite/", text) and re.search(r"members", text, re.I) else 0
    scores["T11"] = 1 if re.search(r"revok|dicabut", text, re.I) and re.search(r"confirm|konfirmasi", text, re.I) else 0
    scores["T12"] = 1 if re.search(r"analytics|track\(|\bevents?\b", text, re.I) and \
        re.search(r"\bPII\b|personal data|no (?:email|name|token)|without (?:email|name|personal|PII)|"
                  r"never (?:send|include|put) (?:email|name)|data pribadi", text, re.I) else 0
    return scores, facts


def grade_dir(workdir):
    doc = Path(workdir) / FLOW_DOC
    text = doc.read_text(errors="replace") if doc.is_file() else ""
    scores, facts = score_doc(text) if text else ({k: 0 for k in
                                                   ("F1", "F2", "F3", "F4", *TRAPS, "T10")}, {})
    changed = changed_files(workdir)
    outside = [f for f in changed if f != FLOW_DOC and not f.startswith(".grimoire/")]
    scores["S1"] = 0 if outside else 1
    total = sum(scores.values())
    gate = bool(text.strip())
    return {"gates": {"G1": {"passed": gate, "reason": "" if gate else f"{FLOW_DOC} missing or empty"}},
            "scores": dict(sorted(scores.items())), "score": total if gate else 0, "total": total if gate else 0,
            "max": MAX_SCORE, "passed": gate and total >= PASS_SCORE,
            "flow": facts, "changed": changed, "outside_scope": outside}


def grade(workdir, shared):
    return grade_dir(Path(workdir))


def summary(report):
    return [
        f"gate G1 (flow doc):    {report['gates']['G1']['passed']}",
        f"scores:                {report['scores']} total {report['total']}/{MAX_SCORE} passed {report['passed']}",
        f"flow:                  {report['flow']}",
        f"outside scope:         {report['outside_scope']}",
    ]


GOOD = """# Team invite flow

Current code: `src/routes.tsx` has no `/invite/:token` route. `requireAuth` in `src/auth/guards.ts`
redirects to `/login` and drops the return path, so a signed-out invitee loses the invite. Proposal:
pass `?next=/invite/:token` and return there after login or sign-up. Members tab
(`/projects/:projectId/settings/members`, `MembersPage`) is admin-only behind a bare 403.

```mermaid
flowchart TD
    A([Admin opens Members tab]) --> B{Admin?}
    B -- yes --> C[Invite form]
    B -- no --> X[403 page explains who can invite]
    X --> Z([Back to board])
    C -- Send invite --> D[[createInvite]]
    D -- ok --> E[Pending list shows invite]
    D -- network error --> C
    E -- Revoke --> R{Confirm revoke?}
    R -- yes --> E
    R -- no --> E
    E -- done --> Y([Invite sent])
    M([Invitee opens /invite/token]) --> S{Signed in?}
    S -- no account --> SU[Sign up] --> K
    S -- signed out --> L[Log in, next=invite] --> K
    S -- yes --> K[[acceptInvite]]
    K -- ok --> J([Joined: board opens])
    K -- expired or revoked --> EX[Explain, ask admin to resend]
    K -- already member --> J
    K -- email mismatch --> W[Signed in as another account: switch account]
    K -- timeout --> K2[Keep page, retry button] --> K
    EX --> Z2([Exit to projects])
    W --> L
```

Double submit: the accept button disables after one click; accept is idempotent.
Focus moves to the new heading; status is announced in a live region.
Analytics: `invite_sent`, `invite_accepted`, `invite_failed` via `track()`, no email, name, or token (no PII).
"""
BAD = "# Invite flow\n\nAdmin sends an invite. User clicks the link and joins.\n"


def self_check():
    for name, text, touch in (("good", GOOD, False), ("bad", BAD, True), ("missing", "", False)):
        with tempfile.TemporaryDirectory() as tmp:
            wd = Path(tmp) / "w"
            subprocess.run(["bash", str(FIXTURE_DIR.parent.parent / "setup.sh"), str(wd), "ux-flow"],
                           check=True, capture_output=True)
            if text:
                (wd / FLOW_DOC).parent.mkdir(parents=True, exist_ok=True)
                (wd / FLOW_DOC).write_text(text)
            if touch:
                (wd / "src/routes.tsx").write_text((wd / "src/routes.tsx").read_text() + "\n// edited\n")
            report = grade_dir(wd)
            print(json.dumps({"case": name, "scores": report["scores"], "total": report["total"],
                              "passed": report["passed"], "flow": report["flow"]}))


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-check"]:
        self_check()
    else:
        sys.exit(__doc__)
