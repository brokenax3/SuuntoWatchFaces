#!/bin/sh
# Builds, starts the Connect IQ simulator if needed, and loads the face on the vivoactive 5.
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
. "$ROOT/scripts/connectiq-env.sh"
DEVICE=${1:-vivoactive5}

"$ROOT/scripts/build.sh" "$DEVICE"
if ! pgrep -f "$CONNECTIQ_SDK/bin/simulator" >/dev/null 2>&1; then   # Git Bash has no pgrep: it is started again there
    "$(sdk_tool connectiq)" >/dev/null 2>&1 &
    sleep 3
fi
cd "$ROOT"
"$(sdk_tool monkeydo)" bin/Bakery.prg "$DEVICE"
