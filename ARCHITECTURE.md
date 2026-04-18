# Architecture: LILA BLACK Player Journey Visualizer

## What I Built and Why

**Stack: Vanilla HTML/CSS/JS + Python preprocessing + Netlify static hosting**

No framework. No build step. No backend. The entire tool is a single `index.html` that loads a pre-processed `game_data.json` and renders to a `<canvas>`.

**Why this stack:**
- Level Designers are not engineers — a tool with zero install friction (just open a URL) is worth more than a technically impressive one
- Static hosting means no server costs, no uptime concerns, instant global CDN delivery
- Canvas rendering handles 89K events smoothly without React reconciliation overhead
- Python preprocessing converts raw parquet → compact JSON once, so the browser never touches a parquet file

**Why not React/Streamlit/etc:**
- Streamlit would require a running Python server (hosting complexity, cold starts)
- React adds bundle overhead for what is fundamentally a canvas drawing loop
- Plain JS ships faster and has zero dependency rot

---

## Data Flow

```
parquet files (1,243 files, ~7MB)
        │
        ▼
  Python preprocessor (preprocess.py)
        │  • reads all files with pyarrow
        │  • decodes event bytes → strings
        │  • corrects timestamp units (README says ms, actually seconds)
        │  • maps world coords (x,z) → pixel coords (px,py) per map config
        │  • normalizes ts_rel per match (seconds from match start)
        │  • encodes event types as integers (0–7)
        │  • computes per-match summary stats
        │  • serializes to compact JSON (arrays, not objects)
        ▼
  game_data.json (2.1MB)
  {
    matches: [ {id, map, day, duration, kills, ...} ],  // match index
    events:  { match_id: { e: [[pid,px,py,ts,ec],...], is_bot: {...} } }
  }
        │
        ▼
  index.html (browser)
        │  • fetches game_data.json on load
        │  • renders match list in sidebar
        │  • on match select: draws map image, player paths, event markers
        │  • requestAnimationFrame loop for playback
        │  • canvas heatmap rendered to offscreen canvas, cached until invalidated
```

---

## Coordinate Mapping

This was the trickiest part. The README documents the formula:

```
u = (x - origin_x) / scale
v = (z - origin_z) / scale
pixel_x = u * 1024
pixel_y = (1 - v) * 1024   ← Y-axis flip (image origin top-left)
```

Map configs per the README:

| Map | Scale | Origin X | Origin Z |
|-----|-------|----------|----------|
| AmbroseValley | 900 | -370 | -473 |
| GrandRift | 581 | -290 | -290 |
| Lockdown | 1000 | -500 | -500 |

**Note:** `y` in the data is elevation (3D height), not a map coordinate. Only `x` and `z` are used for 2D plotting.

**Verification:** After applying the formula, 100% of all 89,104 events fell within the 0–1024 pixel range with no clipping, confirming the config is correct.

**Canvas scaling:** The 1024×1024 pixel space is then scaled uniformly to fit the browser viewport, preserving aspect ratio with centered offset:
```
scale = min(canvasW, canvasH) / 1024
offsetX = (canvasW - 1024 * scale) / 2
offsetY = (canvasH - 1024 * scale) / 2
```

---

## Assumptions Made

| Observation | Assumption | Rationale |
|-------------|-----------|-----------|
| README says `ts` is stored as milliseconds | `ts` is actually **seconds** (unix timestamp) | A match with `ts` range of 337ms would be absurd. Treating as seconds gives 5.6 min matches, which is consistent with extraction shooter design. Verified: `1770694102` seconds from epoch = Feb 10, 2026 ✓ |
| Some matches have 0 bots in the index | Single-player or incomplete match data | Treated normally — these are valid player sessions |
| February 14 is a partial day | Data is valid but under-represents that day | No special handling needed; day filter lets users exclude it |
| `match_id` has `.nakama-0` suffix | Server instance ID, not part of the logical match ID | Strip suffix when grouping matches |
| Bot `user_id` values are short numerics | Per README: numeric = bot, UUID = human | Validated against event types (`BotPosition` always appears in numeric-uid files) |

---

## Major Tradeoffs

| Decision | Chose | Considered | Why |
|----------|-------|-----------|-----|
| Rendering | Canvas 2D | WebGL, SVG, deck.gl | Canvas is simpler, sufficient for 89K points; WebGL overkill for this data size |
| Data format | Pre-processed JSON | Load parquet in browser (via DuckDB-wasm) | Browser parquet adds 4MB+ WASM payload and parsing latency; JSON loads in ~300ms |
| Hosting | Static (Netlify/GitHub Pages) | Streamlit, FastAPI | No server = no ops burden; tool works forever without maintenance |
| Heatmap rendering | CPU canvas radial gradients | GPU-accelerated kernel density | Sufficient quality; renders in <200ms per map; no WebGL dependency |
| State management | Plain JS object | React/Zustand | No virtual DOM needed for a canvas app; direct mutation + re-render is faster |
| Map images | External files (not base64 embedded) | Embed in HTML | Keeps HTML small; browser caches images separately; total maps = 24MB |
| Timeline | Seconds-based scrubbing | Frame-based | More intuitive for designers who think in "minutes into the match" |
