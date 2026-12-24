#!/bin/sh
# Explicit operator launcher. No git, test execution or source writes.
set -eu
cd "$(dirname "$0")/../.."
# Select the active default-route interface's IPv4 address from kernel network settings.
# Explicit HOST override is useful on multi-interface or isolated installations.
IP=${HOST:-}
if [ -z "$IP" ]; then
    IP=$(ip -j -4 route show default | python3 -c 'import json,sys,subprocess
routes=json.load(sys.stdin)
for route in sorted(routes,key=lambda r:r.get("metric",0)):
    dev=route.get("dev")
    if not dev: continue
    rows=json.loads(subprocess.check_output(["ip","-j","-4","addr","show","dev",dev],text=True))
    addresses=[a["local"] for row in rows for a in row.get("addr_info",[]) if a.get("scope")=="global"]
    if addresses:
        print(route.get("prefsrc") if route.get("prefsrc") in addresses else addresses[0])
        break
else:
    sys.exit("No active default-route IPv4 address; set HOST explicitly.")')
fi
python3 -c 'import ipaddress,sys; ipaddress.IPv4Address(sys.argv[1])' "$IP"
MODEL=${1:-gpt-oss:20b}
ROUTINE=${2:-architecture}
case "$ROUTINE" in architecture|review|plan|implementation|routine|role|tool) ;; *) echo "Unknown routine" >&2; exit 2;; esac
DIGEST=$(curl -fsS http://127.0.0.1:11434/api/tags | python3 -c 'import json,sys; print(next(x["digest"] for x in json.load(sys.stdin)["models"] if x["name"]==sys.argv[1]))' "$MODEL")
umask 077
BASE="$HOME/.local/share/aigmos-coderunner"
mkdir -p "$BASE"
RUN=$(mktemp -d "$BASE/run.XXXXXXXX")
openssl req -x509 -newkey rsa:2048 -nodes -days 30 -subj "/CN=$IP" -addext "subjectAltName=IP:$IP" -keyout "$RUN/key.pem" -out "$RUN/cert.pem"
echo "Development installation: $RUN/instance"
PYTHONPATH=. exec python3 development/coderunner/expose.py --root "$RUN/instance" --model "$MODEL" --digest "$DIGEST" --routine "$ROUTINE" --bind 0.0.0.0 --host "$IP" --port "${PORT:-8885}" --num-ctx "${NUM_CTX:-24576}" --cert "$RUN/cert.pem" --key "$RUN/key.pem"
