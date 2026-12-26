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
# Keep filenames as arguments, including whitespace and literal dashes. Bound
# each argument list and print only filenames, never matching file contents.
reject() {
    local reason=$1 pattern=$2 start matches
    shift 2
    for ((start=1; start <= $#; start+=64)); do
        if matches=$(grep -aEl -e "$pattern" -- "${@:start:64}"); then
            fail "$reason: $matches"
        else
            [[ $? == 1 ]] || fail "Could not check files for $reason"
        fi
    done
}
files=()
sources=()
tests=()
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
    files+=("./$file")
    case "$file" in
        src/*.blood|package.blood) sources+=("./$file") ;;
    esac
    case "$file" in
        src/*_tests.blood|tests/*.blood) tests+=("./$file") ;;
    esac
done < "$manifest"
# Bash 3 with nounset treats an empty array as unset.
reject "Possible credential" "$secret" ${files[@]+"${files[@]}"}
reject "Network reference" "$network" ${sources[@]+"${sources[@]}"}
reject "Tests must use manual time" '\.sleep\(' ${tests[@]+"${tests[@]}"}
