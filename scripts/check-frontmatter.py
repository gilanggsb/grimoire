#!/usr/bin/env python3
"""Parse a SKILL.md frontmatter block as real YAML and check its types.

Usage: check-frontmatter.py FILE [FILE ...]   (use - to read stdin)

check-skills.sh reads frontmatter line by line, so it cannot see YAML that a
strict parser rejects, such as an unquoted description that contains ": ".
This script catches that, plus value types the line checks cannot see. It
prints one "FILE: reason" line per problem and exits 1 if any file failed.
Exit code 3 means PyYAML is not installed.
"""
import sys

try:
    import yaml
except ImportError:
    sys.exit(3)

# The Agent Skills spec caps compatibility at 500 characters.
MAX_COMPATIBILITY_CHARS = 500


def frontmatter(text):
    lines = text.split("\n")
    if not lines or lines[0].rstrip("\r") != "---":
        return None
    for i in range(1, len(lines)):
        if lines[i].rstrip("\r") == "---":
            return "\n".join(lines[1:i])
    return None


def problems(text):
    block = frontmatter(text)
    if block is None:
        return ["frontmatter must open and close with a --- line"]
    try:
        data = yaml.safe_load(block)
    except yaml.YAMLError as err:
        mark = getattr(err, "problem_mark", None)
        where = f" at frontmatter line {mark.line + 1}" if mark else ""
        reason = getattr(err, "problem", None) or str(err).splitlines()[0]
        return [f"frontmatter is not valid YAML{where}: {reason} (quote the value)"]
    if not isinstance(data, dict):
        return ["frontmatter must be a YAML mapping"]

    found = []
    for key in ("name", "description", "license", "compatibility"):
        if key in data and not isinstance(data[key], str):
            found.append(f"{key} must be a string")
    compatibility = data.get("compatibility")
    if isinstance(compatibility, str) and not 1 <= len(compatibility) <= MAX_COMPATIBILITY_CHARS:
        found.append(f"compatibility must be 1-{MAX_COMPATIBILITY_CHARS} characters")
    if "metadata" in data:
        metadata = data["metadata"]
        if not isinstance(metadata, dict):
            found.append("metadata must be a mapping")
        else:
            for key, value in metadata.items():
                if not isinstance(key, str) or not isinstance(value, str):
                    found.append(f"metadata.{key} must be a string (quote it)")
    return found


def main(paths):
    failed = False
    for path in paths:
        if path == "-":
            text = sys.stdin.read()
        else:
            with open(path, encoding="utf-8") as handle:
                text = handle.read()
        for reason in problems(text):
            print(f"{path}: {reason}")
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__.strip(), file=sys.stderr)
        sys.exit(2)
    sys.exit(main(sys.argv[1:]))
