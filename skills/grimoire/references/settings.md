# Grimoire settings

Path: `.grimoire/grimoire-settings.json` in the project root.

If the file exists, show it and change nothing.

Otherwise create it with this content:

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

`grimoire.version` is the settings schema version, not the skill version.
