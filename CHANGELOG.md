# Changelog

All notable changes to this project will be documented here.

## Unreleased

- Removed `scripts/launch-guard.sh`, its doc and its tests. Nothing calls it.

- Removed `issue`, `split`, `blitz`, `adversary`, `adversarial-review`,
  `deep-research`, `simplify-sweep`, Claude `resolve-issue`, the lane watchdog
  doc and the Codex gate generator. `install.sh` now removes links to skills
  the repo no longer ships.

- Added [T3 Code orchestrator hooks](hooks/t3-orchestrator/README.md) for Codex and Antigravity, with an editable prompt and per-thread worker status.

- PatchCue now uses Opus to plan and verify each fix. Codex implements the plan in the same worktree.

- Added a [T3 Code guest auto-send playbook](docs/t3-guest-auto-send.md) and an opt-in watcher for active guest links.

- Transcript backups now stream records through optional filters and gzip.
  A failed filter leaves the prior archive intact.

- `dot-shots.lua` waits until the Dot chat has been in front for 10 seconds
  before a shot.

- `dot-shots.lua` can count all time the ChatGPT app is open with the
  `dotShots.count` Hammerspoon setting set to `open`.

- `dot-shots.lua` shows a cryptic menu-bar title, full hours plus a quarter-hour
  pie, and puts exact time and the shot count in its menu.

- `dot-shots.lua` spaces shots by a random 5 to 10 minutes of ChatGPT time
  instead of a fixed five.

- `dot-shots.lua` now finds the ChatGPT app under its new `com.openai.codex`
  bundle ID. It counts all ChatGPT time and takes each shot once the Dot chat
  is open.

- Added `AGENTS.md` as the repo's single agent instruction file. Rewrote
  `README.md`: one install path, shared skills first, `herdr-share` listed,
  the hooks count corrected, and the duplicate `zero` row removed.

- Removed `confetti-gate.sh`, `docs/rtk-tombstone.md`,
  `docs/single-serving-site-host.md` and `docs/skill-slicing.md`. Pruned
  `docs/DECISIONS.md` to the rulings that still govern the repo. Dropped
  machine-specific paths and history notes from `pretool-bash.sh`.

- Added shared `dot-screenshots` for Claude, Codex and Antigravity: a
  Hammerspoon module captures the display with the focused Dot window every five
  minutes, including time spent waiting for responses, and the skill removes only the shots the micro1 daily report would
  reject, then trims to Dot's count.

- Added Claude `worth`: reads a post, article, repo, or pasted text and judges
  whether it applies to your global rules and recently active projects.

- Deleted `epic-plan` (Claude and Codex), `SCHEMA.md`, and the last `epic-run`
  notes. A short shared `split` skill, installed for Claude, Codex and
  Antigravity, now breaks oversized work into native GitHub sub-issues, one
  fresh context and one disjoint file set each. `resolve-issue` bounces
  oversized issues there.

- Removed the Codex `ww` skill and its install and routing references.

- `zero`: resolve active draft PRs through their normal review and test gates.
  Preserve explicitly parked PRs, branches and worktrees before any write.
  Draft status alone no longer leaves active work behind, and a generic zero
  does not resume parked or superseded work.

- Shrank `resolve-issue` (Claude 86 → 26 lines, Codex 171 → 93). Kept the
  PatchCue plan/outcome protocol verbatim. Deleted the `--full` pipeline,
  `docs/resolve-issue-full-pipeline.md`, `docs/codex-builder-lane.md`, the
  negative-control and stub-draft-PR steps, and the three sync gates that
  carried them into Codex.
- Shrank `epic-plan` (Claude 171 → 49 lines, Codex 54 → 22), `adversary`, and
  Codex `adversarial-review` to short briefs that leave method to the agent.
  Dropped `epic-plan`'s review panel and deleted `docs/adversarial-review-panel.md`.
  Deleted `usage-review`. Removed adversarial review from `blitz`.
- Published five more standalone Herdr packages: state ages, undo closed agent
  tabs, browser pane sharing, Codex cache countdown, and quota display. Each has
  documentation and tests. State ages now isolate refresher state per socket.
  Sharing assigns a random password to new control shares and validates the pane
  and session before reusing an invite. Existing host copies
  remain unchanged. Added a combined suite with private real-server checks.

- Added `tools/herdr/project-anchors`, a self-contained Linux Herdr plugin for
  inert first project tabs, close recovery, and server-startup restore. Includes
  explicit enrollment and release, unit tests, and an isolated real-server gate.
  Extracted from the tested host setup. Workspace closes still stop workers;
  a full machine reboot has not been tested.

- Worker and research roles permit bounded, capability-aware delegation within
  the active workflow, with parent-owned follow-through and an explicit dispatch
  packet. Tool grants are unchanged.

- `zero`: new PROTECTED(ref) procedure — built-in pointer names (`prod`,
  `staging`, `release/*`, `deploy/*`, ...) plus per-repo `git config --add
  zero.protect <glob>` are excluded from every write and printed in the
  inventory; unrecognized ancestor refs without a work-branch prefix are
  reported as pointer branches, not deleted.
- `herdr-share`: link TTL is three hours (matches etc@550de00).
- transcript-archive: new `--prune-source-screenshots-days DAYS` (install.sh
  `--prune-days`) applies the archive's image-tombstone policy to the source
  transcripts themselves once a file is DAYS-idle and archived — reclaims the
  screenshot-dominated bulk of `~/.claude/projects` with dialogue/tool text
  intact, mtime preserved (no re-copy churn). The strip policy is now
  idempotent (`is_tombstone` guard at all four claude-side sites — previously
  a second pass would tombstone the tombstone and rewrite forever; caught by
  the new prune regression tests, 88 total passing).
- Stacked-epic guidance in claude `epic-plan` (Handoff) and `blitz` (posture):
  code-dependent waves base on a `stack/<epic>-<wave>` integration branch
  merged in order, landing each wave before opening the next, instead of
  stacking PRs on unmerged sibling branches — GitHub doesn't retarget PRs on
  an unmerged rewritten base. Prompted by a real epic stranding 19 open PRs
  on unmerged bases.
- Codex mirror joins the issue-lane diet (DECISIONS 2026-08-07): the long
  pipeline now requires an explicit user-typed `--full` on BOTH trees.
  `skills/codex/resolve-issue` defaults to one solo end-to-end pass in a
  worktree; the tiered assess/plan/implement/independent-test/review structure
  moved behind `--full` (kept inline — `docs/` doesn't install to `~/.codex`),
  and the codex `issue` front door only passes `--full` through when typed.
  Carried gates (amendment re-poll, negative control, draft-state finalize)
  unchanged and still green under `generate-codex-skills.py --check`. Stale
  INDEX.md rows still describing the pre-diet "self-scaling" claude
  issue/resolve-issue reconciled at the same time.
- New Claude skill `usage-review`: review a body of AI-assistant transcripts
  (own local Claude Code / Codex CLI sessions, or a shared exporter-markdown
  archive) into a red-teamed report. Ships the pipeline tools (quant, command
  scan, summarize, stratified sample, render, risky digest, rubric grader,
  digest, secret scan) plus parametrized lane and red-team Workflow scripts and
  the calibrated methodology. Privacy contract enforced in `pipeline.py`: corpus
  read-only, work dir refused inside any git repository (work tree, bare or .git dir), `.gitignore *` written,
  secret scan before sharing; the only egress is what the grader/lanes send to
  the user's own model provider.
- Added `docs/workflow-template.md`, a copy-paste `Workflow` script template
  encoding five measured fan-out failures as code, not just prose: an
  `agentType`-pinning helper on every `agent()` call (bare calls inherit
  session effort), a capability pre-check via `ToolSearch` before spending a
  wave (a tool-less agent type came back silently empty), a consecutive-null
  rate-limit stop that hands `{status:'rate_limited', inflight, done}` back
  instead of retrying blind (one transcript repeated a rate-limit error 4x
  and produced nothing), a per-wave `log()` summary naming every empty/null
  lane by id (a 17-lane harvest's silently-empty lane was found only by
  parsing raw output JSON), and a `schema`/`required` example. Linked from
  `docs/subagent-model-effort.md` and indexed in `INDEX.md`.
- DECISIONS.md protocol change: a lane with a ruling now writes
  `docs/decisions/<lane-or-branch-slug>.md` instead of editing
  `docs/DECISIONS.md` directly — three parallel epic40 lanes editing the
  same append-only ledger produced three identical merge conflicts. New
  `scripts/merge-decisions.py` folds pending lane files into the ledger at
  close-out in deterministic order (newest date first, filename ascending),
  deletes them, and is idempotent; a malformed lane file is a hard error
  naming the file, never a partial merge. `docs/decisions/README.md` is the
  stub that keeps the (usually empty) directory tracked in git.
- `/blitz` and `deep-research` resilience hardening from the AI-usage
  self-review (fbserg/etc#28, #31, #34, #35, #36): `docs/lane-watchdog.md`
  gains a 1-lane mode (a single background lane still gets a seeded pulse
  file plus a `run_in_background` until-loop instead of a standing Monitor)
  and an orchestrator heartbeat (`$PULSE/orchestrator.pulse`, appended on
  every turn while lanes are in flight), plus a teardown check that a batch
  isn't done until every lane's pulse carries a `TERMINAL` line. `blitz`
  (Claude) posture list gains: a worker/bulk-by-default model-routing
  preamble (`opus-worker` only after a `worker` fails, or for a deliberate
  judgment panel — a 152-agent Opus fan-out cost $5.1k where Sonnet scored
  within a few points), a capability pre-check before fan-out, rate-limit
  fallback (stop polling, checkpoint state, hand back to the human), a
  wave-completion summary that names zero-output lanes, long-polls-only
  guidance, and a first-action `ToolSearch` preload
  (`Monitor,SendMessage,TaskStop`). `deep-research`'s `workflow.js` gains a
  scope-only mode (`args: {question, mode: 'scope'}`) that returns a
  denominator + angle-boundary scope + one live sample row and stops before
  any fan-out — the caller shows it to the user and only re-invokes the full
  run (`{mode: 'full', confirmedScope}`) on an explicit yes, so a 6-hour
  research run never starts on an unconfirmed 0.1%-of-the-business scope
  again; audited all 7 `agent()` calls already carry an explicit
  `agentType` (worker for search/fetch/verify, opus-worker only for
  scope/critic/reasoning/synthesize), so no model-routing fix was needed
  there.
- Added `scripts/launch-guard.sh` to refuse live CLI-agent launches with the
  same working-directory and normalized prompt-prefix hash.
- claude-spend freshness tripwires: the vendored pricing snapshot is now
  stamped with `_meta.vendored_at` (vendor_pricing.py), the generator requires
  the stamp and freezes it into `pricing_generated.py`, and spend.py's summary
  prints an actionable staleness warning past 120 days. Together with the
  existing family-fallback report (new model IDs announce themselves) and
  dated overrides (announced flips like Sonnet 5's Sep 1 encoded ahead of
  time), pricing staleness is now self-announcing on every axis — no cron, no
  runtime fetch. Also fixed hooks/claude/README.md's quality-suite stage count
  (said four, lists five).
- Mirror-sync fix (#28): `hooks/claude/expensive_model_edit_guard.py` and
  `hooks/claude/edit_guard_backstop.py` deleted from the published mirror —
  they were already dead in the live hook set per the 2026-07-24 DECISIONS.md
  subtraction-pass ruling, but the mirror still shipped and advertised both,
  which misled an outside contributor into filing an issue against dead code.
  README.md, hooks/claude/README.md, and INDEX.md hook counts/tables
  reconciled against the actual `hooks/claude/` inventory (mirror hook count
  was Nine, actual is Seven; INDEX.md also dropped a phantom
  `sessionstart-context.sh` row that pointed at a file that never existed in
  this mirror).
- Watchdog fix + mechanized delegation guard + subtraction pass: replaced the deprecated, subagent-unavailable `TaskOutput` remediation check with `claude agents --json`; made watchdog remediation kill-before-restart via `TaskStop`; seed each lane's pulse file at dispatch instead of on the lane's own first write (closes the highest-probability, zero-detection wedge: dead before first pulse); namespaced pulse dirs per batch id; consolidated the previously duplicated and contradictory watchdog contract (issue: 5min/12min, blitz: 60s/2-interval) into one canonical `docs/lane-watchdog.md`, raising the stale threshold to 20min (measured ~44% false-positive rate at 12min). Added `tools:` frontmatter to `worker`/`bulk`/`opus-worker` omitting `Agent`, and a new `lane` agent type (keeps `Agent`) for the sanctioned `/issue` batch exception; `/issue` batch dispatch now uses `agentType: "lane"`. Deleted `skills/shared/ww`, `skills/claude/transcript-backup`, and `skills/shared/authentic-writing` (zero measured invocations / pure restatement of already-global rules). Collapsed `/issue` Single mode into a literal `/resolve-issue <N>` alias. Collapsed `/resolve-issue`'s tier-1/2/3 system to light/full/epic, gating the plan panel and review-lens count on their own conditions instead of a tier number. Extracted the duplicated-and-drifting Codex-builder-lane contract (`docs/codex-builder-lane.md`) and adversarial-review-panel contract (`docs/adversarial-review-panel.md`) into shared files referenced by `/resolve-issue`, `/epic-plan`, `/issue`, `/blitz`, and `/simplify-sweep`. Fixed `adversary`'s `--profile trusted-fast` (no-op: zero `[profiles.*]` blocks in `~/.codex/config.toml`) and the stale "no GitHub writes until GO" claim in README/INDEX for `epic-plan` (GO gate removed in b4d2754). Added `scripts/check-refs.py`, a reference-drift guard (slash commands, agent types, tool names, model ids), wired into `scripts/check-install.py`.
- `vale/`: added the `AItells` vale package — a canonical, three-severity-tier (error/warning/suggestion) AI-tells prose style merging the house `etc` style (base, verbatim), curated high-precision rules from the `ammil-industries/vale-signs-of-ai-writing` upstream, and a trimmed subset of the 44-rule `heartwood/burl` reference pack. 23 rule files, deduped so no token appears in more than one rule, with known false-positive traps (bare "elevated"/"navigate"/"beacon"/"harness"/"gateway", solo "significant"/"important", plain tricolons at warning+) encoded as exclusions. Ships `vale/build.sh` (zips into `vale/AItells.zip`, matching the upstream package's internal layout) and `vale/README.md` (wiring via `Packages =` + `vale sync`, tier/`MinAlertLevel` guidance, per-rule disable).
- `transcript-archive` hardening: atomic writes (temp file + fsync + `os.replace()`, no more disk-full/crash leaving a truncated destination permanently invisible to the mtime-skip guard); a machine-identity handshake (`.transcript-archive-identity` in the archive + a local nonce record) that catches machine-id collisions and unmounted/wrong-destination NAS mounts, both of which previously exited 0 while silently corrupting or fabricating archive history — new `--adopt-archive` flag for the two legitimate one-sided-mismatch cases; `install.sh`'s default machine-id changed from bare hostname to `<os-username>-<short-hostname>` (bare hostname was the most collision-prone default on a team) and it now refuses (before registering the schedule) if the destination already carries a mismatched identity; symlinked source subtrees (e.g. a symlinked project dir under `~/.claude/projects`) are now followed via `os.walk(followlinks=True)` with cycle detection instead of being silently skipped by pathlib's glob; a raw-copy source with an unchanged-or-newer mtime but different size (a restored/reverted file) now re-copies instead of skipping forever; long destination paths (measured 407+ chars in practice) now get a per-file `WARN long-path` log line since OneDrive silently refuses to sync past ~400 chars. README gains an "Analyzing the archive" section and expanded failure-modes documentation. Follow-up hardening: the identity handshake's own writes are no longer unguarded — an unwritable `XDG_STATE_HOME`/archive volume now exits(2) with an honest refusal (rolling back the archive-side identity file if only the local-side write failed) instead of an uncaught traceback and a half-completed handshake; each run sweeps orphaned `*.tmp` files left by a hard-killed atomic write (age > 1h) instead of letting them accumulate silently forever; `install.sh --help` corrected to match the actual `<os-username>-<short-hostname>` machine-id default.
- `transcript-archive`: optional `--compress` (gzip, deterministic, ~3.7x measured on a real archive) with automatic plain<->`.gz` format migration and an `install.sh --compress` pass-through.
- `transcript-archive` v2: multi-machine namespaced archive layout (`<machine-id>/claude/...`, `<machine-id>/codex/...`), a JSON-aware image tombstoning policy replacing the v1 base64 regex (which was silently corrupting thinking-block signatures, JWTs, embedded PDFs, and SVG paths), `~/.claude/tasks` now archived (Claude Code's cleanup sweep purges it too, upstream #51779), and a `--force` repair flag for re-running over v1-corrupted archives. Adds `install.sh` (renders the launchd plist / writes the cron line, runs the first dump in the foreground) and a `/transcript-backup` skill as the primary setup path.
- Updated Codex `blitz` to batch fixes before hosted CI, avoid cosmetic-only CI restarts, and permit locally cleared stacked lanes while preserving dependency-ordered, final-head-checked merges.
- Added the runtime-native Codex `blitz` skill and retired the stale Codex `issue-wave` registration; Codex now matches the four-entry-point orchestration decision.
- Synced current Claude-side workflow lessons into the Codex epic/issue lifecycle and made shared `zero` canonical for both runtimes to prevent future drift.

### Added
- `hooks/claude/stop-failure.sh`: StopFailure watchdog — logs API-error turn ends (rate limit, overload, server error) to `~/.claude/logs/stop-failures.jsonl` and rings the bell, so silently dying sessions leave a trace. Born from the 2026-07-10 hook audit.
- `docs/codex-subagent-model-routing.md`: install Codex custom-agent model/effort routing from the live model catalog and verify it from child rollout metadata, with cold-discovery and negative-control gates.
- `tools/transcript-archive/backup.py`: one-way daily archiver for Claude Code + Codex JSONL transcripts — strips embedded base64 blobs, never clobbers a larger copy with a smaller one, storage-agnostic (point `TRANSCRIPT_ARCHIVE_DIR` at any synced folder/disk/git repo). Includes a macOS launchd plist template.
- `blitz` skill (Claude): lightweight executor for ad-hoc lanes — parallel worktrees + adversarial review, no pipeline ceremony; boundaries documented against /issue and /ww.

### Changed
- Hook-audit fixes (2026-07-10): `pretool-bash.sh` Phase 3 now owns rtk rewriting alone (the duplicate standalone `rtk hook claude` settings entry double-rewrote and broke compound-predicate `find` commands that Phase 3 deliberately passes through) and short-circuits already-rewritten commands on rtk's exit-3 path; dead `advisor` hooks deleted; stale `MultiEdit` matchers dropped; `hooks/claude/README.md` corrected (anxiety-panel is project-scoped by design, not vestigial).
- `epic-plan` rewritten per the 2026-07-10 usage audit (per-child Context stanzas, impact-based blocker severity, feasibility/testability review lens, repo-grounded skeptic re-checks, tracker checklist re-sync, close-out verification, spike children); `simplify-sweep` slimmed (tidy-log.jsonl dropped — sweep commit tags are the state store; watchdog required at 3+ background batches); `docs/DECISIONS.md` gained the orchestration-lineup ruling (four entry points, no wave-loop orchestrator).

## 2026-06-20

### Changed
- Project is now **Claude-only**. Codex is fully phased out: the entire `skills/codex/` tree is archived under `deprecated/skills/codex/` and no longer installed. *(Reversed 2026-07-05 — see `docs/DECISIONS.md`; `skills/codex/` is live again and installed.)*
- Deprecated the `epic-run` pipeline (`epic-run`, `epic-research`, `epic-retro`) and the `epic-tools` CLI: all archived under `deprecated/`. They are not installed, not checked by `check-install.py`, and not symlinked by `install.sh`. See `deprecated/README.md`.
- Rebuilt `epic-plan` (Claude): lean, research-and-review-centric. Wide parallel research front-loads discovery; a 4-lens adversarial review validates the decomposition before issues are filed; child issues re-enter from GitHub state and execute via `/issue` → `/resolve-issue` (not `/epic-run`).
- `install.sh` and `check-install.py` updated to reflect Claude-only install: Codex loops and epic-tools wiring removed.

## Earlier (pre-2026-06-20)

### Added
- `tools/gmail-tools/bin/gmail-tools`: a deliberately draft-only Gmail CLI (search, read, label, attachments, multipart drafts) — a no-send proxy makes the send endpoint structurally impossible to call, so it's safe to hand to an agent. `uv` inline-deps, env-driven OAuth config.
- `issue` skill (Claude): triage router front door — assess (tier + Devin-style confidence) → claim (`gh issue edit --add-assignee @me`) → route to issue-do / resolve-issue / epic-plan, carrying the assessment forward so the executor doesn't re-assess. Re-runnable and resume-aware.
- `issue-do` skill (Claude): single-issue end-to-end runner — orchestrator plans, Sonnet executor implements in an isolated worktree, independent reviewer verifies; one verified PR out. Moved from a loose `~/.claude/skills/` copy into the repo and symlinked, matching the other skills.
- `tools/claude-spend/spend.py`: Claude Code per-project spend analyzer — per-session/per-skill token+cost rollup, cache-tier aware, long-context surcharge detection; stolen from hong (https://github.com/hyang0129/dot-claude)
- `epic-research` skill (Claude + Codex): pre-plan research with three parallel agent lanes
- `quick-research` skill (Codex): lightweight fan-out research for practical decisions
- `tidy` skill (Claude + Codex): anti-slop pass on changed code
- `skills/shared/` directory with canonical shared skill files

### Changed
- `issue` family collapsed to "always-resolve": `/issue` is now a thin front door (scope a rough idea, or dispatch one issue / a ≤4-concurrent batch to `/resolve-issue`) with no triage of its own; `/resolve-issue` self-scales by tier — a light path for tier-1 (single planner → one reviewer), the full pipeline for tier 2-3, and a stop-with-`/epic-plan` for a true epic — and gains two robustness invariants on its code-writing subagents (worktree-or-abort before any write; verbatim in-worktree gates from a repo `## Issue lane overrides` block before READY).
- `resolve-issue`: redesign from first principles — sequential by default with three fan-outs, each pinned to a named failure mode rather than added for parallelism's sake. (1) Tier-3 plan panel: 2–3 stance-diverse planners → synthesis, only when the solution space is genuinely contested (counters a plan that dead-ends). (2) Review panel: three perspective-diverse lenses (correctness / security & robustness / tests-actually-assert) run concurrently, then deduped (counters the blind spot a single reviewer gets when three concerns compete). (3) Blocker verification: one skeptic refutes each blocker before the fixer runs, so the fixer never "fixes" a phantom bug. Finalize gains a completeness gate — READY is forbidden on unrun/red checks or any unproven criterion. Fan-outs run as concurrent Agent calls (work headless); the Workflow tool is an optional accelerator, never required. No private agent-type identifiers; HANDOFF stays the single protocol. Mechanism (parallel lenses + structured output) smoke-tested earlier against a synthetic diff; not yet exercised against a real tier-3 issue.
- README and install docs now match the shipped skill set and avoid treating Markdown as an install script
- `check-install.py` now verifies every shipped Claude/Codex skill symlink, including the issue router family (`issue` / `issue-do` / `resolve-issue`) and `quick-research`
- `epic-plan` (Claude + Codex): refactored to 7-stage flow with one-question-at-a-time grilling and inlined external research (Stages 0–7)
- `zero`: default conflict resolution changed from auto-resolve to stop+ask; add `--auto-resolve` opt-in flag; add pre-push confirmation gate; detect default branch dynamically
- Remove stale `sweep` install/check documentation after the skill was dropped from the public bundle
- `dispatch.md`: replace `Skill({skill:"tidy"})` with reference to shipped tidy skill; make `advisor()` conditional on `advisorModel` setting; remove private `scripts/tests_for.py` path
- `epic-retro`: remove `$HOME/projects/*` hardcoded path and fix jq filter
- `epic-run`: trim Hard rails and add harness contract note
- `resolve-issue`: added issue claiming (`gh issue edit --add-assignee @me`) + a concurrent-run guard that was missing; a `--resume <N>` continuation path that re-enters the review cycle from a `CONTINUATION` comment emitted at the 3-cycle cap (so a big issue can take two attempts without restarting from zero); `opus-worker` escalation when Sonnet fails the same blocker twice; plan-comment-as-claim posted before the implementer branches; and an optional prior-art web-research lane for tier-3 questions about external/standard approaches. Accepts an `ASSESSMENT` block from the new `issue` router and skips its own assess step.
- `issue-do`: accepts the `issue` router's `ASSESSMENT` (skips re-deriving scope), claims the issue before dispatch, escalates to `opus-worker` after two failed Sonnet review rounds, treats executor silence/idle as failure rather than success (completion handshake — confirm a PR actually landed on GitHub), packages its plan as an epic-plan seed comment when it discovers the issue is multi-session (instead of discarding the work), and drops the stale `TIDY` flag that `dispatch.md` ignores.

### Fixed
- Add an install-contract check so shipped Claude/Codex skills and `epic-tools` cannot silently point at different checkouts
- Fix skill frontmatter so all shipped skills pass validation
- Remove stale completion-audit documentation from the current `epic-tools` surface
- `epic-tools revert` and `cleanup` now require `--yes` or interactive confirmation
- `codex/epic-run/SKILL.md`: replace `~/.claude/state` hardcoded path with runtime-neutral note
- LICENSE: change copyright from "Serg" to "skill-issue contributors"

### Removed
- `issue-do` skill — folded into `/resolve-issue`'s self-scaling tier-1 light path; it was never symlinked, so nothing installed it.
- Empty `grill-me/` directories (skill was never included)
- Empty `codex/epic-plan/references/` directory
- Extra `agents/README.md` from the Codex `epic-plan` skill package
- `issue-sweep` skill and its scripts (never shipped — added and removed within this unreleased window). Its one unique behavior, claiming the issue before work, is now built into the `issue` router and the `issue-do` / `resolve-issue` rungs.

## Initial public release (2026-05-22)

- `epic-plan`, `epic-run`, `epic-retro`, `zero` for Claude
- `epic-plan`, `epic-run`, `zero` for Codex
- `epic-tools` CLI
