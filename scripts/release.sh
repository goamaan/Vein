#!/bin/bash
# Build only committed files. Never reuse a bundle, dependency cache or signature.
set -euo pipefail
fail() { echo "$*" >&2; exit 1; }
root=$(git rev-parse --show-toplevel)
cd "$root"
status=$(git status --porcelain --untracked-files=all)
[[ -z "$status" ]] || fail "Commit or remove local changes before releasing."
commit=$(git rev-parse HEAD)
python3 scripts/release_ci.py "$commit"
version=$(plutil -extract CFBundleShortVersionString raw Info.plist)
[[ "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || fail "Expected a numeric release version."
grep -Fxq "    version: \"$version\"" package.blood || fail "Package and app versions disagree."
toolchain=$(awk -F'"' '/^    toolchain:/ {print $2}' package.blood)
[[ $(blood --version) == "blood $toolchain "* ]] || fail "Expected Blood $toolchain."
profile=${NOTARY_PROFILE:-Vein}
identity=$(security find-identity -v -p codesigning | awk '/Developer ID Application:/ {print $2}')
[[ "$identity" =~ ^[[:xdigit:]]{40}$ ]] || fail "Expected one valid Developer ID Application identity."
xcrun notarytool history --keychain-profile "$profile" >/dev/null 2>&1 || fail "Check the local notarytool profile."
out="$root/dist/v$version-$commit"
[[ ! -e "$out" ]] || fail "Release directory already exists."
mkdir -p "$root/dist"
stage=$(mktemp -d "$root/dist/.release.XXXXXXXX")
trap 'rm -rf "$stage"' EXIT
mkdir "$stage/source" "$stage/artifacts"
git archive "$commit" | tar -x -C "$stage/source"
cd "$stage/source"
blood pkg fetch
make check SIGN=-
app=dist/Vein.app
codesign --force --options runtime --timestamp --sign "$identity" "$app"
bash scripts/check-signed-app.sh "$app" tests/budgets.conf
bash scripts/smoke.sh "$app"
ditto -c -k --norsrc --noextattr --keepParent "$app" "$stage/submit.zip"
xcrun notarytool submit "$stage/submit.zip" --keychain-profile "$profile" --wait \
    --output-format json > "$stage/notary.json"
[[ $(plutil -extract status raw "$stage/notary.json") == Accepted ]] || fail "Apple did not accept the submission. Check notarytool history."
xcrun stapler staple "$app"
zip="$stage/artifacts/Vein-macOS.zip"
ditto -c -k --norsrc --noextattr --keepParent "$app" "$zip"
(cd "$stage/artifacts" && shasum -a 256 Vein-macOS.zip > Vein-macOS.zip.sha256)
bash scripts/verify-download.sh "$zip" "$(cut -d ' ' -f1 "$zip.sha256")"
mv "$stage/artifacts" "$out"
echo "Verified v$version at $commit in $out"
cat "$out/Vein-macOS.zip.sha256"
