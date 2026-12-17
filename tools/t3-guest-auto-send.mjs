// See ../docs/t3-guest-auto-send.md. Without --watch-all, only report counts.
import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";
import { DatabaseSync } from "node:sqlite";
import { setTimeout as delay } from "node:timers/promises";

const args = process.argv.slice(2);
const watch = args.length === 1 && args[0] === "--watch-all";
if (args.length && !watch) {
  console.error("Usage: node tools/t3-guest-auto-send.mjs [--watch-all]");
  process.exit(2);
}

const base = process.env.T3CODE_HOME || join(homedir(), ".t3");
const data = join(base, "userdata");
const read = file => JSON.parse(readFileSync(join(data, file), "utf8"));
const enabled = () => read("settings.json").guestSharingEnabled === true;

// T3 updates the thread when a guest submits. Use its updated_at index between full scans.
function scan(since) {
  const db = new DatabaseSync(join(data, "statev2.sqlite"), { readOnly: true, timeout: 3000 });
  try {
    const rows = db.prepare(`
      SELECT t.thread_id, json_extract(t.payload_json, '$.guestShare.expiresAt') AS expires_at,
             json_extract(m.value, '$.id') AS message_id
      FROM orchestration_v2_projection_threads t
      LEFT JOIN json_each(t.payload_json, '$.guestShare.messages') m
        ON json_extract(m.value, '$.status') = 'pending'
      WHERE t.deleted_at IS NULL AND t.archived_at IS NULL AND t.updated_at >= ?
        AND json_extract(t.payload_json, '$.guestShare.guestName') IS NOT NULL
        AND julianday(expires_at) > julianday('now')
      ORDER BY t.updated_at, t.thread_id, m.key
    `).all(since);
    return {
      active: new Set(rows.map(row => row.thread_id)).size,
      pending: rows.filter(row => row.message_id),
    };
  } finally {
    db.close();
  }
}

function session(action, ...args) {
  return execFileSync("t3", ["auth", "session", action, "--base-dir", base, ...args],
    { encoding: "utf8", timeout: 10000 });
}

async function send(threadId, guestMessageId) {
  const { port } = read("server-runtime.json");
  if (!Number.isInteger(port)) throw Error("Missing local T3 port");
  const { sessionId, token } = JSON.parse(session("issue", "--scope", "orchestration:operate",
    "--ttl", "1m", "--label", "T3 guest auto-send", "--json"));
  let socket;
  try {
    const url = `ws://127.0.0.1:${port}/ws?orchestrationProtocol=2&clientSurface=cli`;
    socket = new WebSocket(url, { headers: { Authorization: `Bearer ${token}` } });
    // T3 deduplicates command IDs if a reply gets lost. It pulls the text and files itself.
    const commandId = `guest-send-${guestMessageId}`;
    const payload = {
      type: "message.dispatch", commandId, messageId: commandId, threadId, guestMessageId,
      text: "", attachments: [], dispatchMode: { type: "queue_after_active" },
      createdBy: "user", creationSource: "web",
    };
    await new Promise((resolve, reject) => {
      const timer = setTimeout(() => reject(Error("T3 dispatch timed out")), 10000);
      socket.onclose = () => {
        clearTimeout(timer);
        reject(Error("T3 disconnected"));
      };
      socket.onopen = () => socket.send(JSON.stringify({
        _tag: "Request", id: "1", tag: "orchestration.dispatchCommand", payload, headers: [],
      }));
      socket.onmessage = ({ data }) => {
        let reply;
        try {
          reply = JSON.parse(data);
        } catch {
          return reject(Error("Unexpected T3 WebSocket response"));
        }
        if (reply._tag !== "Exit" || reply.requestId !== "1") return;
        if (reply.exit._tag === "Success") resolve();
        else reject(Error("T3 declined the guest message"));
      };
    });
  } finally {
    socket?.close();
    session("revoke", sessionId);
  }
}

if (!watch) {
  const { active, pending } = scan("");
  console.log(`Guest sharing: ${enabled() ? "on" : "off"}, redeemed links: ${active}, pending: ${pending.length}`);
  process.exit(0);
}

let since = "";
let rescanAt = 0;
for (;; await delay(2000)) {
  if (!enabled()) {
    since = "";
    continue;
  }
  const now = Date.now();
  if (now >= rescanAt) {
    since = "";
    rescanAt = now + 300_000;
  }
  const { active, pending } = scan(since);
  if (!since) console.log(`Watching all shares, redeemed links: ${active}, pending: ${pending.length}`);
  // Overlap scans to catch writes that commit after the read.
  since = new Date(now - 10_000).toISOString();
  for (const { thread_id, message_id, expires_at } of pending) {
    if (!enabled()) break;
    if (!(Date.parse(expires_at) > Date.now())) continue;
    try {
      await send(thread_id, message_id);
      console.log("Sent guest message");
    } catch (error) {
      console.error(error.message);
      since = "";
      await delay(5000);
    }
  }
}
