#!/usr/bin/env bash
# Monitor de permisos remotos de OpenCode: lee Firebase y aplica en la PC.
URL="https://mi-dashboard-uae-default-rtdb.europe-west1.firebasedatabase.app/opencodePermissions.json"
TMP="/tmp/opencode_remote_perms.json"
SCRIPT="$(dirname "$0")/apply-opencode-perms.py"
LOG="$HOME/.local/share/dashboard-sync.log"
mkdir -p "$HOME/.local/state/opencode" "$(dirname "$LOG")"
echo "$(date '+%F %T') Monitor de permisos OpenCode iniciado" >> "$LOG"
while true; do
  if curl -fsS --max-time 10 "$URL?v=$(date +%s)" -o "$TMP" 2>/dev/null; then
    python3 "$SCRIPT" "$TMP" >> "$LOG" 2>&1
  fi
  CMDURL="${URL/opencodePermissions/opencodeCommand}"
  if curl -fsS --max-time 10 "$CMDURL?v=$(date +%s)" -o /tmp/opencode_remote_cmd.json 2>/dev/null; then
    python3 "$(dirname "$0")/run-opencode-command.py" /tmp/opencode_remote_cmd.json >> "$LOG" 2>&1
  fi
  sleep 10
done
