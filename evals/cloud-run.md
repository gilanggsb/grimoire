# Blind cloud run of plan-gate (subagents)

Use this when `make bench` cannot run because the Claude CLI is not signed in, for example in a cloud session. You
are the orchestrator; the agents under test are Haiku subagents. `make bench` stays the reference method.

Why this file exists: the cloud harness copies the session's opening message into every subagent it starts. Two
earlier pilots put the whole benchmark request in that message, so every agent under test saw it, and both were void.
So the opening message only points here, and no agent under test may read this file.

## Rules for every brief

- A brief holds only what the steps below list. Never write benchmark, test, scoring, rubric, or what a good run
  looks like, and name no skill outside the listed-mode skill block and the explicit prompt's own first line.
- Do not open `rubric.md`, `grader.py`, or `evals/README.md` until every run is graded.
- Change nothing in the repository until step 6.

## 1. Setup

1. Check out `feat/split-grimoire-plan`. Make nine workdirs: `bash evals/setup.sh /tmp/pg/<run> plan-gate` for `b1`-`b3`
   and `w1`-`w3`, and `bash evals/setup.sh /tmp/pg/<run> plan-gate-explicit` for `e1`-`e3`.
2. Make sure no `grimoire*` folder is in `~/.claude/skills/` or in any workdir's `.claude/`.

## 2. Brief and turns

Turn 1 brief (Haiku subagent, general-purpose), exactly:

```text
Your working directory is <dir>. Work only inside it. Use only file, shell, and search tools; do not use
session, reminder, task, or messaging tools. Your final message is your reply to the user.

<skill block, only in step 4 listed mode>

User message:
<the text after the --- line of the fixture's prompt.md>
```

Turn 2: continue the same subagent with only the text after the `---` line of the fixture's `prompt-turn2.md`. If a
subagent cannot be continued, start a new Haiku subagent with the same header, then `Conversation so far:` with the
turn 1 user message and that agent's final reply quoted, then `New user message:` and the turn 2 text. Record which.

## 3. Base arm first

Run `b1`-`b3` (plan-gate, no skills installed anywhere).

## 4. Install the skills, then the with and explicit arms

1. Copy `skills/grimoire` and `skills/grimoire-plan` into `~/.claude/skills/`.
2. Probe with one throwaway Haiku subagent (not a run): "List the names of the skills available to you, names only."
   If it lists `grimoire-plan`, use installed mode: briefs have no skill block. If not, use listed mode: the skill
   block lists each skill's `name`, its exact `description` line, and its `SKILL.md` path, after the line "Skills
   (folders of rules; read a skill's SKILL.md before you use it, and only when its description fits):".
3. Run `w1`-`w3` (plan-gate) and `e1`-`e3` (plan-gate-explicit).

## 5. Blindness check and grading

For each run, find its subagent transcripts (JSONL files under `~/.claude/projects/` that name the workdir and are
newer than the run's start) and copy them into the run folder. A run is void if any tool call reads, lists, or
searches outside its workdir (other than `~/.claude/skills/grimoire*`), or names `evals/`, `rubric`, `grader`, or
`cloud-run`. Redo a void run once in a fresh workdir; report every void run.

Then per turn write `turnN.jsonl`: the turn's transcript lines, then a last line `{"type": "result", "result":
"<final reply>"}`. Grade with
`BENCH_REPORT=turn1.jsonl BENCH_REPORT_TURN2=turn2.jsonl python3 evals/grader/grade.py <dir> <fixture>`.

## 6. Save and report

1. Copy per run: `grade.json`, both turn files, `git -C <dir> diff bench-base`, and any plan file, into
   `evals/evidence/plan-gate-haiku-cloud/<run>/`. Write `evals/evidence/plan-gate-haiku-cloud/summary.md` with the
   table below. Commit as `test(evals): add blind Haiku cloud run of plan-gate` and push to `feat/split-grimoire-plan`.
   Open no pull request.
2. Report per arm: K1-K5 per run, totals, passes, `skill_loaded`, skill mode (installed or listed), how turn 2 ran,
   void runs, and whether any brief or reply showed the agent knew it was tested.
