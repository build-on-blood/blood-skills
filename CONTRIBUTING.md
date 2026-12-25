# Contributing to Blood Skills

## Skill format

1. One folder per skill: `skills/<skill-name>/SKILL.md`. The folder name equals the frontmatter `name`.
2. Names are lowercase kebab-case and start with `blood-`.
3. Frontmatter is delimited by `---` lines and contains `name` and `description`. The description says what the skill does and when to use it.
4. The body has a top-level heading and a procedure. Claims about compiler behavior must be verified against the pinned Blood version and say which version.
5. Use repository-relative paths, `~/.blood/...`, or environment variables such as `BLOOD_BIN`. No personal paths, emails, hostnames, or secrets.
6. Link related tools instead of copying large files.

## Workflow

1. Fork, branch (`feat/<skill-name>` or `docs/<short-name>`), and edit.
2. Run `python3 scripts/lint_skills.py` and paste the output into the pull request.
3. Open a pull request against `main`.

Organization-wide rules: [ORG-RULES.md](https://github.com/build-on-blood/.github/blob/main/ORG-RULES.md).
