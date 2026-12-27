cask "allie" do
  version "1.11"

  on_arm do
    sha256 "1a5763cfe077a104b74257593a26aab5339609c10c8008ca29bbc3c250bf32f8"

    url "https://github.com/trffffffy/Allie/releases/download/v#{version}/Allie-#{version}-AppleSilicon.dmg"
  end
  on_intel do
    sha256 "4c6733819b2b4f5616d9bb9391fa7c5644f0157a0eb68226887496380f9f9793"

    url "https://github.com/trffffffy/Allie/releases/download/v#{version}/Allie-#{version}-intel.dmg"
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
