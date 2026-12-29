# skill-issue — flat index

Primary audience: LLM agents. Use this file to locate skills, hooks, tools, and docs without traversing the tree.

## Layout

- `skills/codex/` — skills installed into `~/.codex/skills/`
- `skills/claude/` — skills installed into `~/.claude/skills/`
- `skills/shared/` — skills symlinked into `~/.claude/skills/` and `~/.codex/skills/`; `split` and `dot-screenshots` also into `~/.gemini/config/skills/`
- `agents/` — named subagent types with pinned model/effort, installed into `~/.claude/agents/`
- `hooks/t3-orchestrator/` — opt-in T3 Code hooks for Codex and Antigravity
- `hooks/claude/` — standalone Claude Code hooks (not a mirror of the live set)
- `scripts/` — repo maintenance scripts
- `docs/` — install guide, publication checklist, delegation notes
- `vale/` — `AItells` vale style (canonical merged AI-tells prose linter, three severity tiers) plus `build.sh` and the built `AItells.zip` package consumers `Packages =` at. See `vale/README.md`.

---

## Claude skills (`skills/claude/`)

| Name | Path | TLDR |
|---|---|---|
| adversary | `skills/claude/adversary/SKILL.md` | Cross-model adversarial review: sends a plan or diff to Codex (GPT) for a red-team pass before committing. |
| blitz | `skills/claude/blitz/SKILL.md` | Lightweight executor for ad-hoc lanes: parallel worktrees, no pipeline ceremony. |
| deep-research | `skills/claude/deep-research/SKILL.md` | Opus-planned multi-source research with disconfirmation lens, GRADE evidence tiers, and a saturation loop. |
| resolve-issue | `skills/claude/resolve-issue/SKILL.md` | One issue → review-ready PR in a worktree. Bounces an oversized issue to /split. Never merges. |
| patchcue-resolve-issue | `skills/claude/patchcue-resolve-issue/SKILL.md` | Opus triages the issue, posts the plan, hands coding to Codex, checks the diff and posts the outcome. |
| simplify-sweep | `skills/claude/simplify-sweep/SKILL.md` | Batch-clean a pushed commit range via headless Sonnet /simplify per area; orchestrator reviews and commits. |
| worth | `skills/claude/worth/SKILL.md` | Judge whether a post, article, repo, or pasted text applies to your own rules and active projects. |

---

## Codex skills (`skills/codex/`)

| Name | Path | TLDR |
|---|---|---|
| adversarial-review | `skills/codex/adversarial-review/SKILL.md` | Read-only adversarial review of a plan or diff before risky work lands. |
| blitz | `skills/codex/blitz/SKILL.md` | Fast execution of ad-hoc lanes in parallel worktrees. |
| issue | `skills/codex/issue/SKILL.md` | Front door for GitHub issue work; scope ideas or route issue numbers to resolve-issue. |
| resolve-issue | `skills/codex/resolve-issue/SKILL.md` | One GitHub issue to review-ready PR, solo in an isolated worktree. Never merges. |

---

## Shared skills (`skills/shared/`) — installed for Claude and Codex; `split` and `dot-screenshots` also for Antigravity

| Name | Path | TLDR |
|---|---|---|
| zero | `skills/shared/zero/SKILL.md` | Destructive repo reset: checkpoint, merge all branches/worktrees into main, push. Read before use. |
| split | `skills/shared/split/SKILL.md` | Investigates a big task and files it as parallel sub-issues. Writes no code. |
| dot-screenshots | `skills/shared/dot-screenshots/SKILL.md` | Hammerspoon captures micro1 Dot activity screenshots. The skill removes shots the daily report would reject and trims to Dot's count. |

---

## Hooks

### T3 Code orchestrator

[Install and verify](hooks/t3-orchestrator/README.md) the [shared hook](hooks/t3-orchestrator/orchestrator.py) and [coordinator prompt](hooks/t3-orchestrator/prompt.md) for Codex and Antigravity. The [installer](hooks/t3-orchestrator/install.py) can print, merge or remove the registrations. Use `orchestrator on`, `orchestrator status` and `orchestrator off` per thread.

### Claude Code

Standalone hooks. They started as copies of the live set and are not synced.

| Name | Path | Event | TLDR |
|---|---|---|---|
| pretool-bash | `hooks/claude/pretool-bash.sh` | PreToolUse | Block destructive Bash, worktree escapes, and bare `git stash` on a dirty tree. |
| caffeinate | `hooks/claude/caffeinate.sh` | SessionStart | Keep a Mac awake while the session lives. |

Per-hook `settings.json` snippets and excluded personal plumbing: `hooks/claude/README.md`

---

## Tools / Scripts

| Name | Path | TLDR |
|---|---|---|
| T3 guest auto-send | [tools/t3-guest-auto-send.mjs](tools/t3-guest-auto-send.mjs) | Count pending guest messages or opt in to automatic Send across all shares on one T3 server. |
| Herdr tools | `tools/herdr/README.md` | Herdr category: six standalone tools, install instructions, focused tests, and local real-server checks. |
| statusline | `tools/statusline/statusline.sh` | Claude Code status line: repo, branch, diff and trunk drift, model·effort, context bar calibrated to the real auto-compact trigger, prompt-cache timer, 5h/7d rate-limit bars with reset ETA and weekly pace delta. Per-account rate-limit cache. Not symlinked: point `statusLine.command` in settings.json at it. |
| transcript-archive | `tools/transcript-archive/backup.py` | One-way, machine-namespaced, multi-machine archiver for Claude + Codex JSONL transcripts: JSON-aware image tombstoning (replaced the v1 base64 regex, which was corrupting thinking signatures/JWTs/PDFs), never clobbers a larger copy with a smaller one, optional gzip compression, atomic writes, an identity handshake guarding against machine-id collisions and unmounted/wrong destinations, symlinked source dirs followed (cycle-safe). Storage-agnostic — point it at any synced folder, git repo, or disk. `install.sh` for one-command setup (`tools/transcript-archive/install.sh <destination-dir>`; the former transcript-backup skill front-end was deleted as never-invoked). |
| check-install | `scripts/check-install.py` | Verify local symlinks point at this repo's copies, not stale older versions. |
| check-links | `scripts/check-links.py` | Doc-link drift guard: verify every relative markdown link in tracked .md files resolves on disk. |
| merge-decisions | `scripts/merge-decisions.py` | Fold `docs/decisions/*.md` per-lane ruling files into `docs/DECISIONS.md` in deterministic (date desc, filename asc) order; deletes merged lane files; idempotent no-op when nothing is pending; hard-fails naming the file on a malformed lane entry. |
| install | `scripts/install.sh` | Symlink all skills and delegate agents into the right runtime dirs. Idempotent. |

---

## Herdr (`tools/herdr/`)

| Name | Path | TLDR |
|---|---|---|
| project-anchors | `tools/herdr/project-anchors/README.md` | Self-contained Linux plugin: inert first project tabs, close recovery, server-startup restore, enrollment and release. Restores placeholders, not workers. |
| state-age | `tools/herdr/state-age/README.md` | Sidebar state ages and symbols, with per-session refresher state. |
| undo | `tools/herdr/undo/README.md` | Restore recorded Claude/Codex conversations. macOS plugin with a shell-startup hook. |
| share | `tools/herdr/share/README.md` | Temporary browser access with view and control modes; ttyd/cloudflared required. |
| cache-countdown | `tools/herdr/cache-countdown/README.md` | Estimated Codex cache window from local thread and rollout files. |
| quota | `tools/herdr/quota/README.md` | Weekly allowance and pace from CodexBar's snapshot. |
| herdr-share skill | `skills/shared/herdr-share/SKILL.md` | Entry point for temporary browser pane access through the installed CLI. |

See [the category guide](tools/herdr/README.md) for installation scope and limits.

---

## Docs

| File | TLDR |
|---|---|
| [T3 guest auto-send playbook](docs/t3-guest-auto-send.md) | Set up the watcher, verify delivery and restore manual Send after a T3 change. |
| `docs/install.md` | Full install instructions with symlink commands for Claude, Codex, and hooks. |
| `docs/launch-guard.md` | `scripts/launch-guard.sh`: refuses a second CLI-agent launch with the same prompt in the same checkout while the first still runs. |
| `docs/publication-checklist.md` | Checklist for publishing new skills or hooks to this repo. |
| `docs/subagent-model-effort.md` | How to pin model AND effort for subagents via named agent types — built-ins inherit session effort; `model:` alone is not enough. Ships with `agents/`. |
| `docs/workflow-template.md` | Copy-paste `Workflow` script template: `agentType`-pinning helper, capability pre-check before fan-out, rate-limit fallback (consecutive-null stop, no retry loop), named zero-output wave summary, `schema` example. |
| `docs/DECISIONS.md` | Durable rulings ledger. Lanes write `docs/decisions/<slug>.md` instead of editing it directly; `scripts/merge-decisions.py` folds them in at close-out. |
| `docs/codex-subagent-model-routing.md` | Codex custom-agent model routing with live-catalog selection and rollout-based verification; records current cold-discovery failures instead of trusting self-reports. |

---

## Agents (`agents/`)

| Name | Model / effort | TLDR |
|---|---|---|
| worker | sonnet / medium | Default delegate for implementation, review, research with writes. |
| explore-mid | sonnet / medium | Read-only research fan-out when depth matters. |
| opus-worker | opus / xhigh | One Opus call only: escalate a single subtask Sonnet failed on, or run a single convergence step (synthesis, panel verdict). |
| Explore | haiku / medium | Fast read-only code lookups. Replaces the built-in Explore agent. |
