#!/bin/bash
# Run from the release commit, with a trusted digest from the local build.
set -euo pipefail
fail() { echo "$*" >&2; exit 1; }
zip=${1:?Pass the downloaded ZIP and the expected SHA-256}
expected=${2:?Missing expected SHA-256}
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
# CLI downloads lack the browser flag. Preserve an existing quarantine and
# check quarantine propagation on a disposable copy.
ditto "$zip" "$work/download.zip"
[[ "$expected" =~ ^[[:xdigit:]]{64}$ && $(shasum -a 256 < "$work/download.zip" | cut -d ' ' -f1) == "$expected" ]] || fail "ZIP checksum mismatch."
if ! xattr -p com.apple.quarantine "$work/download.zip" >/dev/null 2>&1; then
    xattr -w com.apple.quarantine "0083;$(printf %x "$(date +%s)");VeinTest;$(uuidgen)" "$work/download.zip"
fi
# AppleDouble files are interpreted as metadata by ditto but become
# unsealed files inside the app when a user extracts with unzip.
/usr/bin/unzip -Z1 "$work/download.zip" > "$work/entries"
if LC_ALL=C grep -Eq '(^|/)(\._|__MACOSX(/|$))' "$work/entries"; then
    fail "AppleDouble metadata in release ZIP."
else
    [[ $? == 1 ]] || fail "Could not inspect ZIP entries."
fi
ditto -x -k "$work/download.zip" "$work/unpacked"
/usr/bin/unzip -qq "$work/download.zip" -d "$work/plain"
diff -qr "$work/unpacked" "$work/plain"
[[ $(LC_ALL=C spctl --status) == "assessments enabled" ]] || fail "Gatekeeper assessments are disabled."

verify_app() {
    local app=$1 bin="$1/Contents/MacOS/Vein" details
    xattr -p com.apple.quarantine "$app" >/dev/null
    cmp Info.plist "$app/Contents/Info.plist"
    [[ $(lipo -archs "$bin") == arm64 ]] || fail "Expected an arm64 executable."
    [[ $(xcrun vtool -show-build "$bin" | awk '/minos/ {print $2}') == 15.0 ]] || fail "Expected macOS 15.0 deployment target."
    codesign --verify --deep --strict -R='anchor apple generic and certificate leaf[field.1.2.840.113635.100.6.1.13] exists and identifier "com.goamaan.vein"' "$app"
    bash scripts/check-signed-app.sh "$app" tests/budgets.conf
    details=$(codesign -dvvv "$app" 2>&1)
    [[ "$details" == *'(runtime)'* && "$details" == *'Timestamp='* ]] || fail "Missing hardened runtime or secure timestamp."
    codesign -d --entitlements - "$app" > "$work/entitlements" 2>/dev/null
    [[ ! -s "$work/entitlements" ]] || fail "Unexpected entitlements."
    xcrun stapler validate "$app"
    spctl --assess --type execute "$app"
    bash scripts/smoke.sh "$app"
}

verify_app "$work/unpacked/Vein.app"
verify_app "$work/plain/Vein.app"
