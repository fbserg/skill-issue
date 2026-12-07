---
name: worth
description: Judge whether outside knowledge (a post, article, repo, or pasted text) applies to the user's own setup. Use when a message is a bare link, or asks if something is worthwhile or applies here.
user-invocable: true
---

Read the source in full, with whatever it links to. Reduce it to concrete claims.

Judge the claims against the user's global agent rules yourself. If a claim could change one of the user's recently active projects, send one read-only subagent per such project, three at most. Give each the claims and one question: what specifically would change in this repo, with file references? Expect "nothing".
