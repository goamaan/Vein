#!/bin/bash
# Run from the release commit, with a trusted digest from the local build.
set -euo pipefail
fail() { echo "$*" >&2; exit 1; }
zip=${1:?Pass the downloaded ZIP and the expected SHA-256}
expected=${2:?Missing expected SHA-256}
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
# CLI downloads lack the browser flag. Preserve an existing quarantine and
# exercise Archive Utility's quarantine propagation on a disposable copy.
ditto "$zip" "$work/download.zip"
[[ "$expected" =~ ^[[:xdigit:]]{64}$ && $(shasum -a 256 < "$work/download.zip" | cut -d ' ' -f1) == "$expected" ]] || fail "ZIP checksum mismatch."
if ! xattr -p com.apple.quarantine "$work/download.zip" >/dev/null 2>&1; then
    xattr -w com.apple.quarantine "0083;$(printf %x "$(date +%s)");VeinTest;$(uuidgen)" "$work/download.zip"
fi
ditto -x -k "$work/download.zip" "$work/unpacked"
app="$work/unpacked/Vein.app"
bin="$app/Contents/MacOS/Vein"
xattr -p com.apple.quarantine "$app" >/dev/null
cmp Info.plist "$app/Contents/Info.plist"
[[ $(lipo -archs "$bin") == arm64 ]] || fail "Expected an arm64 executable."
[[ $(xcrun vtool -show-build "$bin" | awk '/minos/ {print $2}') == 15.0 ]] || fail "Expected macOS 15.0 deployment target."
codesign --verify --deep --strict -R='anchor apple generic and certificate leaf[field.1.2.840.113635.100.6.1.13] exists and identifier "com.goamaan.vein"' "$app"
details=$(codesign -dvvv "$app" 2>&1)
[[ "$details" == *'(runtime)'* && "$details" == *'Timestamp='* ]] || fail "Missing hardened runtime or secure timestamp."
codesign -d --entitlements - "$app" > "$work/entitlements" 2>/dev/null
[[ ! -s "$work/entitlements" ]] || fail "Unexpected entitlements."
xcrun stapler validate "$app"
[[ $(LC_ALL=C spctl --status) == "assessments enabled" ]] || fail "Gatekeeper assessments are disabled."
spctl --assess --type execute "$app"
bash scripts/smoke.sh "$app"
