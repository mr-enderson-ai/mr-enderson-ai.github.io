#!/usr/bin/env python3
"""Quota Leash: a hard cap on how many subagents Claude Code can launch.

Claude Code runs this before every Agent call. Over the cap, the call is refused before it starts.
Python 3.9+, standard library only. No network. Nothing leaves your machine.
Tested on macOS. Copyright (c) 2026 mr_enderson_, MIT License. Provided as is, without warranty.

  python3 quota_leash.py install      add the hook to the project in the current folder
  python3 quota_leash.py status       show today's launches
  python3 quota_leash.py uninstall    remove the hook (your other settings stay)

Caps live in .claude/quota-leash.json: {"per_session": 10, "per_day": 40}
"""
import datetime as dt
import json
import os
import shutil
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

DEFAULTS = {"per_session": 10, "per_day": 40}
COMMAND = 'python3 "$CLAUDE_PROJECT_DIR"/.claude/hooks/quota_leash.py hook'
ENTRY = {"matcher": "Agent|Task",
         "hooks": [{"type": "command", "command": COMMAND, "timeout": 10, "onFailure": "block"}]}


def caps(root):
    path = root / ".claude" / "quota-leash.json"
    data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    if not isinstance(data, dict):
        raise ValueError(f"{path} must contain a JSON object")
    out = dict(DEFAULTS, **data)
    for key in DEFAULTS:
        if type(out[key]) is not int or out[key] < 0:
            raise ValueError(f"{key} must be a whole number, 0 or more")
    return out


def database(root):
    db = sqlite3.connect(root / ".claude" / "quota-leash.db", timeout=8, isolation_level=None)
    db.execute("CREATE TABLE IF NOT EXISTS launches (day TEXT, time TEXT, session TEXT, agent TEXT, allowed INTEGER)")
    return db


def hook(root):
    event = json.load(sys.stdin)
    if event.get("tool_name") not in ("Agent", "Task"):
        return 0
    session = event["session_id"]
    agent = str((event.get("tool_input") or {}).get("subagent_type") or "default")[:60]
    limit, now = caps(root), dt.datetime.now()
    day = now.date().isoformat()
    with closing(database(root)) as db:
        db.execute("BEGIN IMMEDIATE")  # parallel launches queue here, so two calls can't take the last slot
        count = "SELECT COUNT(*) FROM launches WHERE allowed = 1 AND "
        in_session = db.execute(count + "session = ?", (session,)).fetchone()[0]
        in_day = db.execute(count + "day = ?", (day,)).fetchone()[0]
        reason = None
        if in_session >= limit["per_session"]:
            reason = f"session cap reached ({in_session}/{limit['per_session']})"
        elif in_day >= limit["per_day"]:
            reason = f"daily cap reached ({in_day}/{limit['per_day']})"
        db.execute("INSERT INTO launches VALUES (?, ?, ?, ?, ?)",
                   (day, now.strftime("%H:%M:%S"), session, agent, int(reason is None)))
        db.execute("COMMIT")
    if reason:
        print(f"Quota Leash: {reason}. Do not launch more agents. Finish the work yourself, or stop and tell "
              "the user the cap was reached. Do not change the cap.", file=sys.stderr)
        return 2
    return 0


def load_settings(path):
    data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    if not isinstance(data, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return data


def without_leash(settings):
    """Drop only our own command; keep every other hook, even one sharing our matcher."""
    hooks = settings.get("hooks", {})
    kept = []
    for group in hooks.get("PreToolUse", []):
        others = [h for h in group.get("hooks", []) if h.get("command") != COMMAND]
        if others or not group.get("hooks"):
            kept.append(dict(group, hooks=others))
    if kept:
        hooks["PreToolUse"] = kept
    else:
        hooks.pop("PreToolUse", None)
        if not hooks:
            settings.pop("hooks", None)
    return settings


def save_settings(path, settings):
    if path.exists():
        shutil.copy2(path, path.with_name(path.name + ".before-quota-leash"))
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(settings, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def install(root):
    claude = root / ".claude"
    settings = without_leash(load_settings(claude / "settings.json"))  # read first: a broken file stops us here
    (claude / "hooks").mkdir(parents=True, exist_ok=True)
    target = claude / "hooks" / "quota_leash.py"
    if Path(__file__).resolve() != target.resolve():
        shutil.copyfile(__file__, target)
    config = claude / "quota-leash.json"
    if not config.exists():
        config.write_text(json.dumps(DEFAULTS, indent=2) + "\n", encoding="utf-8")
    settings.setdefault("hooks", {}).setdefault("PreToolUse", []).append(ENTRY)
    save_settings(claude / "settings.json", settings)
    print(f"Installed in {claude}\nCaps: {config}\nCheck with /hooks in a new Claude Code session.")
    return 0


def uninstall(root):
    claude = root / ".claude"
    if (claude / "settings.json").exists():
        save_settings(claude / "settings.json", without_leash(load_settings(claude / "settings.json")))
    for name in ("hooks/quota_leash.py", "quota-leash.json", "quota-leash.db"):
        (claude / name).unlink(missing_ok=True)
    print("Removed. Your other settings are unchanged.")
    return 0


def status(root):
    limit, day = caps(root), dt.date.today().isoformat()
    if not (root / ".claude" / "quota-leash.db").exists():
        print("No launches recorded yet.")
        return 0
    with closing(database(root)) as db:
        rows = db.execute("SELECT session, SUM(allowed), SUM(1 - allowed) FROM launches WHERE day = ? "
                          "GROUP BY session ORDER BY MIN(time)", (day,)).fetchall()
    print(f"{day}: {sum(r[1] for r in rows)}/{limit['per_day']} launches, {sum(r[2] for r in rows)} refused")
    for session, allowed, refused in rows:
        print(f"  {session[:8]}  {allowed} launched today (session cap {limit['per_session']}), {refused} refused")
    return 0


def main(argv):
    actions = {"hook": hook, "install": install, "uninstall": uninstall, "status": status}
    if len(argv) != 1 or argv[0] not in actions:
        print(__doc__)
        return 1
    root = Path((os.environ.get("CLAUDE_PROJECT_DIR") if argv[0] == "hook" else None) or Path.cwd())
    try:
        return actions[argv[0]](root)
    except Exception as error:  # a leash that breaks must hold, not let go
        print(f"Quota Leash error: {type(error).__name__}: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
