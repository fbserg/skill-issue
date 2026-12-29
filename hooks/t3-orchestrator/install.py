"""Register T3 hooks in the selected providers. Run from a stable checkout."""
import argparse
import json
import os
from pathlib import Path
import shlex
import tempfile


SCRIPT = Path(__file__).resolve().with_name("orchestrator.py")
COMMAND = {"type": "command", "command": "python3 -B " + shlex.quote(str(SCRIPT)), "timeout": 3}
CODEX = {event: [{"hooks": [COMMAND]}]
         for event in ("UserPromptSubmit", "PreToolUse", "PostToolUse", "Stop")}
NEON = {"PreInvocation": [COMMAND], "PreToolUse": [{"matcher": ".*", "hooks": [COMMAND]}],
        "Stop": [COMMAND]}
GROUP = "t3-orchestrator"


def update(path, codex, remove):
    if path.is_symlink():
        raise ValueError(f"{path} is a symlink. Use --show and edit its source.")
    config = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    if not isinstance(config, dict):
        raise ValueError(f"Expected a JSON object in {path}")
    original = config.copy()
    if codex:
        hooks = config.get("hooks", {})
        if not isinstance(hooks, dict):
            raise ValueError(f"Expected a hooks object in {path}")
        hooks = hooks.copy()
        for event, registration in CODEX.items():
            groups = hooks.get(event, [])
            if not isinstance(groups, list):
                raise ValueError(f"Expected a list for {event} in {path}")
            if remove and registration[0] in groups:
                remaining = [group for group in groups if group != registration[0]]
                if remaining:
                    hooks[event] = remaining
                else:
                    del hooks[event]
            elif not remove and registration[0] not in groups:
                hooks[event] = groups + registration
        if hooks:
            config["hooks"] = hooks
        elif original.get("hooks"):
            del config["hooks"]
    elif GROUP in config and config[GROUP] != NEON:
        raise ValueError(f"Different {GROUP} hooks already exist in {path}")
    elif remove:
        config.pop(GROUP, None)
    else:
        config[GROUP] = NEON
    return config if config != original else None


def write(path, config):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False, encoding="utf-8")
    try:
        with tmp:
            json.dump(config, tmp, indent=2, ensure_ascii=False)
            tmp.write("\n")
        os.replace(tmp.name, path)
    finally:
        Path(tmp.name).unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codex", action="store_true", help="use CODEX_HOME or ~/.codex")
    parser.add_argument("--antigravity", action="store_true", help="all existing T3 Antigravity profiles")
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--remove", action="store_true", help="remove this checkout's registrations")
    actions.add_argument("--show", action="store_true", help="print registrations without editing files")
    args = parser.parse_args()
    if not (args.codex or args.antigravity):
        parser.error("select --codex, --antigravity or both")
    if args.show:
        if args.codex:
            print(json.dumps({"hooks": CODEX}, indent=2))
        if args.antigravity:
            print(json.dumps({GROUP: NEON}, indent=2))
        return

    targets = []
    if args.codex:
        home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
        targets.append((home / "hooks.json", True))
    if args.antigravity:
        home = Path(os.environ.get("T3CODE_HOME") or Path.home() / ".t3")
        profiles = home.glob("userdata/providers/antigravity/*/config")
        neon = [(profile / "hooks.json", False) for profile in profiles if profile.is_dir()]
        if not neon and not args.remove:
            parser.error("open Antigravity in T3 to create its profile first")
        targets.extend(neon)

    # Check every selected file before changing any of them.
    changes = [(path, update(path, codex, args.remove)) for path, codex in targets]
    for path, config in changes:
        if config is not None:
            write(path, config)
            print(f"Updated {path}")
        else:
            print(f"Unchanged {path}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as error:
        raise SystemExit(str(error))
