---
name: split
description: "Investigate a big task and break it into GitHub sub-issues that run in parallel. Use on a topic or an issue number, or on any ask to break up or scope work too big for one session. Writes no code."
---

Investigate the task, then file it as a tracker issue with native sub-issues
(`gh issue create --parent <tracker>`, `--blocked-by` for real dependencies).
Each sub-issue fits one fresh context and owns files no sibling touches, so
they run in parallel. Write no code.
