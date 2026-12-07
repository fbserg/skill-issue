# skill-issue

Reusable agent skills and workflow helpers for Claude and Codex.

Agents: see [INDEX.md](INDEX.md) for a flat map of everything.

## Quickstart

```bash
# 1. Prerequisites
gh auth login   # GitHub CLI, authenticated

# 2. Clone and install
git clone https://github.com/fbserg/skill-issue
cd skill-issue
# Follow docs/install.md, or run the symlink commands in the Install section below.

# 3. Use
# In Claude Code or Codex, invoke:
/resolve-issue 42
# The agent takes the issue to a review-ready PR in a worktree.
```

## Skills

### Codex (`skills/codex/`)

| Skill | Description |
|---|---|
| [`adversarial-review`](skills/codex/adversarial-review/SKILL.md) | Read-only red-team pass over a plan or diff before risky work lands. |
| [`blitz`](skills/codex/blitz/SKILL.md) | Fast execution of ad-hoc lanes in parallel worktrees. |
| [`issue`](skills/codex/issue/SKILL.md) | Front door for GitHub issue work; scopes ideas or routes issue numbers to resolve-issue. |
| [`resolve-issue`](skills/codex/resolve-issue/SKILL.md) | One issue to review-ready PR in an isolated worktree; never merges. |
| [`zero`](skills/shared/zero/SKILL.md) | Shared destructive cleanup workflow with proof-before-delete classification. |

### Claude (`skills/claude/`)

| Skill | Description |
|---|---|
| [`adversary`](skills/claude/adversary/SKILL.md) | Cross-model red-team: sends a plan or diff to Codex (GPT) for an adversarial pass before committing. |
| [`blitz`](skills/claude/blitz/SKILL.md) | Lightweight executor for ad-hoc lanes: parallel worktrees, no pipeline ceremony. Owns all batches, filed or not. |
| [`deep-research`](skills/claude/deep-research/SKILL.md) | Opus-planned multi-source research with disconfirmation lens, GRADE evidence tiers, and a saturation loop. |
| [`resolve-issue`](skills/claude/resolve-issue/SKILL.md) | One issue to review-ready PR in a worktree; never merges. Bounces an oversized issue to /split. |
| [`patchcue-resolve-issue`](skills/claude/patchcue-resolve-issue/SKILL.md) | PatchCue worker workflow for Claude Code; same marked plan/outcome protocol as the Codex `resolve-issue` skill. |
| [`simplify-sweep`](skills/claude/simplify-sweep/SKILL.md) | Batch-clean a pushed commit range via headless Sonnet /simplify per area; orchestrator reviews and commits. |
| [`worth`](skills/claude/worth/SKILL.md) | Judge whether a post, article, repo, or pasted text applies to your own rules and active projects. |

Claude skills remain available for Claude Code. Codex uses the separate
`skills/codex/` tree so tool names and workflow assumptions stay runtime-native.

### Shared (`skills/shared/`) — installed for Claude; `split` and `dot-screenshots` also for Codex and Antigravity

| Skill | Description |
|---|---|
| [`zero`](skills/shared/zero/SKILL.md) | Integrate active work and draft PRs, preserve parked work, clean merged branches, push. |
| [`split`](skills/shared/split/SKILL.md) | Investigates a big task and files it as sub-issues, one fresh context and one disjoint file set each. Writes no code. |
| [`dot-screenshots`](skills/shared/dot-screenshots/SKILL.md) | Takes micro1 Dot activity screenshots while you work, then removes the ones the daily report would reject. |

## Routing an issue

| You have | Use |
|---|---|
| An issue number | `/resolve-issue <N>` |
| A rough idea (no issue yet) | Ask the agent to file it, then `/resolve-issue <N>` |
| Multiple issues | `/blitz 42 43 44` — parallel lanes |
| Ad-hoc lanes, nothing filed | `/blitz` — parallel worktrees, no issue required |
| Work too big for one session | `/split <topic>` → `/blitz <sub-issue numbers>` |

Claiming (assign yourself), plan-comment-before-branch, and PR-only delivery are built in — you never merge your own PR.

## Requirements

- Git
- GitHub CLI (`gh`) authenticated: `gh auth login`
- Claude Code with local skill directory support

## Install

See [docs/install.md](docs/install.md) for full instructions.

`skill-issue` is the canonical source for these skills. Edit the files in this
checkout, then run `python3 scripts/check-install.py` to catch any local install
that points at an older copy. Run `python3 scripts/check-links.py` to verify that
all relative markdown links in the repo resolve on disk.

```bash
# Quick install (symlinks — edits to the repo are immediately live)
./scripts/install.sh
```

## Other tools

See [INDEX.md](INDEX.md) for the full tools/scripts table.

### Herdr tools

The [Herdr category](tools/herdr/README.md) holds project placeholders, agent state
ages, undo closed tabs, pane sharing, a Codex cache countdown, and a quota display.
Each package has its own instructions and tests. Plugins install separately from
skills. Publishing these tools does not migrate existing host installations.

## Hooks

Three standalone Claude Code hooks in [`hooks/claude/`](hooks/claude/). They started as copies of the author's live hooks. The live versions have since moved on, so treat these as starting points, not a mirror.

| Hook | What it does |
|---|---|
| [`pretool-bash.sh`](hooks/claude/pretool-bash.sh) | Block destructive Bash commands (recursive delete of system paths, force-push to main, `git reset --hard`, dropping tables), Bash writes that escape an isolated worktree, and bare `git stash` on a dirty tree. |
| [`caffeinate.sh`](hooks/claude/caffeinate.sh) | Keep a Mac awake while the Claude session lives. No-op elsewhere. |
| [`confetti-gate.sh`](hooks/claude/confetti-gate.sh) | Fire Raycast confetti after a successful main push. macOS + Raycast only. |

See [`hooks/claude/README.md`](hooks/claude/README.md) for `settings.json` snippets and what was removed.

## License

Everything here is MIT under [`LICENSE`](LICENSE).

## Status

Experimental. Read each skill before using it on an important repository.

`zero` integrates active work, resolves draft PRs, and removes proven merged branches and worktrees. Explicitly parked work stays untouched. Use only at a deliberate cleanup point.

Retired skills and tools are deleted, not archived. Find them in git history.
