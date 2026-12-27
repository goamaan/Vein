#!/bin/bash
# Build a separate Blood entry point against an exact copy of the application.
# Keep the driver, instrumentation and fixtures out of the shipped executable.
set -euo pipefail
name=$1
shift
if [[ $# -eq 0 ]]; then set -- --dev; fi
[[ "$name" == replay || "$name" == budgets || "$name" == host ]] || exit 1
mkdir -p "dist/$name/.blood"
dir=$(cd "dist/$name" && pwd -P)
[[ "$dir" == "$(pwd -P)/dist/$name" ]] || exit 1
rm -rf "$dir/src"
mkdir "$dir/src"
cp package.blood package.lock "$dir/"
# The language suite owns unit tests. Native drivers need only application sources.
sources=()
for src in src/*.blood; do
    [[ "$src" == *_tests.blood ]] || sources+=("$src")
done
cp "${sources[@]}" "tests/$name.blood" "$dir/src/"
if [[ "$name" == replay ]]; then cp tests/dump.blood "$dir/src/"; fi
for pkg in .blood/pkgs/*; do
    mkdir -p "$dir/.blood/pkgs"
    if [[ ! -d "$dir/$pkg" ]]; then cp -R "$pkg" "$dir/.blood/pkgs/"; fi
done
cd "$dir"
# Blood requires the process entry point to be named main to provide native services.
sed -i '' '/^pub fn main()/,$d' src/main.blood
if [[ "$name" == host ]]; then
    # Permit test-only AppKit dispatch on the disposable host, never in the app.
    selectors='"initWithFrame:", "setShellHandle:", "rightMouseDown:", "rightMouseUp:", "draggingExited:", "draggingEntered:", "performDragOperation:", "draggingSession:sourceOperationMaskForDraggingContext:", "draggingSession:endedAtPoint:operation:", "mouseEventWithType:location:modifierFlags:timestamp:windowNumber:context:eventNumber:clickCount:pressure:"'
    sed -i '' "s/symbols: \[/symbols: [$selectors,/" package.blood
fi
blood build "$@" -o run
