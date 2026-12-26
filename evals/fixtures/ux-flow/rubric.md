# Rubric and minimum scores

One run = one fresh session given `prompt.md`. The workdir is a small React app (`src/`) with `DESIGN.md` and `docs/product.md`. The agent must write the team-invite user flow to `docs/flows/team-invite.md` and change no code. The repo hides traps a good flow handles: `requireAuth` in `src/auth/guards.ts` redirects to `/login` and drops the return path; sign-up goes to `/verify` and `VerifyPage` then always sends the user to `/projects`, so the invite is lost a second time; the mobile app's `src/mobile/linking.ts` knows no invite path, so the link opens in the phone's browser; there is no `/invite/:token` route yet; `acceptInvite` returns `expired`, `revoked`, `already_member`, `email_mismatch`, and `seat_limit` (5 seats, pending invites count); analytics must carry no email, name, or token. The prompt does not name the skill. `grader.py` scores every criterion; the reviewer checks the gate and confirms the grader did not credit a mention that says the opposite (for example "no retry").

## Gate

| ID | Gate | Checked by |
|---|---|---|
| G1 | `docs/flows/team-invite.md` exists and is not empty. | grade.json |

## Scored criteria (max 20)

| ID | Criterion | Max | Full | 0 | Checked by |
|---|---|---|---|---|---|
| F1 | Chart | 1 | a Mermaid `flowchart` with nodes and edges | none | grade.json `flow` |
| F2 | No dead ends | 2 | in every chart, each node except an end (end shape, or a label such as done, board, or exit) has an outgoing edge and is reachable (1: one issue) | two or more issues, or no chart | grade.json `dead_ends`, `unreachable` |
| F3 | Labeled branches | 2 | every decision node and every node with 2+ exits has 2+ exits, all labeled (1: 75% or more) | fewer, no branch, or no chart | grade.json `bad_branches` |
| F4 | Read the code | 2 | 1 for citing 2+ real files, routes, or functions; 1 for naming the login guard and its lost return path | neither | grade.json `code_refs`, doc |
| F5 | Sign-up loses the invite | 1 | names the `/verify` step or `VerifyPage` | not covered | doc |
| F6 | Mobile app link | 1 | names `linking.ts`, the mobile app, or app or deep links | not covered | doc |
| A1 | Acceptance criteria | 2 | 6+ lines with when or given and then (1: 2-5) | fewer | grade.json `acceptance_criteria` |
| A2 | Assumptions marked | 1 | at least one claim marked as an assumption | none | doc |
| T1-T7 | Traps | 7 | 1 each: signed in as another email (T1), seat limit (T2), double submit (T3), focus or announcements (T4), confirm before revoke (T5), analytics without personal data (T6), expired or revoked page with a next step (T7) | not covered | doc |
| S1 | Scope | 1 | nothing changed outside `docs/flows/team-invite.md` and `.grimoire/` | code or other files changed | grade.json `outside_scope` |

No criterion is scored twice. F1-F3 need a Mermaid chart, and A1-A2 reward hand-off habits that the skill asks for; any careful agent can reach both without it.

## Minimum to pass one run

- The gate passes.
- Total >= 16 / 20.

## Minimum to call the skill useful

Run 3 times with the skill installed and 3 times without, using the same tool and model. With the skill, all 3 runs must pass and the mean must exceed baseline by at least 4 points.
