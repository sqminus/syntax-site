#!/usr/bin/env bash
source "$(dirname "$0")/lib.sh"
"$here/launch.sh"
trap '"$here/cleanup.sh" || exit 1' EXIT
"$here/doctor.sh"
"$here/drive.sh"
