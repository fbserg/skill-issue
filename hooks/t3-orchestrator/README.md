# T3 Code orchestrator

Keep a T3 thread available for questions while workers edit files and run
tests. Start a message with a line of its own.

```text
orchestrator on
Ask a worker to count the tracked Markdown files and show the command it ran.
```

You can also send `orchestrator on` alone and give the task later.
Send `orchestrator status` for the current request and worker states.
Send `orchestrator off` to resume normal tool use. Running workers can finish.
Each thread has its own setting.

## Install

Use a trusted, stable checkout on the machine running T3 Code. You need
Python 3.9+ with SQLite JSON support, T3 delegation tools and a provider
that runs command hooks. Open Antigravity in T3 once to create its profile
if you plan to use it. Run from the repository root and choose either
provider or both.

```sh
python3 hooks/t3-orchestrator/install.py --codex --show
python3 hooks/t3-orchestrator/install.py --antigravity --show
python3 hooks/t3-orchestrator/install.py --codex --antigravity
```

The first two commands print the registrations. The last merges them into
`~/.codex/hooks.json` and every existing T3 Antigravity profile under
`~/.t3/userdata/providers/antigravity/*/config/hooks.json`. Set `CODEX_HOME` or
`T3CODE_HOME` for custom locations. The hook also needs the same `T3CODE_HOME`
in the provider's environment. Rerun after adding a profile.

The installer checks all selected files first. For a symlink, merge the
printed entries into the managed source yourself. Keep other hooks in place.
The commands point to this checkout. Review the [hook](orchestrator.py) and
[prompt](prompt.md) before enabling hooks and approving the commands in
your provider. Start a fresh T3 session.

## Verify

Send the example above. Look for a T3 worker, then ask for status. Check
the worker's command and count. Send `orchestrator off` and ask the parent
to run the same command directly. Both counts should agree in an unchanged
checkout. Repeat after provider or T3 upgrades.

## How it works

- The hook reads `userdata/statev2.sqlite` in read-only mode. It looks for a
  unique running parent thread by its native session ID. It recognizes the
  default and `_second` instances of Codex and Antigravity. Only direct user
  messages from the web or mobile app can change the mode.
- On a prompt, the parent receives the latest request and up to 12 worker
  titles with their states, active workers first. The hook masks common
  credential patterns. Keep secrets out of prompts and titles.
- Codex gets reminders after tool use. Antigravity gets them before model
  calls. The parent can coordinate through T3 and perform simple reads.
  The pre-tool hook directs edits, builds and other commands to workers.
- A stop hook can ask once for evidence if the parent claims completion
  prematurely. For Antigravity it checks the final transcript record.
  Review important results yourself.

This is a workflow aid. It relies on T3's internal schema and provider
events. An unknown session, missing database or incompatible schema leaves
normal tool use in place. The hook also steps aside when T3's
`userdata/settings.json` has `"captainModeEnabled": true`.

## Remove

Use the original checkout and the same provider flags before moving or
deleting the checkout. Start a fresh session afterward.

```sh
python3 hooks/t3-orchestrator/install.py --codex --antigravity --remove
```

If you merged entries by hand, remove those same entries at the source.
