# Homebrew Tap for Allie

[Allie](https://useallie.pages.dev/) is a native Dynamic Island utility and keyboard-first launcher for macOS. Source: [trffffffy/Allie](https://github.com/trffffffy/Allie).

## Requirements

macOS 15 (Sequoia) or later, on Apple Silicon or Intel. Homebrew picks the matching native DMG.

## Install

```bash
brew install --cask trffffffy/allie/allie
```

If you already copied `Allie.app` to `/Applications` by hand, add `--force` to replace it.

## Upgrade

```bash
brew update
brew upgrade --cask trffffffy/allie/allie
```

## Reinstall

```bash
brew reinstall --cask trffffffy/allie/allie
```

## Uninstall

```bash
brew uninstall --cask trffffffy/allie/allie
```

This quits Allie and removes the app. Your documents, preferences and databases are kept.

## Releases and checksums

- Only stable GitHub Releases are used, never drafts or prereleases.
- A scheduled workflow checks hourly, computes the SHA-256 of both DMGs, tests the cask on Apple Silicon and Intel runners, and commits only if the tests pass. A new release can take an hour or more to appear.
- DMGs replaced under an existing version are rejected until a maintainer approves them.
- Checksums confirm that your download matches the file published on GitHub. They do not prove who built it or that it is safe.

Each release tag must be `vX.Y` or `vX.Y.Z` and include `Allie-X.Y-AppleSilicon.dmg` and `Allie-X.Y-intel.dmg`.

## Gatekeeper

Allie is ad-hoc signed and **not notarized by Apple**. Homebrew cannot replace Developer ID signing or notarization, so macOS may block the first launch. If you trust the app, try to open it once, then go to **System Settings → Privacy & Security → Open Anyway**. This tap does not disable Gatekeeper or remove quarantine attributes.
