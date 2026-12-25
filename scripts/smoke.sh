#!/bin/bash
# Launch only this bundle, even if another Vein is installed or running.
set -euo pipefail
home=$(mktemp -d)
trap 'rm -rf "$home"' EXIT
home=$(cd "$home" && pwd -P)
mkdir "$home/Sample" "$home/.Trash"
printf 'Welcome to Vein\n' > "$home/Sample/Welcome.txt"
HOME="$home" CFFIXED_USER_HOME="$home" /usr/bin/perl -e 'alarm 45; exec @ARGV or die $!' \
    "$1/Contents/MacOS/Vein" "$home/Sample" --smoke-test --headless-render "$home/frame.png" --frames 2
test -s "$home/frame.png"
