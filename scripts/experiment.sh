#!/bin/bash
# Run a trusted foreground experiment in a disposable copy of a pinned commit.
set -euo pipefail
if (( $# < 2 )); then
    echo "Usage: bash scripts/experiment.sh REV COMMAND [ARG ...]" >&2
    exit 2
fi
top=$(git rev-parse --show-toplevel)
commit=$(git rev-parse --verify --end-of-options "$1^{commit}")
shift
echo "Experiment on $commit" >&2

cleanup() {
    local status=$?
    trap '' HUP INT TERM
    if ! rm -rf -- "$work" 2>/dev/null; then
        # A permission test may have left a directory unreadable. Only change
        # directories in our own tree, never symlink targets or hard-linked files.
        find -P "$work" -type d -exec chmod u+rwx {} \; || :
        if ! rm -rf -- "$work"; then
            echo "Could not remove $work" >&2
            if (( status == 0 )); then status=1; fi
        fi
    fi
    exit "$status"
}
base=$(cd -- "${TMPDIR:-/tmp}" && pwd -P)
work=$(mktemp -d "$base/vein-experiment.XXXXXXXX")
trap cleanup EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM
mkdir "$work/source" "$work/tmp"
git -C "$top" archive "$commit" | tar -xf - -C "$work/source"
# Don't pass a parent Git index or Blood store into the experiment.
vars=$(git rev-parse --local-env-vars)
unset $vars BLOOD_DB
export GIT_CEILING_DIRECTORIES="$work" TMPDIR="$work/tmp"
(cd "$work/source" && exec "$@")
