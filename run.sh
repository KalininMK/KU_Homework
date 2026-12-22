#!/usr/bin/env bash
set -eu
project="$(cd -- "$(dirname -- "$0")" && pwd)"
export PYTHONUTF8=1
if command -v py >/dev/null 2>&1 && py -3 -V >/dev/null 2>&1; then
    python_cmd=(py -3)
elif command -v python3 >/dev/null 2>&1; then
    python_cmd=(python3)
else
    python_cmd=(python)
fi
if [[ "${1:-}" == "test" ]]; then
    cd -- "$project"
    exec "${python_cmd[@]}" -m unittest discover -s tests -v
fi
exec "${python_cmd[@]}" "$project/main.py" "$@"
