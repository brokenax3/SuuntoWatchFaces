#!/bin/sh
# Builds bin/DotMatrix.prg for the vivoactive 5. Generates an untracked signing key the first time.
# Pass a device id to build for another watch in the simulator, e.g. scripts/build.sh venu3
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
# shellcheck source=connectiq-env.sh
. "$ROOT/scripts/connectiq-env.sh"

DEVICE=${1:-vivoactive5}
KEY_DIR="$ROOT/local-config"
PEM_KEY="$KEY_DIR/developer_key.pem"
DER_KEY="${CONNECTIQ_KEY:-$KEY_DIR/developer_key.der}"
OUTPUT="$ROOT/bin/DotMatrix.prg"

mkdir -p "$KEY_DIR" "$ROOT/bin"

if [ ! -f "$DER_KEY" ]; then
    command -v openssl >/dev/null 2>&1 || {
        echo "OpenSSL is required to generate a local Connect IQ signing key." >&2
        exit 1
    }
    umask 077
    openssl genrsa -out "$PEM_KEY" 4096 >/dev/null 2>&1
    openssl pkcs8 -topk8 -inform PEM -outform DER -in "$PEM_KEY" -out "$DER_KEY" -nocrypt
    echo "Generated untracked developer key: $DER_KEY"
fi

cd "$ROOT"
"$CONNECTIQ_SDK/bin/monkeyc" \
    -f monkey.jungle \
    -d "$DEVICE" \
    -o "$OUTPUT" \
    -y "$DER_KEY" \
    -w

echo "Built $OUTPUT"
