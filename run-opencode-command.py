#!/usr/bin/env python3
"""Ejecuta en la PC las órdenes que llegan desde el dashboard y publica la respuesta."""
import json, os, subprocess, sys, urllib.request

FB = "https://mi-dashboard-uae-default-rtdb.europe-west1.firebasedatabase.app"
CMD = sys.argv[1] if len(sys.argv) > 1 else "/tmp/opencode_remote_cmd.json"
APPLIED = os.path.expanduser("~/.local/state/opencode_remote_cmd_applied.json")

def put_result(text):
    body = json.dumps({"at": int(__import__("time").time() * 1000), "text": text}).encode()
    req = urllib.request.Request(FB + "/opencodeCommandResult.json", data=body,
                                 headers={"Content-Type": "application/json"}, method="PUT")
    try:
        urllib.request.urlopen(req, timeout=10).read()
    except Exception as e:
        print("error publicando resultado:", e, file=sys.stderr)

try:
    cmd = json.load(open(CMD, encoding="utf-8")) or {}
except Exception:
    sys.exit(0)

cid = str(cmd.get("id") or "")
if not cid:
    sys.exit(0)
try:
    if json.load(open(APPLIED, encoding="utf-8")).get("id") == cid:
        sys.exit(0)
except Exception:
    pass

if not cmd.get("enabled"):
    put_result("El modo ausente está desactivado. Actívalo en el widget de permisos.")
    json.dump({"id": cid}, open(APPLIED, "w"))
    sys.exit(0)

text = str(cmd.get("text") or "").strip()
if not text:
    sys.exit(0)

exe = os.path.expanduser("~/.opencode/bin/opencode")
try:
    p = subprocess.run([exe, "run", text], capture_output=True, text=True, timeout=180,
                       cwd=os.path.expanduser("~"))
    out = (p.stdout or "") + (("\n" + p.stderr) if p.stderr else "")
    out = out.strip() or "(sin salida)"
    if len(out) > 6000:
        out = out[-6000:]
except subprocess.TimeoutExpired:
    out = "La orden tardó más de 3 minutos y se detuvo."
except Exception as e:
    out = "No se pudo ejecutar: " + str(e)

put_result(out)
os.makedirs(os.path.dirname(APPLIED), exist_ok=True)
json.dump({"id": cid}, open(APPLIED, "w"))
print("orden ejecutada", cid)
