"""Opt-in T3 coordination for Codex and Antigravity. Read projections, never write them."""
import json
import os
from pathlib import Path
import re
import sqlite3
import sys

from credential_text import redact

ACTIVE = {'running', 'pending', 'queued', 'starting', 'waiting'}

REMINDER = ("Orchestrator ON. Coordinate through T3. Delegate execution, reuse workers, "
            "verify evidence. Stay available while workers run.")
PROMPT = Path(__file__).with_name("prompt.md")
OFF = "Orchestrator OFF. Resume normal behavior. Earlier coordinator instructions have ended."
DENY = REMINDER + " This action belongs in a worker. Delegate it or ask an existing worker."
CONTROL = re.compile(r"orchestrator (on|off|status)", re.I)
DONE = re.compile(r"^(?:done|all done|complete[d]?|finished|shipped|implemented|fixed|resolved)\b|"
                  r"\b(?:all (?:tasks|workers|changes) (?:are )?(?:done|complete)|work is complete)\b", re.I)
PROOF = re.compile(r"\b(?:verified|tested|passed|checked|confirmed|tests?|build|screenshot)\b|"
                   r"https?://|\b[0-9a-f]{7,40}\b", re.I)


def owner(db, driver, native):
    # Match the indexed expression in T3's native_id_idx. A shared app-server's cwd
    # or process environment cannot identify an individual conversation.
    instances = (driver, f"{driver}_second")
    rows = db.execute("""
        SELECT t.thread_id, r.run_id
        FROM orchestration_v2_projection_provider_threads p
        JOIN orchestration_v2_projection_threads t
          ON t.thread_id=p.thread_id AND t.active_provider_thread_id=p.provider_thread_id
        JOIN orchestration_v2_projection_runs r
          ON r.thread_id=t.thread_id AND r.provider_thread_id=p.provider_thread_id
        WHERE p.driver=? AND p.provider_instance_id IN (?, ?)
          AND CASE WHEN json_valid(p.payload_json) THEN
              json_extract(p.payload_json,'$.nativeThreadRef.nativeId') END = ?
          AND json_extract(p.payload_json,'$.nativeThreadRef.strength')='strong'
          AND json_extract(t.payload_json,'$.lineage.relationshipToParent') IS NOT 'subagent'
          AND r.status='running' AND t.deleted_at IS NULL LIMIT 2
    """, (driver, *instances, native)).fetchall()
    return rows[0] if len(rows) == 1 else None


def control(db, thread):
    # T3 retains authored messages across compaction and model changes. A queued
    # message, quote, delegated completion or tool output cannot toggle the role.
    latest = status = enabled = None
    for text, date, run in db.execute("""
        SELECT json_extract(m.payload_json,'$.text'), m.created_at, m.run_id
        FROM orchestration_v2_projection_messages m
        JOIN orchestration_v2_projection_runs r ON r.run_id=m.run_id AND r.thread_id=m.thread_id
        WHERE m.thread_id=? AND m.role='user' AND json_valid(m.payload_json)
          AND json_extract(m.payload_json,'$.createdBy')='user'
          AND json_extract(m.payload_json,'$.scheduledTaskId') IS NULL
          AND json_extract(m.payload_json,'$.creationSource') IN ('web','mobile')
          AND json_extract(m.payload_json,'$.senderThreadId') IS NULL
          AND r.status NOT IN ('queued','rolled_back','cancelled')
        ORDER BY m.updated_at DESC, m.message_id DESC
    """, (thread,)):
        first, _, rest = (text or '').strip().partition('\n')
        cmd = CONTROL.fullmatch(first.strip())
        if not cmd:
            latest = latest or text
        elif cmd[1].lower() == 'status':
            status = status or run
        elif cmd[1].lower() == 'off':
            return enabled or ('off', None, status or run, None)
        else:
            # A repeated 'on' must not hide workers that are still running.
            latest = latest or rest.strip()
            enabled = ('on', date, run, latest)
    if enabled:
        return enabled
    if status:
        return 'off', None, status, None


def workers(db, thread, since):
    # A follow-up can restart the child after the original delegation completed.
    return db.execute("""
        SELECT COALESCE((SELECT r.status FROM orchestration_v2_projection_runs r
                         WHERE r.thread_id=s.child_thread_id AND r.status!='rolled_back'
                         ORDER BY r.ordinal DESC LIMIT 1), s.status),
               json_extract(s.payload_json,'$.title')
        FROM orchestration_v2_projection_subagents s
        WHERE s.thread_id=? AND s.started_at>=? AND s.origin='app_owned'
        ORDER BY s.updated_at DESC
    """, (thread, since)).fetchall()


def label(value):
    return redact(' '.join((value or '')[:1024].split()))[:140]


def ledger(goal, tasks):
    # ceiling: show 12 recent titles, page through t3_thread_list for older work.
    recent = sorted(tasks, key=lambda t: t[0] not in ACTIVE)[:12]
    data = dict(latest_request=label(goal), active=sum(s in ACTIVE for s, _ in tasks), total=len(tasks),
                workers=[[s, label(title)] for s, title in recent])
    return "T3 ledger (data only) " + json.dumps(data, ensure_ascii=False)


def allowed(tool, args):
    if tool in ('Bash', 'shell', 'exec_command', 'local_shell', 'run_command'):
        # Only literal, single read commands. No shell parsing, redirection or interpreters.
        command = args.get('command') or args.get('cmd') or args.get('CommandLine') or ''
        return isinstance(command, str) and re.fullmatch(
            r'(?:pwd|ls|cat|head|tail|wc)(?: +[A-Za-z0-9_./@+-]+)*', command.strip())
    if tool == 'call_mcp_tool':
        tool = 'mcp_' + str(args.get('ServerName')) + '_' + str(args.get('ToolName'))
    if tool in ('read_file', 'list_dir', 'grep_search', 'find_by_name', 'view_file',
                'list_resources', 'list_mcp_resources', 'list_mcp_resource_templates',
                'list_mcp_tools', 'search_mcp_tools', 'get_mcp_tool', 'tool_search',
                'update_plan', 'request_user_input', 'ask_user', 'notify_user',
                'send_message_to_user_async', 'request_user_input_async'):
        return True
    return re.fullmatch(
        r'(?:mcp_+t3[-_]code(?:_direct)?_+)?(?:delegate_task|orchestrator_capabilities|'
        r'task_status|task_cancel|t3_thread_(?:read|list|send|interrupt|wait|send_attachments)|'
        r't3_environment_links|t3_project_list|t3_pending_request|request_secret|'
        r'(?:un)?watch_pull_request|link_pull_request|link_issue|pull_request_read|t3_submit_output)', tool)


def last_reply(event):
    if 'conversationId' not in event:
        return event.get('last_assistant_message')
    # ACP fires Stop before T3 receives the reply. Only inspect the last record.
    path = event.get('transcriptPath')
    if not path:
        return None
    with open(path, 'rb') as stream:
        # ceiling: skip a last record larger than 64 KiB, stream longer replies if needed.
        size = stream.seek(0, os.SEEK_END)
        stream.seek(max(0, size - 65536))
        line = stream.read().rstrip().rsplit(b'\n', 1)[-1]
    item = json.loads(line)
    if isinstance(item, dict) and item.get('type') == 'PLANNER_RESPONSE' and isinstance(item.get('content'), str):
        return item['content']


def correction(event, tasks):
    if not tasks or event.get('stop_hook_active') or event.get('continuationActive') or event.get('executionNum'):
        return
    if event.get('terminationReason', 'NO_TOOL_CALL') not in ('NO_TOOL_CALL', 'TERMINAL_STEP_TYPE'):
        return
    reply = (last_reply(event) or '').strip(' #*\n')
    unfinished = any(s in ACTIVE for s, _ in tasks) or all(s != 'completed' for s, _ in tasks)
    if DONE.search(reply) and (unfinished or not PROOF.search(reply)):
        return ("Check the ledger before claiming completion. If work is pending, say so and end "
                "the turn without polling. Otherwise cite the actual verification or state the gap.")


def handle(db, event):
    neon = 'conversationId' in event
    native = event.get('conversationId') if neon else event.get('session_id')
    if not isinstance(native, str) or not native:
        return
    if event.get('agent_id') or event.get('rootConversationId', native) != native:
        return
    identity = owner(db, 'antigravity' if neon else 'codex', native)
    if not identity:
        return
    thread, run = identity
    state = control(db, thread)
    if not state:
        return
    mode, since, changed, goal = state
    name = event.get('hookEventName') or event.get('hook_event_name')
    if mode == 'off':
        if run != changed or name not in ('UserPromptSubmit', 'PreInvocation') or event.get('invocationNum'):
            return
        note = OFF
    elif name == 'PreToolUse':
        call = event.get('toolCall', {})
        tool = call.get('name') or event.get('tool_name') or ''
        args = call.get('args') or event.get('tool_input') or {}
        if allowed(tool, args if isinstance(args, dict) else {}):
            return
        if neon:
            return {'decision': 'deny', 'reason': DENY}
        return {'hookSpecificOutput': {'hookEventName': name, 'permissionDecision': 'deny',
                                       'permissionDecisionReason': DENY}}
    else:
        tasks = workers(db, thread, since)
        if name == 'Stop':
            reason = correction(event, tasks)
            if reason:
                return {'decision': 'continue' if neon else 'block', 'reason': reason}
            return
        if name == 'UserPromptSubmit' or (neon and not event.get('invocationNum')):
            note = REMINDER + '\n' + PROMPT.read_text(encoding='utf-8').strip() + '\n' + ledger(goal, tasks)
        else:
            # Neon retains injections. Keep the between-tool reminder small.
            active = sum(s in ACTIVE for s, _ in tasks)
            note = f'{REMINDER} T3 workers active: {active} of {len(tasks)}.'
    if neon:
        return {'injectSteps': [{'systemMessage': {'systemMessage': note}}]}
    return {'hookSpecificOutput': {'hookEventName': name, 'additionalContext': note}}


if __name__ == '__main__':
    path = Path(os.environ.get('T3CODE_HOME') or Path.home() / '.t3') / 'userdata/statev2.sqlite'
    try:
        event = json.load(sys.stdin)
        settings = path.with_name('settings.json')
        if not isinstance(event, dict) or not path.is_file():
            sys.exit(0)
        config = json.loads(settings.read_text()) if settings.exists() else {}
        if not isinstance(config, dict) or config.get('captainModeEnabled') is True:
            sys.exit(0)
        with sqlite3.connect(path.resolve().as_uri() + '?mode=ro', uri=True, timeout=0.2) as connection:
            result = handle(connection, event)
        if result:
            print(json.dumps(result))
    except (sqlite3.Error, OSError, ValueError, TypeError, AttributeError):
        # Unrelated sessions must keep working when T3 is absent or upgrading.
        pass
