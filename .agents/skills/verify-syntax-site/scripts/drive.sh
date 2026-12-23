#!/usr/bin/env bash
source "$(dirname "$0")/lib.sh"
read_run
owns_server
python3 "$here/drive.py" "$url" "$evidence"
