"""Apriori (Agrawal and Srikant, 1994), written out.

Level k: join frequent (k-1)-itemsets that share their first k-2 items -> candidates; prune any
candidate with an infrequent (k-1)-subset (the Apriori property: every subset of a frequent itemset
is frequent); count the survivors in one pass over the baskets.
"""
from __future__ import annotations

from collections import Counter
from itertools import combinations


def apriori(baskets: list[frozenset], min_support: float) -> dict[frozenset, int]:
    n = len(baskets); min_count = min_support * n
    counts = Counter(i for b in baskets for i in b)
    L = {frozenset([i]): c for i, c in counts.items() if c >= min_count}
    frequent = dict(L); k = 2
    while L:
        prev = sorted(tuple(sorted(s)) for s in L)
        cands = set()
        for a, b in combinations(prev, 2):
            if a[:-1] == b[:-1]:                                   # join step
                c = frozenset(a) | frozenset(b)
                if all(frozenset(sub) in L for sub in combinations(sorted(c), k - 1)):   # prune step
                    cands.add(c)
        cnt = Counter()
        for bk in baskets:
            if len(bk) >= k:
                for c in cands:
                    if c <= bk:
                        cnt[c] += 1
        L = {c: v for c, v in cnt.items() if v >= min_count}
        frequent.update(L); k += 1
    return frequent


def rules(frequent: dict[frozenset, int], n: int, min_conf: float = 0.0, consequent: str | None = None) -> list[dict]:
    """X -> Y with support, confidence = sup(X u Y) / sup(X), lift = confidence / sup(Y)."""
    out = []
    for items, c in frequent.items():
        if len(items) < 2:
            continue
        for y in items:
            if consequent is not None and y != consequent:
                continue
            x = items - {y}
            if x in frequent and frozenset([y]) in frequent:
                conf = c / frequent[x]
                if conf >= min_conf:
                    out.append({"if": sorted(x), "then": y, "support": c / n, "confidence": conf,
                                "lift": conf / (frequent[frozenset([y])] / n), "count": c})
    return sorted(out, key=lambda r: -r["lift"])
