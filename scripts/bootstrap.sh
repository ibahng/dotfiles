#!/bin/bash
# Coordinate package setup, configuration deployment, and verification.
set -euo pipefail

usage() {
    echo 'Usage: bootstrap.sh [--apply] [--stage all|packages|links|verify] [--home DIRECTORY]'
    echo 'Default: preview/check only. --apply installs packages and applies links.'
    echo 'The destination home must exist. Package installation affects this Mac.'
}
apply=false
stage=all
target_home=$HOME
while [ "$#" -gt 0 ]; do
    case "$1" in
        --apply) apply=true; shift ;;
        --stage|--home)
            if [ "$#" -lt 2 ]; then usage >&2; exit 2; fi
            if [ "$1" = --stage ]; then stage=$2; else target_home=$2; fi
            shift 2 ;;
        -h|--help) usage; exit 0 ;;
        *) usage >&2; exit 2 ;;
    esac
done
case "$stage" in all|packages|links|verify) ;; *) usage >&2; exit 2 ;; esac
if [ "$(uname -s)" != Darwin ]; then echo 'This bootstrap supports macOS.' >&2; exit 2; fi
if [ ! -d "$target_home" ]; then echo 'The destination home must exist.' >&2; exit 2; fi
script_dir=$(cd -- "$(dirname -- "$0")" && pwd)
for prefix in /opt/homebrew/bin /usr/local/bin; do
    if [ -d "$prefix" ]; then export PATH="$prefix:$PATH"; fi
done
status=0
if [ "$stage" = all ] || [ "$stage" = packages ]; then
    operation=check
    if "$apply"; then operation=install; fi
    if /bin/bash "$script_dir/packages.sh" "$operation"; then :; else
        result=$?
        if "$apply"; then exit "$result"; fi
        status=$result
    fi
fi
if [ "$stage" = packages ]; then exit "$status"; fi
if ! command -v python3 >/dev/null 2>&1 || ! python3 -c 'import sys; sys.exit(sys.version_info < (3, 9))'; then
    echo 'Python 3.9+ is required. Run the package stage with --apply or install Python, then retry.' >&2
    exit 2
fi
if [ "$stage" = all ] || [ "$stage" = links ]; then
    operation=plan
    if "$apply"; then operation=apply; fi
    if python3 "$script_dir/install.py" "$operation" --home "$target_home"; then :; else
        result=$?
        if "$apply"; then exit "$result"; fi
        status=$result
    fi
fi
if [ "$stage" = all ] || [ "$stage" = verify ]; then
    if python3 "$script_dir/verify.py" --home "$target_home"; then :; else status=$?; fi
fi
exit "$status"
