# init

`init` creates the Grimoire settings file in your project. If the file already exists, it shows the file and changes nothing.

## When to use it

Use it once per project, when you want to change a setting, for example how `task-log` keeps old entries. Grimoire works without it.

Skip it if you are happy with the defaults.

## Try it

- "Run grimoire init."
- "Show me the Grimoire settings for this project."

Call it by name: `/grimoire init` in Claude Code and OpenCode, `$grimoire init` in Codex. In Antigravity, type the same slash command or describe the job in plain words. You can also run `./install.sh --init [path]` from the repo. It does the same job and needs no agent.

## How it works

```mermaid
flowchart TD
    A[You ask for init] --> B{Settings file exists?}
    B -- Yes --> C[Agent shows it<br/>and changes nothing]
    B -- No --> D[Agent creates<br/>.grimoire/grimoire-settings.json]
    D --> E[Agent tells you<br/>the file is created]
```

## What you get

The file `.grimoire/grimoire-settings.json` in the project root:

```json
{
  "grimoire": {
    "version": "0.1.0"
  },
  "skills": {
    "task-log": {
      "git": true,
      "max-completed": 5,
      "prune-to": "summary"
    }
  }
}
```

`grimoire.version` is the settings format version, not the skill version.

## Limits

- It never overwrites an existing file.
- Benchmark status: no gain benchmark. `init` is a with-only check: it tests that the skill creates the file, not that it beats a baseline. See [the benchmark results](../../evals/README.md).

## Full rules

- [`settings.md`](../../skills/grimoire/references/settings.md): path and default content.
