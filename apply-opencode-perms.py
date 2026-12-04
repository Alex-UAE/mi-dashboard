#!/usr/bin/env python3
"""Aplica los permisos remotos de OpenCode publicados desde el dashboard.
No borra otras claves de la configuración global; solo administra `permissions`."""
import json, os, sys, tempfile

HOME = os.path.expanduser("~")
CFG = os.path.join(HOME, ".config", "opencode", "opencode.json")
STATE = os.path.join(HOME, ".local", "state", "opencode_remote_perms.json")
REMOTE = sys.argv[1] if len(sys.argv) > 1 else "/tmp/opencode_remote_perms.json"

try:
    with open(REMOTE, encoding="utf-8") as f:
        remote = json.load(f) or {}
except Exception:
    sys.exit(0)

updated = int(remote.get("updatedAt") or 0)
if not updated:
    sys.exit(0)
try:
    with open(STATE, encoding="utf-8") as f:
        if int((json.load(f) or {}).get("updatedAt") or 0) >= updated:
            sys.exit(0)
except Exception:
    pass

cfg = {}
try:
    with open(CFG, encoding="utf-8") as f:
        cfg = json.load(f) or {}
except Exception:
    cfg = {"$schema": "https://opencode.ai/config.json"}

if remote.get("enabled"):
    actions = remote.get("actions") or {}
    rules = []
    safe_shell = bool(remote.get("shellSafe"))
    for action, allowed in actions.items():
        if not allowed:
            continue
        if action == "shell" and safe_shell:
            for cmd in ("git status *", "git diff *", "ls *", "pwd", "cat *"):
                rules.append({"action": "shell", "resource": cmd, "effect": "allow"})
        else:
            rules.append({"action": action, "resource": "*", "effect": "allow"})
    if not safe_shell or not actions.get("shell"):
        rules.append({"action": "external_directory", "resource": "*", "effect": "allow"})
    cfg["permissions"] = rules
else:
    cfg["permissions"] = []

os.makedirs(os.path.dirname(CFG), exist_ok=True)
os.makedirs(os.path.dirname(STATE), exist_ok=True)
fd, tmp = tempfile.mkstemp(dir=os.path.dirname(CFG), suffix=".json")
try:
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)
    os.replace(tmp, CFG)
    with open(STATE, "w", encoding="utf-8") as f:
        json.dump({"updatedAt": updated}, f)
    print("permisos aplicados", updated)
except Exception as e:
    print("error:", e, file=sys.stderr)
    try: os.unlink(tmp)
    except Exception: pass
