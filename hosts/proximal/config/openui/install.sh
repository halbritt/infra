#!/usr/bin/env bash
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
dest="${XDG_DATA_HOME:-$HOME/.local/share}/openui"
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
url='https://registry.npmjs.org/@openuidev/browser-bundle/-/browser-bundle-0.2.4.tgz'
curl -fsSL "$url" -o "$stage/bundle.tgz"
digest=$(openssl dgst -sha512 -binary "$stage/bundle.tgz" | openssl base64 -A)
test "$digest" = 'zveoaDxzODD4O5Ne6LUepFkVENeaNgpnWX4UaDPslW0bA+tXxHbkkBxCCU9c3UIZLqVEZEwLD+hdigLd8hBOOw=='
tar -xzf "$stage/bundle.tgz" -C "$stage" package/dist/openui-bundle.min.js package/dist/openui-styles.css
install -d "$dest/reports"
install -m644 "$stage"/package/dist/* "$src"/site/{index.html,site.css,report.js} "$dest/"
install -m644 "$src/site/reports/hull-review.oui" "$dest/reports/"
