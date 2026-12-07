#!/usr/bin/env bash
# install.sh — symlink skill-issue skills and tools into the right runtime dirs.
# Idempotent: safe to re-run after pulling new skills.
# Does NOT install hooks — those require settings.json edits.
# See hooks/claude/README.md for hook wiring instructions.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

is_external_dir() { [[ -L "$1" ]]; }

echo "Installing from: $REPO_ROOT"
echo ""

mkdir -p \
  "${HOME}/.codex/skills" \
  "${HOME}/.claude/skills" \
  "${HOME}/.claude/agents" \
  "${HOME}/.gemini/config/skills" \
  "${HOME}/.local/bin"

# ── Claude-only skills ────────────────────────────────────────────────────────
echo "Claude skills:"
if is_external_dir "${HOME}/.claude/skills"; then
  echo "  ~/.claude/skills is a symlink (externally managed) — skipping."
else
  for skill_dir in "${REPO_ROOT}/skills/claude"/*/; do
    [[ -d "$skill_dir" ]] || continue
    name="$(basename "$skill_dir")"
    target="${HOME}/.claude/skills/${name}"
    ln -sfn "$skill_dir" "$target"
    echo "  ~/.claude/skills/${name} -> $skill_dir"
  done
fi

echo ""

# ── Codex skills ──────────────────────────────────────────────────────────────
echo "Codex skills:"
if is_external_dir "${HOME}/.codex/skills"; then
  echo "  ~/.codex/skills is a symlink (externally managed) — skipping."
else
  # Retired in favor of blitz. Remove only the old symlink; preserve any real
  # user-owned directory or file at this path.
  [[ -L "${HOME}/.codex/skills/issue-wave" ]] && rm "${HOME}/.codex/skills/issue-wave"
  for skill_dir in "${REPO_ROOT}/skills/codex"/*/; do
    [[ -d "$skill_dir" ]] || continue
    [[ -f "${skill_dir}SKILL.md" ]] || continue
    name="$(basename "$skill_dir")"
    target="${HOME}/.codex/skills/${name}"
    ln -sfn "$skill_dir" "$target"
    echo "  ~/.codex/skills/${name} -> $skill_dir"
  done
fi

echo ""

echo "Shared Codex skills:"
if ! is_external_dir "${HOME}/.codex/skills"; then
  for name in zero herdr-share split dot-screenshots; do
    ln -sfn "${REPO_ROOT}/skills/shared/${name}" "${HOME}/.codex/skills/${name}"
    echo "  ~/.codex/skills/${name} -> ${REPO_ROOT}/skills/shared/${name}"
  done
fi

# ── Antigravity skills ───────────────────────────────────────────────────────
echo "Shared Antigravity skills:"
for name in split dot-screenshots; do
  ln -sfn "${REPO_ROOT}/skills/shared/${name}" "${HOME}/.gemini/config/skills/${name}"
  echo "  ~/.gemini/config/skills/${name} -> ${REPO_ROOT}/skills/shared/${name}"
done

echo ""

# ── Shared skills (dirs containing SKILL.md only — skip loose .md files) ─────
echo "Shared skills (Claude):"
if is_external_dir "${HOME}/.claude/skills"; then
  echo "  ~/.claude/skills is a symlink (externally managed) — skipping."
else
  for skill_dir in "${REPO_ROOT}/skills/shared"/*/; do
    # Skip if not a directory (handles glob no-match)
    [[ -d "$skill_dir" ]] || continue
    # Only install dirs that contain a SKILL.md
    [[ -f "${skill_dir}SKILL.md" ]] || continue
    name="$(basename "$skill_dir")"
    ln -sfn "$skill_dir" "${HOME}/.claude/skills/${name}"
    echo "  ~/.claude/skills/${name} -> $skill_dir"
  done
fi

echo ""

# ── Delegate agents (worker/opus-worker/explore-mid) ────────────────────
echo "Agents:"
if is_external_dir "${HOME}/.claude/agents"; then
  echo "  ~/.claude/agents is a symlink (externally managed) — skipping."
else
  for agent_file in "${REPO_ROOT}/agents"/*.md; do
    [[ -f "$agent_file" ]] || continue
    name="$(basename "$agent_file")"
    target="${HOME}/.claude/agents/${name}"
    ln -sfn "$agent_file" "$target"
    echo "  ~/.claude/agents/${name} -> $agent_file"
  done
fi

echo ""

echo "Done. Verify with: python3 ${REPO_ROOT}/scripts/check-install.py"
echo "To install hooks, see: ${REPO_ROOT}/hooks/claude/README.md"
