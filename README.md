# Clawd Cat 1.0 (beta)

A tiny pixel cat that lives on your desktop and shows what **Claude Code** is doing.
Windows, macOS and Linux.

> **Unofficial fan project.** Not made, endorsed or supported by Anthropic. "Claude" and "Clawd" belong to Anthropic.

## Features
- sleeps when Claude is idle, types on a laptop while Claude works
- a kitten appears for every running subagent
- says **Done!** and meows when a task longer than 20 seconds finishes
- click to pet it, drag to move it
- pixel menu: right-click the cat (volume, meow style, start at login)
- tray icon: show / hide the cat, settings, quit
- finds Claude Code by itself, nothing to set up

## Download
Take the archive for your system from the **Releases** page.

| System | File |
|---|---|
| Windows 10/11 | `ClawdCat-windows-x64.zip` |
| macOS, Apple Silicon (M1 and newer) | `ClawdCat-macos-arm64.zip` |
| macOS, Intel | `ClawdCat-macos-x64.zip` |
| Linux x64 | `ClawdCat-linux-x64.tar.gz` |

### Windows
Unzip and run `ClawdCat.exe`. The tray icon may be hidden under the `^` arrow on the taskbar.
The program is not code-signed, so SmartScreen may say "Windows protected your PC": click **More info → Run anyway**.

### macOS
Unzip and move **Clawd Cat** to Applications. The app is not signed by Apple, so the first launch is blocked:
open it once, then go to **System Settings → Privacy & Security** and click **Open Anyway**.
The cat lives in the menu bar (no Dock icon).

### Linux
```sh
tar -xzf ClawdCat-linux-x64.tar.gz
cd ClawdCat
./install.sh        # optional: adds it to your app menu, no sudo
./ClawdCat
```
- **GNOME** has no tray by default: install the *AppIndicator and KStatusNotifierItem Support* extension, or just use the cat's right-click menu.
- **Wayland**: the window position is chosen by the system and is not remembered; "Always on top" may not work. On X11 everything works.
- Sounds need `paplay`, `pw-play` or `aplay` (normally already installed).

## What works
| Where you use Claude | Works? |
|---|---|
| Claude Code in the desktop app or terminal on Windows | yes (Windows tested) |
| Claude Code in a terminal on macOS / Linux | should work, **not tested yet** |
| Regular chat (desktop app or claude.ai) | no |
| Claude Code on the web / in the cloud | no |
| Claude Code inside WSL, cat on Windows | no |

It relies on internal files of Claude Code, so a Claude Code update may break the status. Reports from macOS and Linux users are very welcome.

## Privacy
Clawd Cat only reads files in your `~/.claude` folder (or `CLAUDE_CONFIG_DIR`): which sessions are running, whether they are busy, and the end of subagent logs to see if they have finished. It has no network code, sends nothing anywhere, and does not change any Claude settings.

Its own settings are stored in:
- Windows: `%APPDATA%\ClawdCat`
- macOS: `~/Library/Application Support/ClawdCat`
- Linux: `~/.config/ClawdCat`

## Your own sounds
Menu → **My sounds**, put `meow.wav` and/or `purr.wav` (16-bit WAV) there and restart the cat.

## Uninstall
Turn off **Start at login** in the menu, quit the cat, delete the program and the settings folder above.

## Credits
Default meow: "Meow of a Siamese cat" by freemaster2, CC0, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Meow_of_a_Siamese_cat_-_freemaster2.wav).
Built with [Qt for Python (PySide6)](https://doc.qt.io/qtforpython/), LGPL.

## Build from source
```sh
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt pillow
pyinstaller --noconfirm clawdcat.spec
```
GitHub Actions builds all four archives automatically (`.github/workflows/build.yml`).
Self-test without a screen: `ClawdCat --selftest report.txt`.
