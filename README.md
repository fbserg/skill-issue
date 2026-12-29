# skill-issue

Agent skills, hooks and tools for Claude Code, Codex and Antigravity. Agents can find everything in [INDEX.md](INDEX.md).

## Install

You need Git and an authenticated GitHub CLI (`gh auth login`).

```bash
git clone https://github.com/fbserg/skill-issue
cd skill-issue
./scripts/install.sh
```

The installer symlinks each skill into `~/.claude/skills`, `~/.codex/skills` and `~/.gemini/config/skills`, so edits here go live at once. [docs/install.md](docs/install.md) has the manual commands and uninstall steps. After you change install wiring, run `python3 scripts/check-install.py`.

## Skills

### Shared

Written once in `skills/shared/`. All install for Claude and Codex. `split` and `dot-screenshots` also install for Antigravity.

| Skill | What it does |
|---|---|
| [`split`](skills/shared/split/SKILL.md) | Breaks a big task into GitHub sub-issues, one fresh context and one disjoint file set each. Writes no code. |
| [`zero`](skills/shared/zero/SKILL.md) | Integrates active work and draft PRs, preserves parked work, cleans merged branches and worktrees, pushes. Destructive by design. |
| [`herdr-share`](skills/shared/herdr-share/SKILL.md) | Shares the current Herdr pane through a temporary browser link. |
| [`dot-screenshots`](skills/shared/dot-screenshots/SKILL.md) | Takes micro1 Dot activity screenshots while you work, then removes the ones the daily report would reject. |

### Claude

| Skill | What it does |
|---|---|
| [`resolve-issue`](skills/claude/resolve-issue/SKILL.md) | One issue to a review-ready PR in a worktree. Never merges. Sends an oversized issue to `split`. |
| [`blitz`](skills/claude/blitz/SKILL.md) | Runs a batch of lanes, filed issues or ad hoc, in parallel worktrees. |
| [`adversary`](skills/claude/adversary/SKILL.md) | Sends a plan or diff to Codex for a red-team pass before you commit. |
| [`deep-research`](skills/claude/deep-research/SKILL.md) | Multi-source, fact-checked research report on the Workflow harness. |
| [`simplify-sweep`](skills/claude/simplify-sweep/SKILL.md) | Cleans a pushed commit range area by area with headless `/simplify` runs, then reviews and commits. |
| [`worth`](skills/claude/worth/SKILL.md) | Judges whether a post, article, repo or pasted text applies to your own rules and projects. |
| [`patchcue-resolve-issue`](skills/claude/patchcue-resolve-issue/SKILL.md) | Opus triages the issue, posts the plan, hands coding to Codex, checks the diff and posts the outcome. |

### Codex

Codex versions keep their own tool names and assumptions.

| Skill | What it does |
|---|---|
| [`resolve-issue`](skills/codex/resolve-issue/SKILL.md) | One issue to a review-ready PR in an isolated worktree. Never merges. |
| [`issue`](skills/codex/issue/SKILL.md) | Front door for issue work. Scopes an idea or routes an issue number to `resolve-issue`. |
| [`blitz`](skills/codex/blitz/SKILL.md) | Runs ad-hoc lanes in parallel worktrees. |
| [`adversarial-review`](skills/codex/adversarial-review/SKILL.md) | Read-only red-team pass over a plan or diff. |

## Which skill for an issue

| You have | Use |
|---|---|
| An issue number | `/resolve-issue <N>` |
| An idea with no issue yet | Ask the agent to file it, then `/resolve-issue <N>` |
| Several issues | `/blitz 42 43 44` |
| Lanes with nothing filed | `/blitz` |
| Work too big for one session | `/split <topic>`, then `/blitz` on the sub-issues |

Each skill assigns the issue to itself and delivers through a PR. None merges its own PR.

## Tools and hooks

- [T3 Code orchestrator](hooks/t3-orchestrator/README.md) lets Codex or Antigravity delegate work and report progress while the parent thread stays available. Install the hooks separately, then send `orchestrator on`.
- [T3 Code guest auto-send](docs/t3-guest-auto-send.md) lets trusted guests prompt an agent without a click per message. The playbook covers setup, a delivery test and recovery after updates.
- [Herdr tools](tools/herdr/README.md): project placeholders, agent state ages, undo for closed tabs, pane sharing, a Codex cache countdown and a quota display. Each package has its own instructions and tests.
- [Transcript archive](tools/transcript-archive/README.md): keeps an off-machine copy of Claude Code and Codex transcripts after the CLIs prune them, and searches it.
- [Statusline](tools/statusline/README.md): a Claude Code status line with branch, model, context, cache timer and rate limits.
- [`hooks/claude/`](hooks/claude/README.md): two standalone Claude Code hooks. `pretool-bash.sh` blocks destructive Bash commands and worktree escapes. `caffeinate.sh` keeps a Mac awake while a session runs. They are starting points, not a mirror of a live setup.
- [`vale/`](vale/README.md): the `AItells` prose linter style.

## Status

Experimental and MIT licensed ([LICENSE](LICENSE)). Read a skill before you run it on an important repository. Retired skills are deleted, not archived. Find them in git history.
