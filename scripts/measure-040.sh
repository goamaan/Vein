#!/bin/bash
set -euo pipefail
echo "TOOLCHAIN"
sw_vers
xcode-select -p
xcodebuild -version
xcrun --show-sdk-version
xcrun --find ld
xcrun ld -v 2>&1
xcrun clang --version
blood --version
shasum -a 256 "$(command -v blood)" | cut -d ' ' -f1
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
for sha in caf6791b48c9390331c3a560a072462581007128 f1089fedd4d94dfd10b697db975e0be15ed36138 1b4f9c346fdb18a8f4ab666aa8f697792d744d19; do
    echo "MEASURE $sha"
    mkdir "$work/$sha"
    git archive "$sha" | tar -xf - -C "$work/$sha"
    (
        cd "$work/$sha"
        blood pkg fetch
        result=0
        make app SIGN=- || result=$?
        bin=dist/Vein.app/Contents/MacOS/Vein
        codesign -d --verbose=4 dist/Vein.app 2>&1 | grep -E '^(CodeDirectory |Page size=|Hash type=|Hash choices=|Signature=)'
        size -m "$bin"
        xcrun vtool -show-build "$bin"
        otool -l "$bin" >loads.txt
        python3 - "$bin" <<'PY'
import os, re, sys
loads = open("loads.txt").read().split("Load command ")[1:]
def field(chunk, name):
    return re.search(r"^\s*" + name + r"\s+(\S+)", chunk, re.M)[1]
for cmd in loads:
    if "cmd LC_CODE_SIGNATURE" in cmd:
        print("SIGNATURE",field(cmd,"datasize"))
    if "cmd LC_SEGMENT_64" not in cmd:
        continue
    segment, *sections = cmd.split("Section\n")
    name = field(segment,"segname")
    start = int(field(segment,"vmaddr"),0)
    length = int(field(segment,"filesize"),0)
    print("SEGMENT",name,length)
    end = 0
    for sec in sections:
        addr = int(field(sec,"addr"),0)
        size = int(field(sec,"size"),0)
        print("SECTION",name,field(sec,"sectname"),size)
        end = max(end,addr-start+size)
    if name=="__TEXT":
        print("TEXT_END",end)
        print("TEXT_SLACK",length-end)
        print("PAGE_CUT",end-(length-16384))
print("BINARY",os.stat(sys.argv[1]).st_size)
PY
        bash scripts/check-signed-app.sh dist/Vein.app tests/budgets.conf
        exit "$result"
    )
done
