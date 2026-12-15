#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PATH="$PATH:$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin"
if ! command -v uv >/dev/null; then
    echo "Install uv from https://docs.astral.sh/uv/ and open App Weft again."
    exit 1
fi
exec uv run --no-project --python 3.12 --no-config start.py "$@"
