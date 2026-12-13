#!/bin/bash
# Run from this directory. The public source archive contains only upstream
# tracked bytes and the listed local recipes. Never archive the install dir.
set -euo pipefail
rev=116ed1155c70941b653c7d5a8ecdc29635b58117
work=$(mktemp -d "$HOME/.cache/worldmonitor-build.XXXXXXXX")
trap 'rm -rf -- "$work"' EXIT
git init -q "$work/repo"
git -C "$work/repo" fetch --depth=1 https://github.com/koala73/worldmonitor.git "$rev"
mkdir "$work/src" "$work/app"
git -C "$work/repo" archive "$rev" | tar -xC "$work/src"
docker build -f Dockerfile.relay -t local/worldmonitor-relay:116ed115 "$work/src"
mkdir "$work/src/harm-build"
cp build.sh Dockerfile.app Dockerfile.relay seed.sh "$work/src/harm-build/"
tar -C "$work" -czf "$work/app/worldmonitor-source.tar.gz" src
docker build -f Dockerfile.app -t local/worldmonitor:116ed115-2 "$work/app"
