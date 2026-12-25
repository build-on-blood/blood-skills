#!/usr/bin/env python3
"""Lint skills/*/SKILL.md.

Checks:
  - at least one skill exists
  - frontmatter delimited by --- with non-empty name and description
  - name equals the folder name, is lowercase kebab-case, and starts with blood-
  - description is a single line of reasonable length (20..500 chars)
  - body has a top-level '# ' heading
  - no tab characters, no trailing whitespace, file ends with a newline
  - no banned private strings, personal paths, or secret patterns
  - relative Markdown links resolve

Exit code 0 = PASS, 1 = FAIL.
"""
from __future__ import annotations

from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
NAME = re.compile(r"^blood-[a-z0-9]+(-[a-z0-9]+)*$")
# Privacy patterns are stored hex-encoded so this checker does not itself contain the strings it screens for.
BANNED = [bytes.fromhex(h).decode("utf-8") for h in [
    "5c627a65655c62",
    "7a62697473",
    "636865657a",
    "636173696e6f",
    "736f6369657479",
    "5c6278616f5c62",
    "6d65726d616964",
    "657665726e6f6465",
    "686f6f6b666f726765",
    "5c6267726f6b5c62",
    "2f686f6d652f626f78",
    "633a5c5c7573657273",
    "6768705f",
    "6769746875625f7061745f",
    "5c62736b2d",
    "40676d61696c",
    "406d61696c5c2e",
]]


def parse_frontmatter(text: str) -> tuple[dict[str, str] | None, str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, text
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            fm: dict[str, str] = {}
            for raw in lines[1:i]:
                if not raw.strip():
                    continue
                if ":" not in raw:
                    return None, text
                k, v = raw.split(":", 1)
                fm[k.strip()] = v.strip()
            return fm, "\n".join(lines[i + 1:])
    return None, text


def main() -> int:
    errors: list[str] = []
    skill_files = sorted(SKILLS.glob("*/SKILL.md"))
    if not skill_files:
        errors.append("no skills/*/SKILL.md found")
    for extra in sorted(SKILLS.iterdir()) if SKILLS.is_dir() else []:
        if extra.is_dir() and not (extra / "SKILL.md").is_file():
            errors.append(f"{extra.name}: folder has no SKILL.md")

    for path in skill_files:
        rel = path.relative_to(ROOT).as_posix()
        text = path.read_text(encoding="utf-8")
        fm, body = parse_frontmatter(text)
        if fm is None:
            errors.append(f"{rel}: missing or malformed frontmatter")
            continue
        name = fm.get("name", "")
        desc = fm.get("description", "")
        if not name:
            errors.append(f"{rel}: frontmatter name is empty")
        elif name != path.parent.name:
            errors.append(f"{rel}: name '{name}' does not match folder '{path.parent.name}'")
        if name and not NAME.match(name):
            errors.append(f"{rel}: name must be lowercase kebab-case starting with blood-")
        if not desc:
            errors.append(f"{rel}: frontmatter description is empty")
        elif not 20 <= len(desc) <= 500:
            errors.append(f"{rel}: description length {len(desc)} outside 20..500")
        if not any(l.startswith("# ") for l in body.splitlines()):
            errors.append(f"{rel}: body has no top-level '# ' heading")
        if "\t" in text:
            errors.append(f"{rel}: contains tab characters")
        for n, line in enumerate(text.splitlines(), 1):
            if line != line.rstrip():
                errors.append(f"{rel}:{n}: trailing whitespace")
        if not text.endswith("\n"):
            errors.append(f"{rel}: does not end with a newline")
        low = text.lower()
        for pat in BANNED:
            if re.search(pat, low):
                errors.append(f"{rel}: banned or private pattern found: {pat}")
        for target in re.findall(r"\]\(([^)]+)\)", body):
            if "://" in target or target.startswith("#"):
                continue
            if not (path.parent / target.split("#")[0]).exists():
                errors.append(f"{rel}: relative link target missing: {target}")
        print(f"checked {rel}: name={name!r} description_chars={len(desc)}")

    for e in errors:
        print(f"ERROR: {e}")
    print(f"skills: {len(skill_files)}")
    print("PASS" if not errors else f"FAIL ({len(errors)} errors)")
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
