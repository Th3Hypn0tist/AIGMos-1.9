#!/bin/sh
# Explicit operator launcher. No git, test execution or source writes.
set -eu
cd "$(dirname "$0")/../.."
IP=${1:?Usage: sh development/coderunner/start.sh LAN_IP [MODEL] [ROUTINE]}
MODEL=${2:-gpt-oss:20b}
ROUTINE=${3:-architecture}
case "$ROUTINE" in architecture|review|plan|implementation|routine|role|tool) ;; *) echo "Unknown routine" >&2; exit 2;; esac
DIGEST=$(curl -fsS http://127.0.0.1:11434/api/tags | python3 -c 'import json,sys; print(next(x["digest"] for x in json.load(sys.stdin)["models"] if x["name"]==sys.argv[1]))' "$MODEL")
umask 077
BASE="$HOME/.local/share/aigmos-coderunner"
mkdir -p "$BASE"
RUN=$(mktemp -d "$BASE/run.XXXXXXXX")
openssl req -x509 -newkey rsa:2048 -nodes -days 30 -subj "/CN=$IP" -addext "subjectAltName=IP:$IP" -keyout "$RUN/key.pem" -out "$RUN/cert.pem"
echo "Development installation: $RUN/instance"
PYTHONPATH=. exec python3 development/coderunner/expose.py --root "$RUN/instance" --model "$MODEL" --digest "$DIGEST" --routine "$ROUTINE" --bind 0.0.0.0 --host "$IP" --port "${PORT:-8885}" --num-ctx "${NUM_CTX:-24576}" --cert "$RUN/cert.pem" --key "$RUN/key.pem"
