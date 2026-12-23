#!/usr/bin/env bash
set -euo pipefail
here=$(cd -P "$(dirname "${BASH_SOURCE[0]}")" && pwd)
cd "$here/../../../.."
base="$PWD/.verify-syntax-site"
state="$base/run"

read_run() {
  read -r pid port token < "$state/server"
  url="http://127.0.0.1:$port"
  evidence="$base/$token"
}

owns_server() {
  [[ $pid =~ ^[1-9][0-9]*$ && $token == evidence.* ]] &&
    [[ $(ps -ww -p "$pid" -o command=) == *"serve.py $token" ]]
}
