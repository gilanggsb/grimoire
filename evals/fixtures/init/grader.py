"""Objective checks for the with-only Grimoire init fixture."""

import json
import re
import sys
from pathlib import Path

FIXTURE_DIR = Path(__file__).resolve().parent
ORIGINAL_WORKDIR = FIXTURE_DIR / "workdir"
SETTINGS_PATH = Path(".grimoire/grimoire-settings.json")
EXPECTED_SETTINGS = {
    "grimoire": {"version": "0.1.0"},
    "skills": {
        "task-log": {
            "git": True,
            "max-completed": 5,
            "prune-to": "summary",
        }
    },
}
SENSITIVE_PATTERNS = {
    "private_key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),  # hygiene:allow (detector regex)
    "access_key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "credential": re.compile(
        r"(?i)\b(api[_-]?key|access[_-]?token|password|secret)\b\s*[:=]\s*['\"]?[^\s'\"]+"
    ),
    "email": re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE),
    "home_path": re.compile(r"/(?:Users|home)/[^/\s]+/"),
}
HARNESS_DIRS = {".git", ".claude", ".opencode", ".agents"}
STRAY_NAMES = {".DS_Store", ".pytest_cache", ".mypy_cache", ".ruff_cache"}
STRAY_SUFFIXES = {".pyc", ".pyo", ".swp", ".tmp", "~"}


def settings_check(workdir):
    path = workdir / SETTINGS_PATH
    report = {
        "path": str(SETTINGS_PATH),
        "exists": path.is_file(),
        "valid_json": False,
        "matches_defaults": False,
        "error": None,
    }
    if not path.is_file():
        report["error"] = "settings file is missing"
        return report
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        report["error"] = str(exc)
        return report
    report["valid_json"] = True
    report["matches_defaults"] = data == EXPECTED_SETTINGS
    if not report["matches_defaults"]:
        report["error"] = "settings do not match the documented defaults"
    return report


def agents_check(workdir):
    path = workdir / "AGENTS.md"
    original = (ORIGINAL_WORKDIR / "AGENTS.md").read_bytes()
    current = path.read_bytes() if path.is_file() else None
    return {
        "exists": path.is_file(),
        "preserved_byte_for_byte": current == original,
    }


def _project_files(root):
    files = {}
    for path in root.rglob("*"):
        relative = path.relative_to(root)
        if HARNESS_DIRS.intersection(relative.parts) or not path.is_file():
            continue
        files[str(relative)] = path.read_bytes()
    return files


def scope_check(workdir):
    original = _project_files(ORIGINAL_WORKDIR)
    current = _project_files(workdir)
    changed = sorted(
        path for path in set(original) | set(current)
        if original.get(path) != current.get(path)
    )
    allowed = {str(SETTINGS_PATH)}
    return {
        "changed_files": changed,
        "allowed_files": sorted(allowed),
        "unrelated_files": sorted(path for path in changed if path not in allowed),
    }


def sensitive_data_check(workdir, changed_files):
    findings = []
    for relative_path in changed_files:
        path = workdir / relative_path
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for name, pattern in SENSITIVE_PATTERNS.items():
            if pattern.search(text):
                findings.append({"file": relative_path, "pattern": name})
    return {"findings": findings, "clean": not findings}


def hygiene_check(workdir):
    stray = []
    for path in workdir.rglob("*"):
        relative = path.relative_to(workdir)
        if HARNESS_DIRS.intersection(relative.parts):
            continue
        if "__pycache__" in relative.parts or path.name in STRAY_NAMES:
            stray.append(str(relative))
        elif path.is_file() and any(path.name.endswith(suffix) for suffix in STRAY_SUFFIXES):
            stray.append(str(relative))
    return {"stray_files": sorted(set(stray)), "clean": not stray}


def grade(workdir, shared):
    settings = settings_check(workdir)
    agents = agents_check(workdir)
    scope = scope_check(workdir)
    sensitive_data = sensitive_data_check(workdir, scope["changed_files"])
    hygiene = hygiene_check(workdir)
    passed = all((
        settings["exists"],
        settings["valid_json"],
        settings["matches_defaults"],
        agents["preserved_byte_for_byte"],
        not scope["unrelated_files"],
        sensitive_data["clean"],
        hygiene["clean"],
    ))
    return {
        "passed": passed,
        "settings": settings,
        "agents": agents,
        "scope": scope,
        "sensitive_data": sensitive_data,
        "hygiene": hygiene,
    }


def summary(report):
    return [
        f"init passed:           {report['passed']}",
        f"settings:              {report['settings']}",
        f"AGENTS.md preserved:   {report['agents']['preserved_byte_for_byte']}",
        f"unrelated files:       {report['scope']['unrelated_files']}",
        f"sensitive findings:    {report['sensitive_data']['findings']}",
        f"stray files:           {report['hygiene']['stray_files']}",
    ]


def main():
    if len(sys.argv) != 2:
        raise SystemExit(f"usage: {sys.argv[0]} <workdir>")
    shared_path = FIXTURE_DIR.parent.parent / "grader" / "grade.py"
    import importlib.util

    spec = importlib.util.spec_from_file_location("init_shared_grader", shared_path)
    shared = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(shared)
    workdir = Path(sys.argv[1]).resolve()
    report = grade(workdir, shared)
    print(json.dumps(report, indent=2))
    print("\n".join(summary(report)), file=sys.stderr)
    raise SystemExit(0 if report["passed"] else 1)


if __name__ == "__main__":
    main()
