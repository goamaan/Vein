#!/bin/bash
# Blood's lint CLI checks the language. Check repository rules here as well.
set -euo pipefail
export LC_ALL=C
fail() { echo "$*" >&2; exit 1; }
pin=$(awk -F'"' '/^    toolchain:/ { print $2 }' package.blood)
[[ "$pin" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ && $(blood --version) == "blood $pin "* ]] || fail "Use the exact Blood version in package.blood."
grep -Fq 'uses: ./.github/actions/blood' .github/workflows/ci.yml || fail "CI must use the pinned Blood setup."
grep -Fq "archive=blood-$pin-macos-arm64.tar.gz" .github/actions/blood/action.yml || fail "CI must install Blood $pin."
grep -Fq "refs/tags/v$pin\"" package.lock || fail "Refresh package.lock for Blood $pin."
manifest=$(mktemp)
trap 'rm -f "$manifest"' EXIT
# A release builds an archive of tracked files in a directory without .git.
if [[ -e .git ]]; then
    git ls-files -z > "$manifest"
else
    find . \( -name dist -o -name .blood \) -prune -o -type f -print0 > "$manifest"
fi
secret='-----BEGIN ([A-Z0-9 ]+ )?PRIVATE KEY-----|gh[pousr]_[[:alnum:]]{36,}|github_pat_[[:alnum:]_]{40,}|AKIA[0-9A-Z]{16}|sk-(proj-)?[[:alnum:]_-]{32,}'
network='std\.(net|dns|tcp|udp|http|tls)|https?://|"(socket|connect|getaddrinfo|NSURLSession|Network|CFNetwork|curl|wget|[^"]*/(curl|wget))"|name: "(http|tls|websocket)"'
while IFS= read -r -d '' file; do
    file=${file#./}
    case "/$file" in
        */dist/*|*/.blood/*|*.app/*|*.o|*.dylib|*.exe|*.dmg|*.zip|*/vein) fail "Build product in Git: $file" ;;
        */.env|*/.env.*|*.p8|*.p12|*.key|*.pem|*.mobileprovision) fail "Credential file in Git: $file" ;;
    esac
    case "$file" in
        src/*.blood|tests/*.blood|tests/*.vein|tests/*.conf|tests/*.md) ;;
        src/*|tests/*) fail "Application and test code must be Blood: $file" ;;
    esac
    [[ -f "$file" && ! -L "$file" ]] || fail "Missing file or symlink: $file"
    if grep -aEq -e "$secret" -- "$file"; then fail "Possible credential in $file"; else [[ $? == 1 ]] || exit 1; fi
    case "$file" in
        src/*.blood|package.blood)
            if grep -Eq "$network" -- "$file"; then fail "Network reference in $file"; else [[ $? == 1 ]] || exit 1; fi ;;
    esac
    case "$file" in
        src/*_tests.blood|tests/*.blood)
            if grep -Eq '\.sleep\(' -- "$file"; then fail "Tests must use manual time: $file"; else [[ $? == 1 ]] || exit 1; fi ;;
    esac
done < "$manifest"
