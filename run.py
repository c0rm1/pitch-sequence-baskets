"""Rebuild every number and figure from data/ (run fetch.py once first).   python run.py"""
from __future__ import annotations

import json
import time
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from baskets.apriori import apriori, rules
from baskets.data import basket, plate_appearances
from baskets.fpgrowth import fpgrowth

ROOT = Path(__file__).parent; DATA = ROOT / "data"; FIG = ROOT / "figures"; FIG.mkdir(exist_ok=True)
NAVY, NIGHT, CHALK, ORANGE, BLUE, GREY = "#10223a", "#0c1522", "#e8edf5", "#ff5a1f", "#5aa9ff", "#8a97ab"
plt.rcParams.update({"figure.facecolor": NIGHT, "axes.facecolor": NAVY, "axes.edgecolor": GREY, "axes.labelcolor": CHALK,
                     "xtick.color": CHALK, "ytick.color": CHALK, "text.color": CHALK, "font.size": 11,
                     "axes.titleweight": "bold", "legend.frameon": False, "savefig.dpi": 160})
NAMES = {"FF": "four-seamer", "SI": "sinker", "FC": "cutter", "SL": "slider", "SW": "sweeper", "CU": "curveball", "CH": "changeup", "FS": "splitter"}
MIN_SUP = 0.01


def pretty(items):
    out = []
    for i in items:
        if ">" in i:
            a, b = i.split(">"); out.append(f"{a} then {b}")
        elif i.startswith("last:"):
            out.append(f"finish with {i[5:]}")
        else:
            out.append(f"throws {i}")
    return " + ".join(out)


def length_matched(pa: pd.DataFrame, mask) -> float:
    """The strikeout rate you'd expect from plate appearances of the same lengths as the selected ones.
    Long at-bats strike out more often whatever is thrown (you need three strikes), so a pattern that
    only appears in long at-bats would look like a strikeout pitch without this baseline."""
    n = pa.seq.str.len().clip(upper=10); rate = (pa.outcome == "K").groupby(n).mean()
    return float(n[mask].map(rate).mean())


def basket_mask(B, items):
    s = frozenset(items); return np.array([s <= b for b in B])


def sequential(pa: pd.DataFrame, max_len=3, min_count=200):
    """Contiguous pitch subsequences (length 2-3): support = share of plate appearances containing them,
    and the strikeout rate of those plate appearances."""
    cnt, k = Counter(), Counter()
    for seq, out in zip(pa.seq, pa.outcome):
        seen = {tuple(seq[i:i + L]) for L in range(2, max_len + 1) for i in range(len(seq) - L + 1)}
        for s in seen:
            cnt[s] += 1; k[s] += out == "K"
    base = (pa.outcome == "K").mean()
    rows = [{"pattern": " > ".join(s), "len": len(s), "count": c, "support": c / len(pa), "k_rate": k[s] / c, "lift": k[s] / c / base}
            for s, c in cnt.items() if c >= min_count]
    df = pd.DataFrame(rows)
    seqs = pa.seq.tolist()
    def has(pat):
        L = len(pat); return np.array([any(tuple(q[i:i + L]) == pat for i in range(len(q) - L + 1)) for q in seqs])
    df["expected_k"] = [length_matched(pa, has(tuple(p.split(" > ")))) for p in df.pattern]
    df["adj_lift"] = df.k_rate / df.expected_k
    return df.sort_values("adj_lift", ascending=False), base


def main():
    raw = pd.read_csv(DATA / "statcast_2025_sep_post.csv.gz")
    pa = plate_appearances(raw)
    B = [basket(s, o) for s, o in zip(pa.seq, pa.outcome)]
    res = {"pitches": int(len(raw)), "plate_appearances": int(len(pa)), "postseason_pas": int((pa.game_type != "R").sum()),
           "k_rate": round(float((pa.outcome == "K").mean()), 4), "min_support": MIN_SUP}

    t0 = time.perf_counter(); fa = apriori(B, MIN_SUP); ta = time.perf_counter() - t0
    t0 = time.perf_counter(); ff = fpgrowth(B, MIN_SUP); tf = time.perf_counter() - t0
    assert fa == ff, "Apriori and FP-growth disagree"
    res["itemsets"] = {"frequent": len(fa), "largest": max(len(s) for s in fa), "apriori_s": round(ta, 2), "fpgrowth_s": round(tf, 2), "identical": True}

    rk = rules(fa, len(B), consequent="K")
    rk = [r for r in rk if not any(i.startswith("last:") for i in r["if"])]          # "how you got there", not "how it ended"
    # drop redundant rules: a longer antecedent covering exactly the same plate appearances adds nothing
    rk = sorted(rk, key=lambda r: (len(r["if"]), -r["lift"])); kept, seen = [], set()
    for r in rk:
        key = (r["count"], round(r["confidence"], 6))
        if key not in seen:
            seen.add(key); kept.append(r)
    rk = []
    for r in kept:
        m = basket_mask(B, r["if"]); r["expected_k"] = length_matched(pa, m); r["adj_lift"] = r["confidence"] / r["expected_k"]; rk.append(r)
    rk = sorted(rk, key=lambda r: -r["adj_lift"])
    res["rules_to_K"] = [{**r, "support": round(r["support"], 4), "confidence": round(r["confidence"], 3), "lift": round(r["lift"], 2),
                          "expected_k": round(r["expected_k"], 3), "adj_lift": round(r["adj_lift"], 2)} for r in rk[:15]]
    rl = rules(fa, len(B), consequent="K"); put = [r for r in rl if len(r["if"]) == 1 and r["if"][0].startswith("last:")]
    res["putaway_pitch"] = []
    for r in put:
        m = basket_mask(B, r["if"]); e = length_matched(pa, m)
        res["putaway_pitch"].append({"pitch": r["if"][0][5:], "k_rate": round(r["confidence"], 3), "expected_k": round(e, 3), "adj_lift": round(r["confidence"] / e, 2), "pas": int(m.sum())})
    res["putaway_pitch"].sort(key=lambda x: -x["adj_lift"])
    rh = rules(fa, len(B), consequent="HIT")
    res["rules_to_HIT_lowest"] = [{**r, "lift": round(r["lift"], 2), "confidence": round(r["confidence"], 3)} for r in sorted(rh, key=lambda r: r["lift"])[:5]]
    sq, base = sequential(pa)
    res["sequences_top"] = sq.head(10).round(4).to_dict("records"); res["sequences_bottom"] = sq.tail(5).round(4).to_dict("records")

    # headline: rules that lead to a strikeout
    top = rk[:10][::-1]
    fig, ax = plt.subplots(figsize=(10, 6))
    y = np.arange(len(top))
    ax.barh(y, [r["expected_k"] for r in top], color=GREY, height=.6, alpha=.45, label="expected from at-bat length alone")
    ax.barh(y, [r["confidence"] for r in top], color=ORANGE, height=.28, label="actual")
    ax.axvline(res["k_rate"], color=CHALK, ls=":", lw=1.5); ax.text(res["k_rate"] + .005, len(top) - .4, f"every PA: {res['k_rate']:.0%}", color=CHALK, fontsize=9)
    for yi, r in zip(y, top):
        ax.text(max(r["confidence"], r["expected_k"]) + .005, yi, f"{r['confidence']:.0%} vs {r['expected_k']:.0%}  ({r['count']} PAs)", va="center", fontsize=9)
    ax.set_yticks(y, [pretty(r["if"]) for r in top], fontsize=9.5); ax.set_xlim(0, max(r["confidence"] for r in top) * 1.6)
    ax.set_xlabel("Share of those plate appearances that ended in a strikeout"); ax.legend(loc="lower right", fontsize=9)
    ax.set_title("What pitchers 'buy together' before a strikeout")
    fig.text(.01, .01, "Statcast, Sep 2025 + postseason · rules X → K from Apriori/FP-growth, min support 1% · whytrustthenumbers", color=GREY, fontsize=8)
    fig.tight_layout(rect=(0, .02, 1, 1)); fig.savefig(FIG / "rules_to_strikeout.png"); plt.close(fig)

    # transition heatmap: lift of a strikeout given back-to-back pitch pair
    types = ["FF", "SI", "FC", "SL", "SW", "CU", "CH", "FS"]
    M = np.full((len(types), len(types)), np.nan)
    two = sq[sq["len"] == 2].set_index("pattern")
    for i, a in enumerate(types):
        for j, b in enumerate(types):
            k = f"{a} > {b}"
            if k in two.index:
                M[i, j] = two.loc[k, "adj_lift"]
    fig, ax = plt.subplots(figsize=(7.5, 6.2))
    im = ax.imshow(M, cmap="RdBu_r", vmin=.6, vmax=1.4)
    ax.set_xticks(range(len(types)), types); ax.set_yticks(range(len(types)), types)
    ax.set_xlabel("...then this pitch"); ax.set_ylabel("This pitch...")
    for i in range(len(types)):
        for j in range(len(types)):
            if not np.isnan(M[i, j]):
                ax.text(j, i, f"{M[i, j]:.2f}", ha="center", va="center", fontsize=8, color=NIGHT)
    fig.colorbar(im, ax=ax, label="strikeout rate vs at-bats of the same length"); ax.set_title("Back-to-back pitches and the strikeout")
    fig.tight_layout(); fig.savefig(FIG / "pair_lift.png"); plt.close(fig)

    # exam corner: the mock-paper style worked example
    toy = [frozenset(x) for x in (["FF", "SL", "K"], ["FF", "CH"], ["FF", "SL", "K"], ["SL", "CU", "K"], ["FF", "SL", "CH"])]
    ft = apriori(toy, 0.4)
    res["exam_corner"] = {"baskets": [sorted(b) for b in toy], "frequent_at_40pct": {",".join(sorted(k)): v for k, v in sorted(ft.items(), key=lambda x: (len(x[0]), sorted(x[0])))},
                          "rule_FF_SL_to_K": rules(ft, 5, consequent="K")}
    (ROOT / "results.json").write_text(json.dumps(res, indent=2, default=float))
    print(json.dumps({k: res[k] for k in ("pitches", "plate_appearances", "postseason_pas", "k_rate", "itemsets")}, indent=1))
    for r in res["rules_to_K"][:8]:
        print(f"{pretty(r['if']):<45} K {r['confidence']:.1%} exp {r['expected_k']:.1%} adj {r['adj_lift']:.2f} n={r['count']}")
    print(res["putaway_pitch"])
    print(sq.head(8)[["pattern", "count", "k_rate", "expected_k", "adj_lift"]].to_string()); print(sq.tail(4)[["pattern", "count", "k_rate", "expected_k", "adj_lift"]].to_string())


if __name__ == "__main__":
    main()
