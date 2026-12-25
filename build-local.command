#!/bin/zsh
set -eu
cd "${0:A:h}"
python3 scripts/test-local.py
swift build --package-path swift -c release -j 2 --disable-index-store --disable-automatic-resolution -Xswiftc -no-whole-module-optimization -Xswiftc -driver-batch-count -Xswiftc 28
zsh scripts/package-local.zsh
