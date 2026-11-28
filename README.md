<div align="center">

# 🐱 Clawd Cat

**A silly little pixel cat for your desktop. It naps while Claude Code naps.**

<img src="docs/gifs/0_all_in_one.gif" alt="Clawd Cat sleeping, typing, celebrating and being petted" width="540">

![Windows 10 and 11](https://img.shields.io/badge/Windows-10%20%7C%2011-da7757)
![Beta](https://img.shields.io/badge/status-beta-b85a44)
![Free](https://img.shields.io/badge/price-free-4a2a3a)

### [⬇️ Download for Windows](https://github.com/nullifiedmember/Clawd-Cat/releases/tag/v1.0.2)

</div>

> Not a serious dev tool. Just a cute, goofy thing to keep you company while Claude does its stuff. 🧡

## 🐾 Meet the cat

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/gifs/1_sleeping.gif" alt="Sleeping cat" width="270"><br>
      <b>😴 Nap time</b><br>Claude is idle, so the cat sleeps.
    </td>
    <td align="center" width="50%">
      <img src="docs/gifs/2_working_with_kittens.gif" alt="Cat typing on a laptop next to two kittens" width="270"><br>
      <b>💻 Hard at work</b><br>Claude is busy. Each running subagent brings a kitten.
    </td>
  </tr>
  <tr>
    <td align="center">
      <img src="docs/gifs/3_done.gif" alt="Happy cat saying Done" width="270"><br>
      <b>🎉 Done!</b><br>A task longer than 20 seconds is finished. Meow!
    </td>
    <td align="center">
      <img src="docs/gifs/4_petting.gif" alt="Petted cat with hearts" width="270"><br>
      <b>🥰 Pet me</b><br>Click the cat for a purr bubble and hearts.
    </td>
  </tr>
</table>

## 🚀 Quick start

1. Download `ClawdCat-windows-x64.zip` from the [release page](https://github.com/nullifiedmember/Clawd-Cat/releases/tag/v1.0.2).
2. Unzip it and run `ClawdCat.exe`.
3. That's it. The cat finds Claude Code by itself.

The app isn't code-signed, so SmartScreen may say "Windows protected your PC": click **More info → Run anyway**.

## 🎛️ Little pixel menu

<img src="docs/menu.png" alt="Pixel menu of Clawd Cat" align="right" width="200">

**Right-click** the cat to:

- turn cat sounds on or off and set the volume
- pick a meow: Normal, Kitten, Big cat, Double or Random
- keep the cat always on top
- start it at login
- add your own sounds

**Drag** the cat to move it anywhere. The tray icon can hide and show it. It may sit under the `^` arrow on the taskbar.

**Your own sounds:** open **My sounds**, put `meow.wav` and/or `purr.wav` (16-bit WAV) there and restart the cat. A purr sound is not included.

<br clear="right">

## ✅ Where it works

| Where you use Claude | Works? |
|---|---|
| Claude Code in the desktop app or terminal on Windows | ✅ |
| Regular chat (desktop app or claude.ai) | ❌ |
| Claude Code on the web or in the cloud | ❌ |
| Claude Code inside WSL, cat on Windows | ❌ |

It's a beta and relies on internal Claude Code files, so a Claude Code update may break the status.

## 🔒 Privacy

Clawd Cat only reads files in your `~/.claude` folder (or `CLAUDE_CONFIG_DIR`): which sessions are running, whether they are busy, and the end of subagent logs. It has no network code and doesn't change any Claude settings.

Its own settings live in `%APPDATA%\ClawdCat`.

## 🧹 Uninstall

Turn off **Start at login** in the menu, quit the cat, then delete the program and the settings folder.

## 🛠️ Build from source

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt pillow
pyinstaller --noconfirm clawdcat.spec
```

## 💛 Credits

- Default meow: "Meow of a Siamese cat" by freemaster2, CC0, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Meow_of_a_Siamese_cat_-_freemaster2.wav).
- Built with [Qt for Python (PySide6)](https://doc.qt.io/qtforpython/), LGPL.

> **Unofficial fan project.** Not made, endorsed or supported by Anthropic. "Claude" and "Clawd" belong to Anthropic.

<div align="center">

**Pet the cat for me 🧡**

</div>
