#!/usr/bin/env bash
source "$(dirname "$0")/lib.sh"
[[ -d $state ]] || exit 0
read_run
if kill -0 "$pid" 2>/dev/null; then
  owns_server || { echo "Server identity mismatch" >&2; exit 1; }
  kill "$pid"
fi
for ((i=0; i<100; i++)); do
  kill -0 "$pid" 2>/dev/null || break
  sleep .05
done
if kill -0 "$pid" 2>/dev/null; then exit 1; fi
python3 - "$port" <<'PY'
import socket
import sys
with socket.socket() as sock:
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(("127.0.0.1", int(sys.argv[1])))
PY
rm -rf "$state"
echo "Stopped $pid, port $port free. Evidence retained in $evidence"
