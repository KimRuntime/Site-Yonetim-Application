"""
Name(s) Surname(s) : Ayhan Yakan, Mustafa Ege Türker, Nazife Kaya
Student No(s)#     : 241805017, 241805034, 241805082
General Comments   : US27 single-command local demo and read-only HTTP release check.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from urllib.request import urlopen
import venv


ROOT = Path(__file__).resolve().parent


def smoke(origin):
    for path in ("/health/", "/login/"):
        with urlopen(origin.rstrip("/") + path, timeout=45) as response:
            page = response.read(256_000).decode("utf-8")
            if response.status != 200:
                raise RuntimeError(f"Unexpected HTTP status on {path}")
            if path == "/health/" and json.loads(page) != {"status": "ok", "release": "sprint2"}:
                raise RuntimeError("Sprint 2 is not ready")
            if path == "/login/" and not all(s in page for s in ('name="username"', 'name="password"', 'Site Yönetim')):
                raise RuntimeError("Expected the login form")
            print(f"PASS  {path}  HTTP 200")


def main():
    parser = argparse.ArgumentParser(description="Start the local demo or check a running release.")
    parser.add_argument("--smoke", metavar="ORIGIN", help="Read /health/ and /login/ without signing in")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    if args.smoke:
        smoke(args.smoke)
        return
    if sys.version_info < (3, 12):
        raise SystemExit("Start with Python 3.12 or newer.")
    os.chdir(ROOT)
    local = ROOT / ".venv"
    python = local / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not python.exists():
        venv.create(local, with_pip=True)
    subprocess.run([python, "-m", "pip", "install", "-r", "requirements.txt"], check=True)
    for command in (["check"], ["migrate", "--noinput"], ["seed_demo"],
                    ["runserver", f"127.0.0.1:{args.port}", "--noreload"]):
        subprocess.run([python, "manage.py", *command], check=True)


if __name__ == "__main__":
    main()
