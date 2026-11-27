#!/usr/bin/env bash
set -euo pipefail
work_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
if [[ -z "${PYTHON:-}" && -x "$work_dir/.venv/bin/python" ]]; then
    PYTHON="$work_dir/.venv/bin/python"
fi
exec "${PYTHON:-python3}" -B "$work_dir/src/main.py" "$@"
