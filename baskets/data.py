"""Statcast pitches -> one basket per plate appearance.

Items in a basket:
    pitch types thrown      FF, SL, CH, ...            (what the pitcher "bought")
    ordered pairs           FF>SL                       (back-to-back pitches: the sequencing)
    the put-away pitch      last:SL                     (the final pitch of the plate appearance)
    the outcome             K, BB, HIT, OUT             (strikeout, walk/HBP, hit, ball-in-play out)
"""
from __future__ import annotations

import pandas as pd

GROUP = {"FF": "FF", "FA": "FF", "SI": "SI", "FC": "FC", "SL": "SL", "ST": "SW", "SV": "SL", "CU": "CU", "KC": "CU", "CS": "CU",
         "CH": "CH", "FS": "FS", "FO": "FS", "EP": None, "PO": None, "KN": None, "SC": None}
OUTCOME = {"strikeout": "K", "strikeout_double_play": "K", "walk": "BB", "intent_walk": "BB", "hit_by_pitch": "BB",
           "single": "HIT", "double": "HIT", "triple": "HIT", "home_run": "HIT"}


def plate_appearances(df: pd.DataFrame) -> pd.DataFrame:
    d = df.copy(); d["pt"] = d.pitch_type.map(GROUP)
    d = d.dropna(subset=["pt"]).sort_values(["game_pk", "at_bat_number", "pitch_number"])
    pa = d.groupby(["game_pk", "at_bat_number"]).agg(seq=("pt", list), events=("events", "last"), pitcher=("player_name", "first"),
                                                       p_throws=("p_throws", "first"), stand=("stand", "first"), game_type=("game_type", "first")).reset_index()
    pa = pa[pa.events.notna()]
    pa["outcome"] = pa.events.map(OUTCOME).fillna("OUT")
    return pa


def basket(seq, outcome) -> frozenset:
    items = set(seq) | {f"{a}>{b}" for a, b in zip(seq, seq[1:])} | {f"last:{seq[-1]}", outcome}
    return frozenset(items)
