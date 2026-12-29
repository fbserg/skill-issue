import json
import os
from pathlib import Path
import shlex
import sqlite3
import subprocess
import sys

HOOK = Path(__file__).resolve().parents[1] / "hooks/t3-orchestrator"


def install(tmp_path, *options, check=True):
    return subprocess.run(
        [sys.executable, HOOK / "install.py", *options],
        env=dict(os.environ, HOME=str(tmp_path), CODEX_HOME=str(tmp_path / "codex"),
                 T3CODE_HOME=str(tmp_path)), capture_output=True, text=True, check=check)


def test_registration_and_removal(tmp_path):
    codex = tmp_path / "codex/hooks.json"
    codex.parent.mkdir()
    existing = {"hooks": {"PreToolUse": [{"hooks": [{"type": "command", "command": "pwd"}]}]}}
    codex.write_text(json.dumps(existing))
    profiles = [tmp_path / "userdata/providers/antigravity" / name / "config/hooks.json"
                for name in ("primary", "secondary")]
    for path in profiles:
        path.parent.mkdir(parents=True)
        path.write_text('{"other": {}}')
    options = ("--codex", "--antigravity")
    for _ in range(2):
        install(tmp_path, *options)
        events = json.loads(codex.read_text())["hooks"]
        assert events["PreToolUse"][:-1] == existing["hooks"]["PreToolUse"]
        assert set(events) == {"PreToolUse", "UserPromptSubmit", "PostToolUse", "Stop"}
        command = events["Stop"][0]["hooks"][0]
        assert shlex.split(command["command"]) == ["python3", "-B", str(HOOK / "orchestrator.py")]
        for event, groups in events.items():
            assert groups == existing["hooks"].get(event, []) + [{"hooks": [command]}]
        for path in profiles:
            assert json.loads(path.read_text()) == {"other": {}, "t3-orchestrator": {
                "PreInvocation": [command], "Stop": [command],
                "PreToolUse": [{"matcher": ".*", "hooks": [command]}]}}
    for _ in range(2):
        install(tmp_path, *options, "--remove")
        assert json.loads(codex.read_text()) == existing
        assert all(json.loads(path.read_text()) == {"other": {}} for path in profiles)


def test_preflight_leaves_managed_files_alone(tmp_path):
    options = ("--codex", "--antigravity")
    codex = tmp_path / "codex/hooks.json"
    profile = tmp_path / "userdata/providers/antigravity/main/config/hooks.json"
    assert install(tmp_path, *options, check=False).returncode
    profile.parent.mkdir(parents=True)
    for content in ("invalid", '{"t3-orchestrator": {}}'):
        profile.write_text(content)
        assert install(tmp_path, *options, check=False).returncode
        assert profile.read_text() == content and not codex.exists()
    profile.write_text("{}")
    codex.parent.mkdir()
    codex.symlink_to(profile)
    assert install(tmp_path, *options, check=False).returncode
    assert "UserPromptSubmit" in install(tmp_path, "--codex", "--show").stdout
    assert codex.is_symlink() and profile.read_text() == "{}"


def test_codex_only_without_t3(tmp_path):
    install(tmp_path, "--codex")
    path = tmp_path / "codex/hooks.json"
    registration = json.loads(path.read_text())
    command = registration["hooks"]["PreToolUse"][0]["hooks"][0]["command"]
    event = dict(session_id="s", hook_event_name="PreToolUse", tool_name="apply_patch")
    result = subprocess.run(shlex.split(command), env=dict(os.environ, T3CODE_HOME=str(tmp_path)),
                            input=json.dumps(event), text=True, capture_output=True, check=True)
    assert result.stdout == result.stderr == ""
    assert not (tmp_path / "userdata").exists()
    install(tmp_path, "--codex", "--remove")
    assert json.loads(path.read_text()) == {}


def test_orchestrator_thread_lifecycle(tmp_path):
    home = tmp_path / "userdata"
    home.mkdir()
    db = sqlite3.connect(home / "statev2.sqlite")
    db.executescript("""
        CREATE TABLE orchestration_v2_projection_threads
          (thread_id, active_provider_thread_id, deleted_at, payload_json);
        CREATE TABLE orchestration_v2_projection_provider_threads
          (thread_id, provider_thread_id, driver, provider_instance_id, payload_json);
        CREATE TABLE orchestration_v2_projection_runs
          (thread_id, provider_thread_id, run_id, status, ordinal);
        CREATE TABLE orchestration_v2_projection_messages
          (thread_id, run_id, role, created_at, updated_at, message_id, payload_json);
        CREATE TABLE orchestration_v2_projection_subagents
          (thread_id, child_thread_id, started_at, updated_at, origin, status, payload_json);
        INSERT INTO orchestration_v2_projection_threads VALUES ('t','p',NULL,'{}');
        INSERT INTO orchestration_v2_projection_provider_threads VALUES
          ('t','p','codex','codex','{"nativeThreadRef":{"strength":"strong","nativeId":"s"}}');
        INSERT INTO orchestration_v2_projection_runs VALUES ('t','p','r','running',1);
    """)

    def message(text, n, author="user", **metadata):
        db.execute("INSERT INTO orchestration_v2_projection_messages VALUES ('t','r','user',?,?,?,?)",
                   (n, n, n, json.dumps(dict(createdBy=author, creationSource="web", text=text, **metadata))))

    registration = json.loads(install(tmp_path, "--codex", "--show").stdout)
    command = registration["hooks"]["UserPromptSubmit"][0]["hooks"][0]["command"]

    def fire(**fields):
        db.commit()
        result = subprocess.run(
            shlex.split(command),
            env=dict(os.environ, T3CODE_HOME=str(tmp_path)), input=json.dumps(fields),
            capture_output=True, text=True, check=True)
        return json.loads(result.stdout or "null")

    def codex(name="UserPromptSubmit", **fields):
        return fire(hook_event_name=name, session_id="s", **fields)

    def neon(name="PreInvocation", **fields):
        return fire(hookEventName=name, conversationId="new", **fields)

    message("how does orchestrator on work?", 1)
    message("orchestrator on", 2, "agent")
    message("orchestrator on", 2, senderThreadId="worker")
    message("orchestrator on", 2, scheduledTaskId="daily")
    assert codex() is None
    message("Orchestrator on\nCheck billing token=example_value", 3)
    message("orchestrator off", 4, "agent")
    db.execute("""INSERT INTO orchestration_v2_projection_subagents VALUES
        ('t','w',4,5,'app_owned','completed','{"title":"Billing test"}')""")
    db.execute("INSERT INTO orchestration_v2_projection_runs VALUES ('w','child','a','running',2)")
    brief = codex()["hookSpecificOutput"]["additionalContext"]
    assert (HOOK / "prompt.md").read_text().strip() in brief
    assert "[REDACTED]" in brief and "example_value" not in brief
    assert "Check billing" in brief and '["running", "Billing test"]' in brief
    db.execute("UPDATE orchestration_v2_projection_provider_threads SET provider_instance_id='codex_second'")
    assert "Billing test" in str(codex())
    db.execute("UPDATE orchestration_v2_projection_provider_threads SET provider_instance_id='unrelated'")
    assert codex() is None
    db.execute("UPDATE orchestration_v2_projection_provider_threads SET provider_instance_id='codex'")
    message("orchestrator on", 6)
    message("orchestrator status", 7)
    status = str(codex())
    assert "Billing test" in status and "Check billing" in status
    assert codex(agent_id="child") is None
    assert fire(session_id="unrelated", hook_event_name="UserPromptSubmit") is None
    assert "Orchestrator ON" in codex("PostToolUse")["hookSpecificOutput"]["additionalContext"]
    assert codex("PreToolUse", tool_name="apply_patch")["hookSpecificOutput"]["permissionDecision"] == "deny"
    for cmd in ("ls && touch file", "cat a > b", "pwd\ndate", "python3 -c print()"):
        assert codex("PreToolUse", tool_name="Bash", tool_input={"command": cmd})
    assert codex("PreToolUse", tool_name="Bash", tool_input={"command": "pwd"}) is None
    assert codex("PreToolUse", tool_name="exec_command", tool_input={"cmd": "ls -l"}) is None
    assert codex("PreToolUse", tool_name="mcp__t3_code_direct__delegate_task") is None
    assert codex("PreToolUse", tool_name="spawn_agent")["hookSpecificOutput"]["permissionDecision"] == "deny"
    assert codex("Stop", last_assistant_message="Done")["decision"] == "block"
    assert codex("Stop", last_assistant_message="Done", stop_hook_active=True) is None
    assert codex("Stop", last_assistant_message="Waiting for the worker") is None

    db.execute("UPDATE orchestration_v2_projection_runs SET status='completed' WHERE run_id='a'")
    assert codex("Stop", last_assistant_message="Done")["decision"] == "block"
    assert codex("Stop", last_assistant_message="Done. Tests passed.") is None

    db.execute("""UPDATE orchestration_v2_projection_provider_threads SET
        driver='antigravity',provider_instance_id='antigravity',
        payload_json='{"nativeThreadRef":{"strength":"strong","nativeId":"new"}}'""")
    assert codex() is None
    assert "Billing test" in str(neon())
    db.execute("UPDATE orchestration_v2_projection_provider_threads SET provider_instance_id='antigravity_second'")
    assert "Orchestrator ON" in str(neon(invocationNum=2))
    assert neon(rootConversationId="other") is None
    assert neon("PreToolUse", toolCall={"name": "mcp_t3-code_delegate_task"}) is None
    assert neon("PreToolUse", toolCall={"name": "write_file"})["decision"] == "deny"
    reply = tmp_path / "reply"
    reply.write_text('{"type":"PLANNER_RESPONSE","content":"Done"}\n')
    assert neon("Stop", transcriptPath=str(reply))["decision"] == "continue"
    assert neon("Stop", transcriptPath=str(reply), continuationActive=True) is None
    db.execute("""UPDATE orchestration_v2_projection_threads SET
        payload_json='{"lineage":{"relationshipToParent":"subagent"}}'""")
    assert neon() is None
    db.execute("UPDATE orchestration_v2_projection_threads SET payload_json='{}'")
    (home / "settings.json").write_text('{"captainModeEnabled":true}')
    assert neon() is None
    (home / "settings.json").write_text('{}')
    message("orchestrator off", 8)
    assert "Orchestrator OFF" in str(neon())
    assert neon("PreToolUse", toolCall={"name": "write_file"}) is None
    message("orchestrator on", 9)
    next_brief = neon()["injectSteps"][0]["systemMessage"]["systemMessage"]
    assert '"total": 0' in next_brief and "Check billing" not in next_brief
    db.close()
