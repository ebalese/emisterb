#!/usr/bin/env bash
# Installs what the reels skill needs (macOS + Homebrew). Safe to re-run.
set -euo pipefail

for pkg in ffmpeg-full whisper-cpp; do
  brew list --formula "$pkg" >/dev/null 2>&1 || brew install "$pkg"
done
[[ -x /Applications/Blender.app/Contents/MacOS/Blender ]] || brew install --cask blender

# Downloads to a .part file first, so an interrupted run leaves nothing broken behind.
fetch() {
  [[ -f "$2" ]] && return
  mkdir -p "$(dirname "$2")"
  curl -fL --retry 3 -o "$2.part" "$1"
  mv "$2.part" "$2"
}
fetch https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3-turbo.bin \
  "$HOME/.cache/whisper-cpp/ggml-large-v3-turbo.bin"
# Space Grotesk, the brand's heading font (SIL Open Font License).
fetch "https://raw.githubusercontent.com/google/fonts/main/ofl/spacegrotesk/SpaceGrotesk%5Bwght%5D.ttf" \
  "$HOME/.cache/reels-fonts/SpaceGrotesk.ttf"
# "Piano Reflections" by Ahjay Stelino (Mixkit Stock Music Free License). Kept outside Git:
# the licence is for use in videos, not for passing the file on.
fetch https://assets.mixkit.co/music/22/22.mp3 "$HOME/.cache/reels/piano.mp3"

venv="$HOME/.cache/reels/venv"
[[ -x "$venv/bin/python" ]] || python3 -m venv "$venv"
"$venv/bin/python" -c "import PIL" 2>/dev/null || "$venv/bin/pip" -q install pillow
echo "Ready."
