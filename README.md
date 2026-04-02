# SC Mining Scanner

A scan-signal based mining tool for Star Citizen. Identifies minerals and rock types from scan signal values.

---

## Features

- Mineral name, rarity and size detection from signal value
- Companion mineral panel: asteroid type and co-occurring minerals
- Auto-scan: OCR reads a selected screen region automatically
- Always on top mode — stays above the game window
- UEX API support (optional token for live price data)

---

## Installation

### Linux

```bash
git clone ...
cd SCMining
python -m venv .venv
.venv/bin/pip install -r requirements.txt
```

**Wayland (KDE):** requires `spectacle`.

```bash
sudo pacman -S spectacle   # or equivalent for your distro
```

### Windows

```bash
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
```

Also install the **Tesseract** binary:
- Download from https://github.com/UB-Mannheim/tesseract/wiki
- Install to the default path (`C:\Program Files\Tesseract-OCR\`) for auto-detection

---

## Running

```bash
# Linux
.venv/bin/python main.py

# Windows
.venv\Scripts\python main.py
```

---

## Auto-Scan Usage

1. Click **SELECT REGION** and draw a box around the scan signal number in-game
2. Click **AUTO: ON** to start
3. Results update automatically as signals are read

---

## Data File

`star_citizen_mining_rocks.txt` — mineral signal values.

Format:
```
MineralName   Rarity    sig1   sig2   sig3 ...
Ouratite      Epic      3370   6740   10110  ...
```

---

## Dependencies

| Package | Purpose |
|---------|---------|
| `requests` | UEX price API |
| `mss` | Fast screen capture (Windows / X11) |
| `opencv-python` | Image processing |
| `pytesseract` | OCR |
| `Pillow` | Image loading |

---

## Disclaimer

For personal use. Star Citizen is a trademark of Cloud Imperium Games.
