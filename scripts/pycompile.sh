#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

PY="/opt/pcca-app/venv/bin/python"
FILES="$(find app -name '*.py' -type f | sort)"

echo "Compiling $(echo "$FILES" | wc -l) python files..."
$PY -m py_compile $FILES
echo "OK"
