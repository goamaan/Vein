#!/bin/bash
# Match the release signature format even on Macs whose ad hoc defaults differ.
set -euo pipefail
export LC_ALL=C
[[ $# == 1 || $# == 2 ]] || exit 1
app=${1:?Expected an app bundle}
details=$(codesign -d --verbose=4 "$app" 2>&1)
if ! grep -Fxq 'Hash choices=sha256' <<<"$details" || ! grep -Fxq 'Page size=16384' <<<"$details"; then
    echo "Expected SHA-256 only and 16384-byte code signing pages." >&2
    exit 1
fi

# The regular suite budgets the ad hoc build. Repeat the size checks after
# Developer ID signing and on both extractions of the stapled release.
if [[ $# == 2 ]]; then
    binary=$(stat -f %z "$app/Contents/MacOS/Vein")
    bundle=$(find "$app" ! -type d -exec stat -f %z {} + | awk '{sum += $1} END {print sum}')
    awk -v binary="$binary" -v bundle="$bundle" '
        $1 == "binary.bytes" || $1 == "bundle.bytes" {
            measured = ($1 == "binary.bytes" ? binary : bundle)
            if (++seen[$1] != 1 || NF != 3 || $2 !~ /^[0-9]+$/ || $3 !~ /^[0-9]+$/) exit 1
            printf "signed %s measured %d, limit %d, change %+d\n", $1, measured, $3, measured - $2
            if (measured > $3 || measured <= 0) exit 1
        }
        END { if (!seen["binary.bytes"] || !seen["bundle.bytes"]) exit 1 }
    ' "$2"
fi
