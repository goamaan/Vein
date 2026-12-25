# Releasing Vein

Use the reviewed main commit on an Apple Silicon Mac with Xcode, the pinned Blood toolchain, one Developer ID Application identity, and a local notarytool profile named `Vein` (or set `NOTARY_PROFILE`). Use `xcrun notarytool store-credentials Vein` interactively. Keep signing local. Never put account details in a script, shell history, CI or the repository.

1. Confirm the release council and CI have passed. Check the marketing version in both manifests and increment the bundle build number for each new release.
2. From the clean checkout run `make release`. The directory under `dist` identifies the exact tag and commit. Keep its printed SHA-256 for comparison. Only the final ZIP and its checksum go on GitHub.
3. Stage a draft release for that commit, tagged with the printed version including the v prefix. Download both assets into an empty directory. Check the checksum file against the local copy. From the same checkout run `bash scripts/verify-download.sh /path/to/Vein-macOS.zip EXPECTED_SHA256` using the trusted local digest. This preserves quarantine or adds it to a temporary copy for command-line downloads. It validates the ticket, Gatekeeper assessment, signature and version, then runs the downloaded executable with a temporary home and a synthetic folder.
4. On a clean macOS 15 test account, download in Safari, extract, move to Applications and open from Finder. Expect the normal downloaded-app confirmation, never an unidentified-developer or damaged-app warning. Verify access prompts using synthetic Desktop, Documents and Downloads files. Check Show in Finder, Open in Terminal and Option-Space Quick Look. Do not use the owner's installed copy.
5. Send the commit, version, checksum and verification results to the lead. Publish only after approval for those exact bytes. Recheck the public download and update the README link.

Suggested first release notes

> Vein for Apple Silicon Macs running macOS 15 or later. Download Vein-macOS.zip, open it, then drag Vein to Applications. The app is Developer ID signed and notarized by Apple.
