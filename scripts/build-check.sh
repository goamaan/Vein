#!/bin/bash
# Build a separate Blood entry point against an exact copy of the application.
# Keep the driver, instrumentation and fixtures out of the shipped executable.
set -euo pipefail
name=$1
shift
if [[ $# -eq 0 ]]; then set -- --dev; fi
[[ "$name" == replay || "$name" == budgets ]] || exit 1
mkdir -p "dist/$name/.blood"
dir=$(cd "dist/$name" && pwd -P)
[[ "$dir" == "$(pwd -P)/dist/$name" ]] || exit 1
rm -rf "$dir/src"
mkdir "$dir/src"
cp package.blood package.lock "$dir/"
cp src/*.blood "tests/$name.blood" "$dir/src/"
if [[ "$name" == replay ]]; then cp tests/dump.blood "$dir/src/"; fi
for pkg in .blood/pkgs/*; do
    mkdir -p "$dir/.blood/pkgs"
    if [[ ! -d "$dir/$pkg" ]]; then cp -R "$pkg" "$dir/.blood/pkgs/"; fi
done
cd "$dir"
# Blood requires the process entry point to be named main to provide native services.
sed -i '' '/^pub fn main()/,$d' src/main.blood
blood build "$@" -o run
