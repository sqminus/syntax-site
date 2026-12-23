#!/usr/bin/env bash
source "$(dirname "$0")/lib.sh"
read_run
owns_server
python3 - "$url" <<'PY'
import sys
from urllib.request import urlopen
from playwright.sync_api import sync_playwright

with urlopen(sys.argv[1], timeout=5) as response:
    if b"<title>Syntax" not in response.read():
        sys.exit("Unexpected preview")
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    print("Doctor OK, Chromium", browser.version)
    browser.close()
PY
