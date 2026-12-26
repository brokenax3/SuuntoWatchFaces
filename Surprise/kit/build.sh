#!/bin/sh
# Builds a face with Suunto's own converter: build.sh <unpacked editor>/extension <face folder>
# It works on a copy, and the finished .wfa ends up in the face's folder.
set -e
ext=$1; face=$2
id=$(sed -n 's/.*"id": "\(zw[a-z0-9]*\)".*/\1/p' "$face/manifest.json")
tmp=$(mktemp -d)
mkdir "$tmp/in" "$tmp/out"
cp "$face"/*.html "$face"/*.png "$face"/*.json "$face"/main.js "$tmp/in"
node "$ext/node_modules/@suunto-internal/suuntoplus-tools/bin/build-app.js" --appID "$id" --input "$tmp/in" --output "$tmp/out" > "$tmp/log" 2>&1 || true
grep -q 'Build successful' "$tmp/log" || { cat "$tmp/log"; exit 1; }
grep -i 'warn\|exceed' "$tmp/log" || true
cp "$tmp/out/$id-q-en.wfa" "$face/"
ls -l "$face/$id-q-en.wfa"
