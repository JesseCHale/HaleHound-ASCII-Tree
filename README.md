```text
 ██░ ██  ▄▄▄       ██▓    ▓█████  ██░ ██  ▒█████   █    ██  ███▄    █ ▓█████▄
▓██░ ██▒▒████▄    ▓██▒    ▓█   ▀ ▓██░ ██▒▒██▒  ██▒ ██  ▓██▒ ██ ▀█   █ ▒██▀ ██▌
▒██▀▀██░▒██  ▀█▄  ▒██░    ▒███   ▒██▀▀██░▒██░  ██▒▓██  ▒██░▓██  ▀█ ██▒░██   █▌
░▓█ ░██ ░██▄▄▄▄██ ▒██░    ▒▓█  ▄ ░▓█ ░██ ▒██   ██░▓▓█  ░██░▓██▒  ▐▌██▒░▓█▄   ▌
░▓█▒░██▓ ▓█   ▓██▒░██████▒░▒████▒░▓█▒░██▓░ ████▓▒░▒▒█████▓ ▒██░   ▓██░░▒████▓
 ▒ ░░▒░▒ ▒▒   ▓▒█░░ ▒░▓  ░░░ ▒░ ░ ▒ ░░▒░▒░ ▒░▒░▒░ ░▒▓▒ ▒ ▒ ░ ▒░   ▒ ▒  ▒▒▓  ▒
 ▒ ░▒░ ░  ▒   ▒▒ ░░ ░ ▒  ░ ░ ░  ░ ▒ ░▒░ ░  ░ ▒ ▒░ ░░▒░ ░ ░ ░ ░░   ░ ▒░ ░ ▒  ▒
 ░  ░░ ░  ░   ▒     ░ ░      ░    ░  ░░ ░░ ░ ░ ▒   ░░░ ░ ░    ░   ░ ░  ░ ░  ░
 ░  ░  ░      ░  ░    ░  ░   ░  ░ ░  ░  ░    ░ ░     ░              ░    ░
```

# HaleHound™ — 3D ASCII Christmas Tree

**By [JesseCHale](https://github.com/JesseCHale) | [HaleHound.com](https://halehound.com)**

Interactive 3D rotating ASCII Norway Spruce — runs either as a **zero-dependency terminal screensaver** (`tree.py`) or as a **standalone 60 FPS fullscreen browser / desktop screensaver** (`index.html`).

![HaleHound™ 3D ASCII Christmas Tree Preview](preview.gif)

Live demo: **https://jessechale.github.io/HaleHound-ASCII-Tree/**

---

## Option 1: Terminal Screensaver (macOS / Linux / Windows)

Pure Python 3 with 24-bit ANSI truecolor. No `pip install` needed.

```bash
git clone https://github.com/JesseCHale/HaleHound-ASCII-Tree.git
cd HaleHound-ASCII-Tree
python3 tree.py
```

Or run directly without cloning:

```bash
# macOS / Linux
curl -sL https://raw.githubusercontent.com/JesseCHale/HaleHound-ASCII-Tree/main/tree.py | python3
```

```powershell
# Windows (PowerShell / Windows Terminal)
irm https://raw.githubusercontent.com/JesseCHale/HaleHound-ASCII-Tree/main/tree.py | python
```

### Terminal Options & Keys
- `--fps 30` — target frame rate
- `--speed 1.0` — rotation speed multiplier
- `--no-snow` — turn off falling snow
- `--no-banner` — hide the top `HALEHOUND` header
- `Space` — trigger a light wave sweeping up the tree
- `r` — replay the bottom-up build animation
- `q` or `Ctrl+C` — exit cleanly

---

## Option 2: Fullscreen Browser / Desktop Screensaver

1. Download or clone this repo and double-click `index.html` (works completely offline, single self-contained file), or open the live GitHub Pages URL above.
2. Press `F` (or `F11`) for fullscreen.
3. Drag anywhere on the tree to spin it, or click it to pulse a light wave up the branches.

### Use as a Lock-Screen Screensaver
- **macOS:** Install [WebViewScreenSaver](https://github.com/liquidx/webviewscreensaver), open **System Settings -> Screen Saver -> WebViewScreenSaver -> Options**, and point it to either `https://jessechale.github.io/HaleHound-ASCII-Tree/` or your local `file:///path/to/index.html`.
- **Windows:** Install [Lively Wallpaper](https://www.rocksdanister.com/lively/) or [WebPageScreensaver](https://github.com/cwc/web-page-screensaver) and add `index.html` or the GitHub Pages URL.

---

## License & Trademark

- **Source Code:** Released under the **[MIT License](LICENSE)** — Copyright (c) 2026 Jesse C. Hale.
- **Trademark Notice:** See **[TRADEMARK.md](TRADEMARK.md)** — **HaleHound™** and the HaleHound name, wordmark, ASCII branding, and [HaleHound.com](https://halehound.com) are trademarks of Jesse C. Hale. The MIT License applies to the source code only and does **not** grant permission to use the **HaleHound™** trademark, logo, or branding to market, endorse, or sell derivative or competing products without prior written permission.
