# Install

## Prerequisites

1. **Git** — any recent version
2. **GitHub CLI** — install from <https://cli.github.com/> then authenticate:
   ```bash
   gh auth login
   ```
3. **Claude Code and/or Codex** with local skill directory support

### Optional

- [T3 Code orchestrator](../hooks/t3-orchestrator/README.md) has its own installer for Codex and Antigravity. The skill installer leaves hook files alone.
- **`advisorModel` setting** — set in Claude Code's `settings.json` to enable `advisor()` calls in `dispatch.md`. Without it, a subagent is dispatched for second opinions instead.

## Install

These examples use symlinks so local edits in this repo are immediately visible
to the agent runtime. Use `cp -R` instead if you prefer static copies.

This checkout is the canonical edit point for the shipped skills. Do not edit installed
copies under `~/.claude/skills/`, `~/.codex/skills/`, or `~/.claude/agents/`.

### Claude

```bash
mkdir -p ~/.claude/skills
ln -sfn "$PWD/skills/claude/patchcue-resolve-issue" ~/.claude/skills/patchcue-resolve-issue
ln -sfn "$PWD/skills/claude/worth"           ~/.claude/skills/worth
```

### Shared (Claude)

These are authored once under `skills/shared/`. Do not duplicate them under
`skills/claude/`. `dot-screenshots` also installs for Codex and Antigravity below.

```bash
mkdir -p ~/.claude/skills
ln -sfn "$PWD/skills/shared/zero"                ~/.claude/skills/zero
ln -sfn "$PWD/skills/shared/dot-screenshots"     ~/.claude/skills/dot-screenshots
```

### Codex

```bash
mkdir -p ~/.codex/skills
ln -sfn "$PWD/skills/codex/resolve-issue"      ~/.codex/skills/resolve-issue
ln -sfn "$PWD/skills/shared/zero"              ~/.codex/skills/zero
ln -sfn "$PWD/skills/shared/dot-screenshots"   ~/.codex/skills/dot-screenshots
```

### Antigravity

```bash
mkdir -p ~/.gemini/config/skills
ln -sfn "$PWD/skills/shared/dot-screenshots" ~/.gemini/config/skills/dot-screenshots
```

### Agents

The four delegate agent definitions (see `docs/subagent-model-effort.md`) are
symlinked into `~/.claude/agents/` automatically by `scripts/install.sh`. To
install by hand instead:

```bash
mkdir -p ~/.claude/agents
ln -sfn "$PWD/agents/explore-mid.md" ~/.claude/agents/explore-mid.md
ln -sfn "$PWD/agents/opus-worker.md" ~/.claude/agents/opus-worker.md
ln -sfn "$PWD/agents/worker.md"      ~/.claude/agents/worker.md
```

## Verification

```bash
# Skill and agent files are accessible and point at this checkout
ls ~/.claude/skills/zero/SKILL.md
ls ~/.codex/skills/zero/SKILL.md
ls ~/.claude/agents/worker.md
python3 scripts/check-install.py
```

`scripts/check-install.py` verifies that every shipped skill and agent symlink resolves back to this checkout.

Open Claude Code or Codex in any repo and invoke one installed skill to confirm
the runtime picked up the symlinked files.

## Uninstall

```bash
# Remove Claude skill symlinks
rm ~/.claude/skills/patchcue-resolve-issue ~/.claude/skills/worth
rm ~/.claude/skills/zero ~/.claude/skills/herdr-share ~/.claude/skills/dot-screenshots

# Remove Codex skill symlinks
rm ~/.codex/skills/resolve-issue
rm ~/.codex/skills/zero ~/.codex/skills/herdr-share ~/.codex/skills/dot-screenshots

# Remove Antigravity skill symlinks
rm ~/.gemini/config/skills/dot-screenshots

# Remove agent symlinks
rm ~/.claude/agents/explore-mid.md
rm ~/.claude/agents/opus-worker.md ~/.claude/agents/worker.md
```
