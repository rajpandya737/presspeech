# Presspeech Local

This Mac uses `~/Applications/Presspeech Local.app`. Its preferences live in
`com.rajpandya.presspeech`. Its private diagnostic log is
`~/Library/Logs/PresspeechLocal.log`. The app has no automatic update check.
The starting point was upstream commit `3f3c00fc3ac4541f4068246dd00dddb3cde09113`.

## Microphone behavior

Launch loads the model. Wake restores the shortcut. A device change discards
the old input graph, deferring that work during an active dictation.
Only a dictation request starts capture. Consecutive requests can reuse a
running engine during the usual idle grace period. A failed start leaves
the shortcut enabled and the next request builds a fresh graph.

## Build from source on Apple Silicon

Run `./build-local.command` in this checkout. It uses SwiftPM with the pinned
dependencies in `swift/Package.resolved`, packages the menu icons and
microphone entitlements, signs locally, and verifies the app. It refuses to
overwrite an installed copy. To force a clean build first, use
`swift package --package-path swift clean`. Keep the installed app until the
replacement has passed the tests. Replacing an ad hoc signed executable may
require granting permissions again in System Settings.

The upstream shipping and development scripts package the upstream identity.
Use the local command above for this version.

## Verification

```sh
python3 scripts/test-local.py
swift build --package-path swift -c debug -j 2 --disable-index-store --disable-automatic-resolution
swift/.build/debug/Presspeech --self-test all
```

For the hardware check, dictate into a text field, allow the Mac to sleep,
then wake it. The keyboard listener should return without starting the mic.
Dictate again. Run `python3 ../summarize.py` to compare shortcut restorations,
engine starts without a request, and wakes followed by a nonempty transcript.
The local observer stores event names and numeric diagnostics without speech
or transcript text. Its files are in `~/Library/Logs/PresspeechWake/Local/`.
