"""FP-growth (Han, Pei and Yin, 2000), written out.

Two passes: count items; then insert each basket's frequent items, most frequent first, into a prefix
tree whose nodes carry counts and are threaded by item (the header table). Mine bottom-up: for each
item, its conditional pattern base (the prefix paths that end in it, with their counts) builds a
conditional FP-tree, which is mined recursively. No candidate generation at all.
"""
from __future__ import annotations

from collections import Counter, defaultdict


class Node:
    __slots__ = ("item", "count", "parent", "children")

    def __init__(self, item, parent):
        self.item, self.count, self.parent, self.children = item, 0, parent, {}


def build(transactions, min_count):
    """transactions: list of (items, count). Returns (header: item -> [nodes], order)."""
    freq = Counter()
    for items, c in transactions:
        for i in items:
            freq[i] += c
    freq = {i: c for i, c in freq.items() if c >= min_count}
    order = sorted(freq, key=lambda i: (-freq[i], i))
    rank = {i: r for r, i in enumerate(order)}
    root = Node(None, None); header = defaultdict(list)
    for items, c in transactions:
        node = root
        for i in sorted((i for i in items if i in freq), key=rank.get):
            if i not in node.children:
                node.children[i] = Node(i, node); header[i].append(node.children[i])
            node = node.children[i]; node.count += c
    return header, order, freq


def mine(transactions, min_count, suffix=frozenset(), out=None):
    out = {} if out is None else out
    header, order, freq = build(transactions, min_count)
    for item in reversed(order):                     # least frequent first
        pattern = suffix | {item}
        out[frozenset(pattern)] = freq[item]
        base = []                                    # conditional pattern base
        for node in header[item]:
            path, p = [], node.parent
            while p is not None and p.item is not None:
                path.append(p.item); p = p.parent
            if path:
                base.append((path, node.count))
        if base:
            mine(base, min_count, frozenset(pattern), out)
    return out


def fpgrowth(baskets, min_support):
    return mine([(b, 1) for b in baskets], min_support * len(baskets))
