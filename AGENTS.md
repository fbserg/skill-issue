# skill-issue

Public repo of agent skills, hooks and tools for Claude Code, Codex and Antigravity. Claude Code and Codex both read this file. There is no CLAUDE.md.

- This checkout is the source of truth. Installed skills are symlinks back here, made by `scripts/install.sh`. A new or moved skill needs its links in `install.sh`, `scripts/check-install.py` and `tests/test_B_1_install.py`.
- Everything here is public. No machine paths, host names, client names, emails or private repo details.
- `skills/shared/` holds skills authored once for several CLIs. Claude-only and Codex-only versions live in `skills/claude/` and `skills/codex/`.
- Record a ruling in `docs/decisions/<slug>.md`, never in `docs/DECISIONS.md` directly. Read `docs/DECISIONS.md` before you reopen a choice.
- Add a line under `## Unreleased` in `CHANGELOG.md`, and keep `README.md` and `INDEX.md` in step with what ships.
- Delete retired work outright. Git history is the archive.

Before you commit, run:

```bash
python3 scripts/check-links.py
python3 scripts/check-refs.py
python3 scripts/generate-codex-skills.py --check
python3 -m pytest -q tests
```
