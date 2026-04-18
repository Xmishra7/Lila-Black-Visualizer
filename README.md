# LILA BLACK — Player Journey Visualizer

A browser-based tool for Level Designers to explore player behavior across LILA BLACK's three maps using 5 days of production telemetry data.

## Live Demo

> Deploy URL goes here after Netlify/Vercel deployment

---

## Features

- **Player path visualization** — human and bot movement trails rendered on accurate minimaps
- **Event markers** — kills (★), deaths (✕), loot (□), storm deaths (◆) as distinct symbols
- **Heatmap overlays** — traffic, kill zones, death zones, loot density, storm death clusters
- **Timeline playback** — scrub or play through a match at 1×, 5×, or 20× speed
- **Layer toggles** — show/hide paths, kills, deaths, loot, storm, bots independently
- **Filters** — filter match list by map, date, or player type
- **Match browser** — sidebar list of all 796 matches with key stats

---

## Tech Stack

| Layer | Choice | Reason |
|-------|--------|--------|
| Frontend | Vanilla HTML/CSS/JS | No build step, zero dependencies, works offline |
| Rendering | Canvas 2D API | Handles 89K events smoothly without a framework |
| Data format | Pre-processed JSON | Parquet → JSON at build time; browser gets clean data |
| Preprocessing | Python + pyarrow + pandas | Standard data stack; runs once |
| Hosting | Static (Netlify / GitHub Pages) | No server required, free, instant CDN |

---

## Setup

### Prerequisites
- Python 3.9+
- Node.js not required

### Install Python deps
```bash
pip install pyarrow pandas
```

### Preprocess the data
```bash
python preprocess.py --input player_data/ --output lila-viz/data/game_data.json
```

This reads all parquet files, applies coordinate mapping, and outputs `game_data.json`.

### Run locally
```bash
cd lila-viz
python -m http.server 8080
# Open http://localhost:8080
```

> **Note:** Must be served over HTTP (not opened as a local file) because `fetch()` is used to load `data/game_data.json`.

### Deploy

**Netlify Drop (fastest):**
1. Go to [netlify.com/drop](https://netlify.com/drop)
2. Drag the `lila-viz/` folder onto the page
3. Done — you get a shareable URL instantly

**Vercel:**
```bash
npm i -g vercel
cd lila-viz
vercel
```

**GitHub Pages:**
Push `lila-viz/` contents to a `gh-pages` branch and enable Pages in repo settings.

---

## Project Structure

```
lila-viz/
├── index.html          # Entire frontend (single file)
├── data/
│   └── game_data.json  # Pre-processed event data (2.1MB)
├── maps/
│   ├── AmbroseValley.png
│   ├── GrandRift.png
│   └── Lockdown.jpg
├── ARCHITECTURE.md     # System design + coordinate mapping explanation
├── INSIGHTS.md         # Three data-backed insights for level designers
└── README.md           # This file

preprocess.py           # Data pipeline script (run once)
```

---

## Data Notes

- **Timestamp fix:** The README documents `ts` as milliseconds, but the actual values are unix timestamps in **seconds**. Treating as seconds gives match durations of 5–15 minutes, which is correct. Treating as milliseconds gives 0.3-second matches.
- **Coordinate mapping:** Uses the formula from the README — `(x - origin) / scale → UV → pixel`, with Y-axis flipped for image coordinates. All 89,104 events fall within 0–1024 bounds after mapping.
- **Bot detection:** `user_id` is a UUID for humans, a short numeric string for bots. Validated against event types.

---

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `Space` | Play / Pause |
| `→` | Skip forward 10 seconds |
| `←` | Skip back 10 seconds |

---

## Environment Variables

None required. This is a fully static tool.
