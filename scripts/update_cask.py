#!/usr/bin/env python3
"""Regenerate Casks/allie.rb from the latest stable Allie release."""
import hashlib
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

REPO = "trffffffy/Allie"
CASK = Path(__file__).resolve().parent.parent / "Casks" / "allie.rb"
# Any DMG name works if it says which processor it is for (case and - _ . ignored).
KEYWORDS = {
    "arm": ("silicon", "arm64", "aarch64"),
    "intel": ("intel", "x8664", "x64"),
}

TEMPLATE = '''cask "allie" do
  version "@VERSION@"

  on_arm do
    sha256 "@ARM_SHA@"

    url "https://github.com/trffffffy/Allie/releases/download/v#{version}/@ARM_NAME@"
  end
  on_intel do
    sha256 "@INTEL_SHA@"

    url "https://github.com/trffffffy/Allie/releases/download/v#{version}/@INTEL_NAME@"
  end

  name "Allie"
  desc "Dynamic Island utility and keyboard-first launcher"
  homepage "https://useallie.pages.dev/"

  livecheck do
    url :url
    strategy :github_latest
  end

  depends_on macos: :sequoia

  app "Allie.app"

  postflight_steps do
    run "/usr/bin/xattr",
        args:         ["-dr", "com.apple.quarantine", "{{appdir}}/Allie.app"],
        must_succeed: false
  end

  uninstall quit: "com.allie.app"

  caveats <<~EOS
    Allie is ad-hoc signed and not notarized by Apple. This cask removes the
    quarantine attribute from Allie.app after installing it, so Gatekeeper
    does not check the app on first launch.
  EOS
end
'''


def fail(message):
    sys.exit(f"error: {message}")


def latest_release():
    # This endpoint never returns drafts or prereleases.
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "homebrew-allie"}
    if token := os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(
        f"https://api.github.com/repos/{REPO}/releases/latest", headers=headers)
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def sha256_of(url):
    digest = hashlib.sha256()
    request = urllib.request.Request(url, headers={"User-Agent": "homebrew-allie"})
    with urllib.request.urlopen(request, timeout=120) as response:
        while chunk := response.read(1 << 20):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    release = latest_release()
    if release.get("draft") or release.get("prerelease"):
        fail("latest release is a draft or prerelease")
    match = re.fullmatch(r"v(\d+(?:\.\d+){1,2})", release["tag_name"])
    if not match:
        fail(f"unexpected tag {release['tag_name']!r} (expected vX.Y or vX.Y.Z)")
    version = match.group(1)

    dmgs = [a for a in release["assets"] if a["name"].lower().endswith(".dmg")]
    assets = {}
    for arch, words in KEYWORDS.items():
        found = [a for a in dmgs
                 if any(w in re.sub(r"[-_. ]", "", a["name"].lower()) for w in words)]
        if len(found) != 1:
            fail(f"release v{version} needs exactly one {arch} DMG, found "
                 f"{[a['name'] for a in found]}")
        if not re.fullmatch(r"[A-Za-z0-9._+-]+", found[0]["name"]):
            fail(f"unsafe asset name {found[0]['name']!r}")
        assets[arch] = found[0]

    old = CASK.read_text() if CASK.exists() else ""
    same_version = f'version "{version}"' in old
    published = [a.get("digest") or "" for a in assets.values()]
    if same_version and all(d and d.removeprefix("sha256:") in old for d in published) \
            and all(a["name"].replace(version, "#{version}") in old for a in assets.values()):
        print(f"Cask is already up to date ({version})")
        return

    values = {"VERSION": version}
    for arch, asset in assets.items():
        actual = sha256_of(asset["browser_download_url"])
        expected = asset.get("digest")
        if expected and expected != f"sha256:{actual}":
            fail(f"{asset['name']}: download does not match GitHub's digest")
        if same_version and actual not in old \
                and os.environ.get("ALLOW_ASSET_REPLACEMENT") != "true":
            fail(f"{asset['name']} was replaced under the same version. "
                 "Verify it, then run the workflow with allow_asset_replacement.")
        values[f"{arch.upper()}_SHA"] = actual
        values[f"{arch.upper()}_NAME"] = asset["name"].replace(version, "#{version}")

    cask = TEMPLATE
    for key, value in values.items():
        cask = cask.replace(f"@{key}@", value)
    CASK.parent.mkdir(exist_ok=True)
    CASK.write_text(cask)
    print(f"Cask written for {version}")


if __name__ == "__main__":
    main()
