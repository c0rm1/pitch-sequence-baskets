"""Day 6 data: Statcast pitch-by-pitch for the 2025 postseason and September (Baseball Savant via pybaseball)."""
from pathlib import Path
import pandas as pd
from pybaseball import statcast, cache
cache.enable()
OUT = Path(__file__).parent / "data"; OUT.mkdir(exist_ok=True)
keep = ["game_date", "game_pk", "game_type", "at_bat_number", "pitch_number", "pitcher", "player_name", "batter", "p_throws", "stand",
        "pitch_type", "pitch_name", "release_speed", "zone", "plate_x", "plate_z", "balls", "strikes", "outs_when_up", "inning",
        "description", "events", "type", "home_team", "away_team"]
parts = []
for a, b in (("2025-09-01", "2025-09-28"), ("2025-09-30", "2025-11-05")):
    df = statcast(start_dt=a, end_dt=b); parts.append(df[[c for c in keep if c in df.columns]])
    print(a, b, len(df), flush=True)
pd.concat(parts).to_csv(OUT / "statcast_2025_sep_post.csv.gz", index=False)
print("Statcast done")
