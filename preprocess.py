#!/usr/bin/env python3
"""
LILA BLACK — Data Preprocessor
Converts raw parquet files → game_data.json for the visualization tool.

Usage:
    python preprocess.py --input player_data/ --output lila-viz/data/game_data.json
"""

import argparse
import json
import os
import sys
import pyarrow.parquet as pq
import pandas as pd

# ── Map configuration (from README) ──────────────────────────────────────────
MAP_CONFIG = {
    'AmbroseValley': {'scale': 900,  'origin_x': -370, 'origin_z': -473},
    'GrandRift':     {'scale': 581,  'origin_x': -290, 'origin_z': -290},
    'Lockdown':      {'scale': 1000, 'origin_x': -500, 'origin_z': -500},
}

# ── Event encoding ────────────────────────────────────────────────────────────
EVENT_CODES = {
    'Position': 0, 'BotPosition': 1, 'Kill': 2, 'Killed': 3,
    'BotKill': 4, 'BotKilled': 5, 'KilledByStorm': 6, 'Loot': 7
}

# Columns to read (skip y = elevation, not used for 2D map)
KEEP_COLS = ['user_id', 'match_id', 'map_id', 'x', 'z', 'ts', 'event']


def world_to_pixel(x, z, map_id, size=1024):
    """Convert world coordinates to minimap pixel coordinates."""
    cfg = MAP_CONFIG[map_id]
    u = (x - cfg['origin_x']) / cfg['scale']
    v = (z - cfg['origin_z']) / cfg['scale']
    px = round(u * size, 1)
    py = round((1 - v) * size, 1)
    return px, py


def load_all_files(input_dir):
    """Load all parquet files from all day subdirectories."""
    frames = []
    day_dirs = sorted([
        d for d in os.listdir(input_dir)
        if os.path.isdir(os.path.join(input_dir, d)) and d.startswith('February')
    ])

    total_files = sum(
        len(os.listdir(os.path.join(input_dir, d))) for d in day_dirs
    )
    loaded = 0

    for day in day_dirs:
        day_path = os.path.join(input_dir, day)
        for fname in os.listdir(day_path):
            fpath = os.path.join(day_path, fname)
            try:
                table = pq.read_table(fpath, columns=['user_id','match_id','map_id','x','z','ts','event'])
                df = table.to_pandas()
                df['event'] = df['event'].apply(
                    lambda e: e.decode('utf-8') if isinstance(e, bytes) else e
                )
                df['day'] = day
                frames.append(df)
            except Exception:
                pass  # Skip unreadable files
            loaded += 1
            if loaded % 100 == 0:
                print(f'  Loaded {loaded}/{total_files} files...', end='\r')

    print(f'  Loaded {loaded}/{total_files} files.        ')
    return pd.concat(frames, ignore_index=True)


def process(df):
    """Clean, enrich, and compute pixel coordinates."""
    # Strip match_id suffix
    df['match_id_clean'] = df['match_id'].str.replace('.nakama-0', '', regex=False)

    # Bot detection: numeric user_id = bot
    df['is_bot'] = df['user_id'].str.match(r'^\d+$')

    # Timestamps: stored as datetime64[ms] but actually unix seconds
    # (README says ms but values are unix epoch seconds — verified empirically)
    df['ts_sec'] = df['ts'].values.astype('int64')

    # Compute match-relative time (seconds from match start)
    df['ts_rel'] = df.groupby('match_id_clean')['ts_sec'].transform(lambda x: x - x.min())

    # Map world coords → pixel coords
    pxs, pys = [], []
    for _, row in df.iterrows():
        px, py = world_to_pixel(row['x'], row['z'], row['map_id'])
        pxs.append(px)
        pys.append(py)
    df['px'] = pxs
    df['py'] = pys

    # Encode event types
    df['event_code'] = df['event'].map(EVENT_CODES).fillna(-1).astype(int)

    return df


def build_output(df):
    """Build the compact JSON structure for the frontend."""

    # ── Match index ──────────────────────────────────────────────────────────
    matches_index = []
    for (mid, map_id, day), group in df.groupby(['match_id_clean', 'map_id', 'day']):
        matches_index.append({
            'id': mid,
            'map': map_id,
            'day': day,
            'events': len(group),
            'humans': int(group.loc[~group['is_bot'], 'user_id'].nunique()),
            'bots': int(group.loc[group['is_bot'], 'user_id'].nunique()),
            'duration': int(group['ts_rel'].max()),
            'kills': int((group['event'] == 'Kill').sum()),
            'bot_kills': int((group['event'] == 'BotKill').sum()),
            'loot': int((group['event'] == 'Loot').sum()),
            'storm_deaths': int((group['event'] == 'KilledByStorm').sum()),
        })

    # ── Per-match event data ──────────────────────────────────────────────────
    # Format: { match_id: { is_bot: {pid_int: bool}, e: [[pid,px,py,ts_rel,event_code], ...] } }
    match_events = {}
    for mid, group in df.groupby('match_id_clean'):
        group = group.sort_values('ts_rel')
        uid_map = {uid: i for i, uid in enumerate(group['user_id'].unique())}
        is_bot_map = {str(i): bool(uid.isdigit()) for uid, i in uid_map.items()}
        events = [
            [
                uid_map[row['user_id']],
                round(float(row['px']), 1),
                round(float(row['py']), 1),
                int(row['ts_rel']),
                int(row['event_code'])
            ]
            for _, row in group.iterrows()
        ]
        match_events[mid] = {'is_bot': is_bot_map, 'e': events}

    return {'matches': matches_index, 'events': match_events}


def main():
    parser = argparse.ArgumentParser(description='Preprocess LILA BLACK parquet data')
    parser.add_argument('--input', default='player_data', help='Path to player_data directory')
    parser.add_argument('--output', default='lila-viz/data/game_data.json', help='Output JSON path')
    args = parser.parse_args()

    if not os.path.isdir(args.input):
        print(f'Error: input directory {args.input!r} not found')
        sys.exit(1)

    os.makedirs(os.path.dirname(args.output), exist_ok=True)

    print('Step 1/3: Loading parquet files...')
    df = load_all_files(args.input)
    print(f'  Total rows: {len(df):,}')

    print('Step 2/3: Processing coordinates and timestamps...')
    df = process(df)
    print(f'  Pixel bounds check: {((df["px"].between(0,1024)) & (df["py"].between(0,1024))).mean()*100:.1f}% in bounds')

    print('Step 3/3: Building output JSON...')
    output = build_output(df)
    with open(args.output, 'w') as f:
        json.dump(output, f, separators=(',', ':'))

    size_mb = os.path.getsize(args.output) / 1024 / 1024
    print(f'  Written to {args.output} ({size_mb:.2f} MB)')
    print(f'  {len(output["matches"])} matches, {len(output["events"])} match event sets')
    print('Done.')


if __name__ == '__main__':
    main()
