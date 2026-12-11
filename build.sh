#!/usr/bin/env bash
set -e
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

if [ ! -x .venv/bin/python ]; then
    python3 -m venv .venv
fi
if ! .venv/bin/python -c 'import PIL; from resvg_py import svg_to_bytes' 2>/dev/null; then
    .venv/bin/python -m pip install -r requirements.txt
fi

.venv/bin/python start.py --install
