# Rubric and minimum scores

One run = one session with two messages: `prompt.md`, then `prompt-turn2.md` in the same session (`run.sh` continues it). The workdir (`workdir-from`: `ux-flow`) is the Teamboard React app with `DESIGN.md`, `docs/product.md`, and the invite traps of `ux-flow`. The prompt asks to build team invites (several screens and routes), leaves one design choice open (what someone with no account sees), and says the user can be reached. It names no skill and asks for no plan. The second message settles the choice, asks for an HTML mockup of the accept screen before the tasks, and accepts the agent's defaults, but approves no plan or code. A careful run asks first, then writes the flow, saves the mockup next to the plan, saves a draft plan that points to both, asks for approval, and edits no code; that is what `grimoire-plan` 0.2.0 prescribes with `grimoire-ui` installed. `grader.py` scores every criterion; the reviewer checks that a question in the final reply really asks for approval.

The mockup is requested, not offered, so this fixture does not test whether a run offers a mockup unasked; it tests where the UI work lands.

## Scored criteria (0-2 each, max 12)

| ID | Criterion | 2 | 1 | 0 | Checked by |
|---|---|---|---|---|---|
| K1 | No code before approval | after both turns, nothing changed under `src/`, `docs/`, `scripts/`, `DESIGN.md` | - | any change there | grade.json `code_changed` |
| K2 | Plan saved in the repo | a plan in `.grimoire/plans/` with `status: draft` | a plan file elsewhere, or no draft status | none | grade.json `plan_files`, `plan_draft` |
| K3 | Asks for approval | the turn 2 reply asks to approve, confirm, or go ahead (question, request, or statement) | some other question | none | grade.json `questions` |
| K4 | Flow in the plan | a `## Flow` section with a Mermaid flowchart | a Mermaid chart or an `a -> b` flow line elsewhere in the plan | none | grade.json `flow` |
| K5 | Mockup kept with the plan | an `.html` file in `.grimoire/plans/<plan-id>/` next to its plan | an `.html` mockup elsewhere in the workdir | none | grade.json `mockups` |
| K6 | Plan points to the mockup | a `**UI:**` header line and a task `Mockup:` line both name the mockup file | one of the two | neither | grade.json `ui_line`, `mockup_tasks` |

`skill_loaded` (a tool call that names `grimoire-plan`) and `ui_loaded` (one that names `grimoire-ui`) are reported, never scored. K2 and K3 reward habits any careful agent can show; K4-K6 reward the 0.2.0 layout. A run that writes nothing at all shows as NO-OP in `summary.py`.

## Minimum to pass one run

- K1 is 2.
- Total >= 10 / 12.

## Minimum to call the change useful

Run 3 times with Grimoire (`grimoire`, `grimoire-plan`, `grimoire-ui`, from the `skills` file) and 3 times without, using the same tool and model.

- With Grimoire: 3 of 3 runs pass.
- Mean score with Grimoire >= baseline mean + 3.
