#!/bin/sh
# Portable setup: no root, no shell-profile mutation, no dependency install without consent.
set -eu
cd "$(dirname "$0")"
if ! command -v python3 >/dev/null 2>&1; then
    echo "Python 3.9+ is required. Install it from your platform's package manager." >&2
    exit 1
fi
exec python3 scripts/setup_octa.py "$@"
