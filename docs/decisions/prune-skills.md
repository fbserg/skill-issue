## 2026-12-30 — Skills that only describe good work are deleted

**Decision:** The repo ships a skill only when it carries something a model
cannot infer: a protocol another program parses, a local command, a personal
preference, or a guard on a destructive run. Removed: `issue`, `split`, both
`blitz` versions, `adversary`, `adversarial-review`, `deep-research`,
`simplify-sweep`, Claude `resolve-issue`, `docs/lane-watchdog.md` and
`scripts/generate-codex-skills.py`. Codex `resolve-issue` stays because PatchCue
loads it by name and `patchcue-resolve-issue` links to its text.

**Evidence:** In 45 days of transcripts on the main machine, the removed skills
had at most a few calls each, and most had none. `zero` and `worth` stayed in
regular use.

**Reopen when:** plain requests for the same work fail twice in a way the old
skill prevented. Add back that one rule, not the skill.
