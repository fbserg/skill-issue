---
name: split
description: "Investigate a big task and break it into GitHub sub-issues that run in parallel. /split TOPIC or issue number, or any ask to break up or scope work too big for one session. Writes no code."
---

Investigate the task as far as it needs. Then file a tracker issue with one
sub-issue per piece (`gh issue create --parent <tracker>`). Write no code.

- Each sub-issue fits one fresh context. It gives the scope, the acceptance
  check and the likely files.
- Siblings own disjoint files, so they run in parallel. Mark only real
  dependencies (`--blocked-by`).
- Really one piece → file one issue and say so.

Report the pieces and the commands that run them: `/blitz <numbers>` per
independent wave, `/resolve-issue <N>` for a single one. Then stop.
