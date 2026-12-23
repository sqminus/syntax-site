#!/usr/bin/env bash
source "$(dirname "$0")/lib.sh"
mkdir -p "$base"
mkdir "$state" || { echo "Check existing run with doctor.sh or cleanup.sh" >&2; exit 1; }
evidence=$(mktemp -d "$base/evidence.XXXXXXXX")
nohup python3 "$here/serve.py" "${evidence##*/}" </dev/null >"$state/http.log" 2>&1 &
child=$!
for ((i=0; i<100; i++)); do
  if [[ -f $state/server ]]; then
    read_run
    echo "$url PID $pid evidence $evidence"
    exit 0
  fi
  kill -0 "$child" 2>/dev/null || break
  sleep .05
done
cat "$state/http.log" >&2
kill "$child" 2>/dev/null || true
rm -rf "$state"
exit 1
