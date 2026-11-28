#!/bin/sh
# Installs Clawd Cat for the current user only (no sudo):
#   ~/.local/bin/ClawdCat, app menu entry and icon.
set -e
here="$(cd "$(dirname "$0")" && pwd)"
bin="$HOME/.local/bin"
apps="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
icons="${XDG_DATA_HOME:-$HOME/.local/share}/icons/hicolor/512x512/apps"
mkdir -p "$bin" "$apps" "$icons"
cp "$here/ClawdCat" "$bin/ClawdCat"
chmod +x "$bin/ClawdCat"
cp "$here/icon.png" "$icons/clawdcat.png"
sed "s|^Exec=.*|Exec=\"$bin/ClawdCat\"|" "$here/clawdcat.desktop" > "$apps/clawdcat.desktop"
echo "Clawd Cat installed. Start it from the app menu or run: $bin/ClawdCat"
