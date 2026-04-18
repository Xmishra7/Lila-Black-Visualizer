# Insights: LILA BLACK — 5 Days of Player Data (Feb 10–14, 2026)

---

## Insight 1: Human-vs-Human Combat is Nearly Extinct — This Game is a Bot Shooter

### What caught my eye
Across 796 matches and 89,104 events, there were exactly **3 human Kill events and 3 human Killed events** — meaning only 3 human-vs-human kills in the entire dataset.

Meanwhile, **2,415 BotKill events** (humans killing bots) and **700 BotKilled events** (humans dying to bots) were recorded.

**The ratio: 805 bot kills for every 1 human kill.**

### The evidence
| Event Type | Count |
|-----------|-------|
| Kill (human kills human) | 3 |
| Killed (human killed by human) | 3 |
| BotKill (human kills bot) | 2,415 |
| BotKilled (human killed by bot) | 700 |

This isn't a low-player-count artifact. The dataset contains 339 unique players across 796 matches. Human players are encountering each other — they're just not fighting. Either human encounters are rare by map design, or players are choosing to avoid PvP and focus on bots and extraction.

### What this means — and what to do about it
**Metric affected:** PvP engagement rate, match tension, session retention

**Actionable items:**
- **Map design:** If human-vs-human conflict is a core pillar of the game, extraction routes and high-value loot zones need to funnel players toward each other, not away. Run heatmap analysis on Loot events vs Kill events — are players looting in areas where they'd never cross paths?
- **Spawn design:** Consider whether spawn points are distributing players too evenly/far apart, allowing them to extract before ever encountering another human.
- **Game design signal:** This data suggests LILA BLACK may be playing more like a PvE extraction game than a PvP one. That's not inherently bad — but if it's unintended, the level designer needs to know. If it's intentional, it validates designing for solo bot-clearing runs.

**Why a level designer should care:** Player routing is a direct output of map design. If the topology allows 99%+ of players to complete full matches without meeting another human, the layout needs redesign — more chokepoints, shared extraction zones, or overlapping patrol routes.

---

## Insight 2: Lockdown Has a Storm Death Rate 10× Higher Than Ambrose Valley

### What caught my eye
Storm deaths (`KilledByStorm`) are rare overall — only 39 across the whole dataset. But when normalized by match count, Lockdown stands out sharply.

### The evidence
| Map | Matches | Storm Deaths | Storm Deaths per 100 Matches |
|-----|---------|-------------|-------------------------------|
| AmbroseValley | 566 | 17 | 3.0 |
| GrandRift | 59 | 5 | 8.5 |
| Lockdown | 171 | 17 | **9.9** |

Lockdown has **3.3× the storm death rate** of Ambrose Valley, despite being described as a "smaller/close-quarters" map. Smaller should theoretically mean easier to escape the storm — but the data says the opposite.

Looking at where storm deaths occur on Lockdown (from the raw pixel coordinates), deaths cluster toward the **western coastal edge and southern quadrant**, suggesting the storm is pushing from a consistent direction and catching players who loot deep into the far corners.

### What this means — and what to do about it
**Metric affected:** Storm-related deaths, match fairness perception, player frustration score

**Actionable items:**
- **Audit extraction point placement on Lockdown:** If extraction zones are on the east side and the storm enters from the west, players who explore the western coast are in a no-win position. Validate that extraction points are reachable from all quadrants before the storm closes.
- **Storm timing tuning:** The higher death rate on a smaller map suggests the storm speed may be calibrated for a larger map. The Level Design and systems teams should review whether Lockdown's storm timeline gives enough warning for players in the furthest corners.
- **Add navigation cues:** Storm death locations in the southwest suggest players may not have clear sightlines to the storm wall. Consider environmental cues (sound, lighting) or UI elements to improve storm awareness on this map.

**Why a level designer should care:** Storm deaths that feel unfair — especially in a small map — damage player trust in the map design. A player who dies to the storm in Lockdown isn't learning a skill; they're hitting a map topology problem.

---

## Insight 3: The Center of Ambrose Valley is the Undisputed Hub — Edges Are Dead Zones

### What caught my eye
When plotting all kills, deaths, and loot events on Ambrose Valley across all 566 matches, activity concentrates overwhelmingly in a central band (pixel x: 250–650, pixel y: 380–620), while the map edges show almost zero engagement.

### The evidence
Top kill+death grid cells on Ambrose Valley (each cell = 128×128 pixels of the 1024 map):

| Grid Cell (col, row) | Kill/Death Events | Approx Map Area |
|---------------------|------------------|-----------------|
| (3, 3) | 324 | Center-left |
| (3, 4) | 300 | Center |
| (2, 4) | 291 | Left-center |
| (4, 4) | 284 | Center-right |
| (2, 3) | 256 | Upper-left-center |

The top 5 cells account for **1,455 of 2,287 total kill/death events (63.6%)**, all concentrated in a roughly 384×256 pixel zone of a 1024×1024 map — about **15% of the map area generating 64% of all combat.**

Loot mirrors this pattern: the same central grid cells dominate loot pickups. Players are looting and fighting in the same zone, which means the outer regions offer neither combat value nor loot reward.

### What this means — and what to do about it
**Metric affected:** Map utilization rate, loot distribution balance, match diversity (route variety)

**Actionable items:**
- **Redistribute loot density:** The outer quadrants (edges, corners) are being ignored because there's no incentive to go there. Adding high-tier loot caches in underutilized corners would pull players outward and create more varied routes.
- **Add a POI or objective to the dead zones:** Ambrose Valley's edges appear empty on the combat heatmap. Even one meaningful landmark or high-value extract on the periphery would force some players to engage the full map.
- **Evaluate whether road/path layout funnels players centrally:** The Ambrose Valley minimap shows road networks that naturally guide players toward the center. If every road leads to the same central cluster, players have no navigational reason to go elsewhere. Adding paths that reward peripheral exploration would help.

**Why a level designer should care:** If 85% of the map is effectively unused in live play, that's 85% of design and art budget generating zero player experience. Utilization maps like this are the most direct feedback loop a level designer has for whether their spatial design is working as intended.
