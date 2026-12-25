#!/bin/sh
# Local operator launcher. Reuses the existing authenticated Coder/Q composition.
# No source writes, installs into the main runtime, external requests or tests.
set -eu
cd "$(dirname "$0")/../.."
MODEL=${1:-gpt-oss:20b}
BASE=${AIGMOS_CHAT_HOME:-"$HOME/.local/share/aigmos-chat"}
ROOT="$BASE/instance"
TLS="$BASE/tls"
PORT=${PORT:-8886}
OLLAMA_PORT=${OLLAMA_PORT:-11434}
NUM_CTX=${NUM_CTX:-24576}
MAX_TOKENS=${MAX_TOKENS:-4096}
TIMEOUT=${TIMEOUT:-900}
# Select the exact already-installed, non-cloud model. The adapter does not download.
DIGEST=$(PYTHONPATH=. python3 - "$MODEL" "$OLLAMA_PORT" <<'PY'
import sys
from system.library.adapters.ollama import Ollama
rows = Ollama(port=int(sys.argv[2])).installed()
matches = [digest for name, digest in rows if name == sys.argv[1]]
if len(matches) != 1:
    sys.exit("Select an exact installed local Ollama model tag.")
print(matches[0])
PY
)
umask 077
mkdir -p "$TLS"
if [ ! -e "$TLS/key.pem" ] && [ ! -e "$TLS/cert.pem" ]; then
    openssl req -x509 -newkey rsa:2048 -nodes -days 365 \
        -subj "/CN=127.0.0.1" -addext "subjectAltName=IP:127.0.0.1" \
        -keyout "$TLS/key.pem" -out "$TLS/cert.pem"
fi
if [ ! -f "$TLS/key.pem" ] || [ ! -f "$TLS/cert.pem" ]; then
    echo "Incomplete TLS identity; inspect $TLS. Existing keys are not overwritten." >&2
    exit 1
fi
# Existing STATE and role pin remain untouched. Exact profile must match on resume.
set -- --root "$ROOT" --model "$MODEL" --digest "$DIGEST" --routine all \
    --bind 127.0.0.1 --host 127.0.0.1 --port "$PORT" \
    --ollama-port "$OLLAMA_PORT" --num-ctx "$NUM_CTX" --max-tokens "$MAX_TOKENS" \
    --timeout "$TIMEOUT" --cert "$TLS/cert.pem" --key "$TLS/key.pem" --jeeves
if [ -e "$ROOT" ]; then
    set -- "$@" --resume
fi
printf 'Persistent local chat installation: %s\n' "$ROOT"
printf 'Open https://127.0.0.1:%s and verify the certificate.\n' "$PORT"
openssl x509 -in "$TLS/cert.pem" -noout -fingerprint -sha256
PYTHONPATH=. exec python3 development/coderunner/expose.py "$@"
