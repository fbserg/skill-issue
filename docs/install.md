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

This checkout is the canonical edit point for the shipped prose, issue
(front door + resolve-issue), and zero skills. Do not edit installed
copies under `~/.claude/skills/`, `~/.codex/skills/`, or `~/.claude/agents/`.

### Claude

```bash
mkdir -p ~/.claude/skills
ln -sfn "$PWD/skills/claude/adversary"       ~/.claude/skills/adversary
ln -sfn "$PWD/skills/claude/blitz"           ~/.claude/skills/blitz
ln -sfn "$PWD/skills/claude/deep-research"   ~/.claude/skills/deep-research
ln -sfn "$PWD/skills/claude/resolve-issue"   ~/.claude/skills/resolve-issue
ln -sfn "$PWD/skills/claude/patchcue-resolve-issue" ~/.claude/skills/patchcue-resolve-issue
ln -sfn "$PWD/skills/claude/simplify-sweep"  ~/.claude/skills/simplify-sweep
ln -sfn "$PWD/skills/claude/worth"           ~/.claude/skills/worth
```

### Shared (Claude)

These are authored once under `skills/shared/`. Do not duplicate them under
`skills/claude/`. `split` and `dot-screenshots` also install for Codex and Antigravity below.

```bash
mkdir -p ~/.claude/skills
ln -sfn "$PWD/skills/shared/zero"                ~/.claude/skills/zero
ln -sfn "$PWD/skills/shared/split"               ~/.claude/skills/split
ln -sfn "$PWD/skills/shared/dot-screenshots"     ~/.claude/skills/dot-screenshots
```

### Codex

```bash
mkdir -p ~/.codex/skills
ln -sfn "$PWD/skills/codex/adversarial-review" ~/.codex/skills/adversarial-review
ln -sfn "$PWD/skills/codex/blitz"             ~/.codex/skills/blitz
ln -sfn "$PWD/skills/codex/issue"              ~/.codex/skills/issue
ln -sfn "$PWD/skills/codex/resolve-issue"      ~/.codex/skills/resolve-issue
ln -sfn "$PWD/skills/shared/zero"              ~/.codex/skills/zero
ln -sfn "$PWD/skills/shared/split"             ~/.codex/skills/split
ln -sfn "$PWD/skills/shared/dot-screenshots"   ~/.codex/skills/dot-screenshots
```

### Antigravity

```bash
mkdir -p ~/.gemini/config/skills
ln -sfn "$PWD/skills/shared/split" ~/.gemini/config/skills/split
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
ls ~/.claude/skills/blitz/SKILL.md
ls ~/.codex/skills/issue/SKILL.md
ls ~/.claude/agents/worker.md
python3 scripts/check-install.py
```

`scripts/check-install.py` verifies that every shipped skill and agent symlink resolves back to this checkout.
It also fails when a paired Claude/shared workflow changed after its Codex-native counterpart, forcing an explicit parity review instead of silent drift.

Open Claude Code or Codex in any repo and invoke one installed skill to confirm
the runtime picked up the symlinked files.

## Codex exclusions

The Codex install intentionally does not include `deep-research` or the
Claude `simplify-sweep` workflow.

## Uninstall

```bash
# Remove Claude skill symlinks
rm ~/.claude/skills/adversary ~/.claude/skills/blitz
rm ~/.claude/skills/deep-research
rm ~/.claude/skills/resolve-issue
rm ~/.claude/skills/simplify-sweep
rm ~/.claude/skills/worth

# Remove shared skill symlinks (installed for Claude)
rm ~/.claude/skills/zero ~/.claude/skills/split ~/.claude/skills/dot-screenshots

# Remove Codex skill symlinks
rm ~/.codex/skills/adversarial-review ~/.codex/skills/blitz
rm ~/.codex/skills/issue
rm ~/.codex/skills/resolve-issue ~/.codex/skills/zero ~/.codex/skills/split ~/.codex/skills/dot-screenshots

# Remove Antigravity skill symlinks
rm ~/.gemini/config/skills/split ~/.gemini/config/skills/dot-screenshots

# Remove agent symlinks
rm ~/.claude/agents/explore-mid.md
rm ~/.claude/agents/opus-worker.md ~/.claude/agents/worker.md
```
