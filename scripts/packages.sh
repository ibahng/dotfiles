#!/bin/bash
# Check, install, or explicitly upgrade the repository's declared packages.
set -euo pipefail

usage() {
    echo 'Usage: packages.sh [check|install|upgrade]'
}

operation=${1:-check}
if [ "$#" -gt 1 ]; then usage >&2; exit 2; fi
case "$operation" in
    -h|--help) usage; exit 0 ;;
    check|install|upgrade) ;;
    *) usage >&2; exit 2 ;;
esac
script_dir=$(cd -- "$(dirname -- "$0")" && pwd)
if ! command -v brew >/dev/null 2>&1; then
    for candidate in /opt/homebrew/bin/brew /usr/local/bin/brew; do
        if [ -x "$candidate" ]; then export PATH="$(dirname -- "$candidate"):$PATH"; break; fi
    done
fi
if ! command -v brew >/dev/null 2>&1; then
    echo 'Homebrew is required. Install it using https://brew.sh, then rerun this command.' >&2
    exit 2
fi
export HOMEBREW_NO_AUTO_UPDATE=1
case "$operation" in
    check) exec brew bundle check --no-upgrade --verbose --file="$script_dir/Brewfile" ;;
    install) exec brew bundle install --no-upgrade --file="$script_dir/Brewfile" ;;
    upgrade) exec brew bundle upgrade --file="$script_dir/Brewfile" ;;
esac
