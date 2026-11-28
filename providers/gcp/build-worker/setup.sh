#!/usr/bin/env bash
# Run over SSH as the owner of the general-purpose worker.
set -euo pipefail
cloud-init status --wait
sudo apt-get -o Acquire::Retries=3 update
sudo env DEBIAN_FRONTEND=noninteractive apt-get -y -o Acquire::Retries=3 install \
    build-essential clang cmake ninja-build pkg-config ccache \
    golang-go rustc cargo python3-pip python3-venv \
    ca-certificates curl git jq ripgrep rsync tmux unzip
mkdir -p "$HOME/git" "$HOME/.cache/ccache"
ccache --set-config=max_size=5G
setting='export PATH="/usr/lib/ccache:$PATH"'
if ! grep -Fxq "$setting" "$HOME/.profile"; then
    printf '\n# Cache C/C++ compilations on the retained boot disk.\n%s\n' "$setting" >> "$HOME/.profile"
fi
