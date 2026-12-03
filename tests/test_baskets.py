import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
from baskets.apriori import apriori, rules
from baskets.data import basket
from baskets.fpgrowth import fpgrowth

TOY = [frozenset(x) for x in (["FF", "SL", "K"], ["FF", "CH"], ["FF", "SL", "K"], ["SL", "CU", "K"], ["FF", "SL", "CH"])]


def test_hand_worked_example():
    f = apriori(TOY, 0.4)              # min count 2 of 5
    assert f[frozenset(["FF"])] == 4 and f[frozenset(["SL"])] == 4 and f[frozenset(["FF", "SL"])] == 3
    assert f[frozenset(["FF", "SL", "K"])] == 2 and frozenset(["CU"]) not in f
    r = [x for x in rules(f, 5, consequent="K") if x["if"] == ["FF", "SL"]][0]
    assert abs(r["confidence"] - 2 / 3) < 1e-9 and abs(r["lift"] - (2 / 3) / (3 / 5)) < 1e-9


def test_fpgrowth_matches_apriori_on_random_baskets():
    rng = random.Random(0); items = list("ABCDEFGH")
    B = [frozenset(rng.sample(items, rng.randint(1, 5))) for _ in range(400)]
    for s in (0.05, 0.1, 0.2):
        assert apriori(B, s) == fpgrowth(B, s)


def test_basket_items():
    b = basket(["FF", "SL", "SL"], "K")
    assert {"FF", "SL", "FF>SL", "SL>SL", "last:SL", "K"} == set(b)
