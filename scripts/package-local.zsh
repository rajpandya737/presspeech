#!/bin/zsh
set -eu
cd "${0:A:h:h}"
binary=swift/.build/release/Presspeech
if [[ ! -x "$binary" || swift/Sources/Presspeech/main.swift -nt "$binary" || swift/Package.resolved -nt "$binary" ]]; then
    echo "Build the current release with ./build-local.command first."
    exit 1
fi
parent="$HOME/Applications"
app="$parent/Presspeech Local.app"
mkdir -p "$parent"
if [[ -e "$app" ]]; then
    echo "App already installed. Quit it and move it out of Applications before replacing it."
    exit 1
fi
stage=$(mktemp -d "$parent/.presspeech.XXXXXXXX")
trap 'rmdir "$stage" 2>/dev/null || true' EXIT
dst="$stage/Presspeech Local.app"
mkdir -p "$dst/Contents/"{MacOS,Resources}
cp swift/.build/release/Presspeech "$dst/Contents/MacOS/PresspeechLocal"
cp swift/Info.plist "$dst/Contents/Info.plist"
cp swift/Resources/presspeech-menubar*.png icon/Presspeech.icns LICENSE "$dst/Contents/Resources/"
plutil -lint "$dst/Contents/Info.plist"
codesign --force --sign - --options runtime --entitlements entitlements.plist "$dst"
codesign --verify --strict --deep --verbose=2 "$dst"
mv "$dst" "$app"
echo "Installed $app"
