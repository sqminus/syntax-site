import os
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

state = Path(".verify-syntax-site/run")
with ThreadingHTTPServer(("127.0.0.1", 0), SimpleHTTPRequestHandler) as server:
    pending = state / "pending"
    pending.write_text(f"{os.getpid()} {server.server_port} {sys.argv[1]}\n")
    pending.rename(state / "server")
    server.serve_forever()
