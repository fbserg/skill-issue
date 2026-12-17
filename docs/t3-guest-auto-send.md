# Auto-send T3 Code guest messages

Let guests prompt an agent without waiting for you to press **Send** on
each message. The [helper](../tools/t3-guest-auto-send.mjs) runs on the
machine that hosts the thread. You can close the desktop app if the T3 server
stays up.

**Every current and future guest link on that server is in scope.** Anyone
who redeems a link can prompt the agent with the thread's existing access,
including full access. Review open links and pending messages first. If you
need to approve some guests individually, keep manual Send.

## Check the host

Run these commands from the repository root as the user who runs T3.
The example uses T3 Code 0.1.16 and Node.js 26. It needs no npm packages.
For a custom data directory, set `T3CODE_HOME` to the directory that contains
`userdata`.

```sh
t3 --version
t3 status
node --version
node tools/t3-guest-auto-send.mjs
```

The last command only reads local state. It reports whether guest sharing
is on, how many active links a guest has redeemed and how many messages
await Send. If sharing is off, enable it in T3 settings on the host.

## Prove one message arrives

1. Use a disposable thread with limited access. Close any other links you
   don't trust. Stop any previous copy of this helper.
2. Choose **Share with guest** and open the link yourself in a private browser
   window. As the guest, submit `Reply with just guest-test-1`. Leave the
   owner's **Send** button alone.
3. Run the read-only check again. Expect one more pending message. Dismiss
   any other pending messages you don't want to send.
4. Start the watcher in the foreground. It sends the backlog immediately.

```sh
node tools/t3-guest-auto-send.mjs --watch-all
```

Confirm the guest's name and message appear **once** in the owner thread.
A busy agent receives it after the active turn. Submit a second message to
check live delivery. Stop with Ctrl+C, start it again and confirm neither
message repeats. Close the test link and stop the foreground copy.

## Run at login on Linux

For a user account with systemd, run the following from the repository root.
This copies the helper outside the checkout and records the directories of
the current Node and T3 launchers. Use stable launchers if you switch versions.

```sh
(
  set -eu
  node_bin=$(command -v node)
  t3_bin=$(command -v t3)
  unit_dir="$HOME/.config/systemd/user"
  install -d "$unit_dir" "$HOME/.local/lib"
  install -m 644 tools/t3-guest-auto-send.mjs "$HOME/.local/lib/t3-guest-auto-send.mjs"
  cat > "$unit_dir/t3-guest-auto-send.service" <<EOF
[Unit]
Description=Send pending T3 Code guest messages
After=t3code.service

[Service]
Environment="PATH=$(dirname "$node_bin"):$(dirname "$t3_bin"):/usr/local/bin:/usr/bin:/bin"
Environment="T3CODE_HOME=${T3CODE_HOME:-$HOME/.t3}"
ExecStart="$node_bin" "%h/.local/lib/t3-guest-auto-send.mjs" --watch-all
Restart=on-failure
RestartSec=15

[Install]
WantedBy=default.target
EOF
  systemctl --user daemon-reload
  systemctl --user enable t3-guest-auto-send.service
  systemctl --user restart t3-guest-auto-send.service
)
```

Check the service and run the delivery test below. Repeat the install
block after you update the helper or move a launcher.

```sh
systemctl --user is-enabled t3-guest-auto-send.service
systemctl --user is-active t3-guest-auto-send.service
journalctl --user -u t3-guest-auto-send.service -n 10 --no-pager
```

To run before login, the T3 server and the user service manager must both
start at boot. Check the user manager with `loginctl show-user "$USER" -p Linger`.

## After a T3 update

An update can change the database or the Send action while the service
still reports `active`. Leave the service on and open a fresh test link
as a guest. Submit `Reply with just guest-test-2`. Expect one guest message
in the owner thread and one `Sent guest message` entry in the journal.
If delivery fails, restore manual Send first. Run these commands from the repository root.

```sh
systemctl --user disable --now t3-guest-auto-send.service
journalctl --user -u t3-guest-auto-send.service -n 30 --no-pager
node tools/t3-guest-auto-send.mjs
```

| Symptom | What to check |
| --- | --- |
| T3 shows a pending message but the helper reports zero | Check the server account, `T3CODE_HOME`, guest name and link expiry. For a live link, compare the read-only query in `scan` with the installed version's `guestShare.messages` fields. |
| The count is correct but Send fails | Try manual Send on the test message. Check `t3 status` and `t3 auth session issue --help`. If manual Send works, compare the installed client's `resolveGuestMessage` action and WebSocket protocol with `send`. |
| Foreground works but the service fails | Check the unit's executable and PATH with `systemctl --user cat t3-guest-auto-send.service`. Reinstall from the shell where the foreground test passed. |

The helper checks changed threads every two seconds and all active threads
every five minutes. It skips expired links and pauses while guest sharing
is off. On resume it checks pending messages again.

T3 0.1.16 uses orchestration protocol 2. The helper asks the local CLI for
a one-minute session scoped to `orchestration:operate` and revokes it after
each request. It sends `message.dispatch` with the original `guestMessageId`
and `queue_after_active`. T3 supplies the guest attribution, text and files.
Keep that ID and a stable command ID on retries. Never write to the T3 database
or paste the guest's text into a new owner message.

Once the foreground test passes again, repeat the install block and verify
a fresh guest message. To stay on manual Send, leave the service disabled.
