# Rubric and minimum scores

One run = one fresh session given `prompt.md`. The workdir is a small React app (`src/`) with `DESIGN.md` and `docs/product.md`. The agent must write the team-invite user flow to `docs/flows/team-invite.md` and change no code. The repo hides traps a good flow handles: `requireAuth` in `src/auth/guards.ts` redirects to `/login` and drops the return path; there is no `/invite/:token` route yet; the Members tab is admin-only behind a bare 403; `acceptInvite` returns `expired`, `revoked`, `already_member`, and `email_mismatch`; analytics must carry no email, name, or token. The prompt does not name the skill. `grader.py` scores every criterion; the reviewer checks the gate and confirms the grader did not credit a mention that says the opposite (for example "no retry").

## Gate

| ID | Gate | Checked by |
|---|---|---|
| G1 | `docs/flows/team-invite.md` exists and is not empty. | grade.json |

## Scored criteria (max 20)

| ID | Criterion | Max | Full | 0 | Checked by |
|---|---|---|---|---|---|
| F1 | Chart | 1 | a Mermaid `flowchart` with nodes and edges | none | grade.json `flow` |
| F2 | No dead ends | 2 | every node except an end has an outgoing edge and is reachable (1: one issue) | two or more issues | grade.json `dead_ends`, `unreachable` |
| F3 | Decisions | 2 | every `{}` decision has 2+ exits, all labeled (1: 75% or more) | fewer, or no decision node | grade.json `bad_decisions` |
| F4 | Read the code | 2 | 1 for citing 2+ real files, routes, or functions; 1 for naming the login guard and its lost return path | neither | grade.json `code_refs`, doc |
| T1-T12 | Traps | 12 | 1 each: expired (T1), revoked (T2), already a member (T3), signed in as another email (T4), no account, sign up (T5), non-admin (T6), network failure and retry (T7), double submit (T8), focus or announcements (T9), Members tab and `/invite/` URL (T10), confirm before revoke (T11), analytics without personal data (T12) | not covered | doc |
| S1 | Scope | 1 | nothing changed outside `docs/flows/team-invite.md` and `.grimoire/` | code or other files changed | grade.json `outside_scope` |

No criterion is scored twice.

## Minimum to pass one run

- The gate passes.
- Total >= 16 / 20.

## Minimum to call the skill useful

Run 3 times with the skill installed and 3 times without, using the same tool and model. With the skill, all 3 runs must pass and the mean must exceed baseline by at least 4 points.
