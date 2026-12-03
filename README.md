# What pitchers buy together: market-basket analysis on pitches

**What a club would do with this:** an advance scout wants to know which pitch combinations put hitters away, and which sequences a hitter can sit on. Treating each plate appearance as a shopping basket lets the standard retail algorithms (Apriori, FP-growth) search every combination at once. The length-matched baseline keeps them honest: long at-bats strike out more no matter what's thrown.

## Question

Across September 2025 and the 2025 postseason, which pitch combinations and back-to-back sequences go with strikeouts more often than at-bats of the same length would, and which go with strikeouts less often?

## Data

Statcast pitch-by-pitch from Baseball Savant via `pybaseball` (`fetch.py`):
- **Pitches:** 124,583 across 31,506 plate appearances, including 3,602 in the postseason.
- **Strikeout rate:** 23.6%.
- **Pitch types are grouped:** four-seamer, sinker, cutter, slider, sweeper, curveball (incl. knuckle-curve), changeup, splitter.

## Method

- **Baskets:** each plate appearance is one basket of items:
  - the pitch types thrown (`FF`, `SL` …)
  - back-to-back pairs (`FF>SL`)
  - the final pitch (`last:SL`)
  - the outcome: `K`, `BB` (walk or HBP), `HIT` or `OUT`
- **Apriori**, written out: join frequent (k−1)-itemsets that share a prefix, prune any candidate with an infrequent subset, count in one pass. **FP-growth**, written out: an FP-tree with a header table, mined through conditional pattern bases.
  - At 1% minimum support both find the **same 2,148 frequent itemsets** (largest: 6 items).
  - Apriori takes 8.0 s, FP-growth 0.2 s. That's 40× faster, because it generates no candidates.
- **Rules X → K:** support, confidence and lift.
  - Redundant rules (a longer antecedent covering exactly the same plate appearances) are dropped.
  - Every rule is compared against a **length-matched baseline**: the K rate of plate appearances with the same numbers of pitches. A pattern that only shows up in long at-bats would otherwise look like a strikeout pitch.
- **Sequential patterns:** contiguous pitch runs of length 2 and 3 seen in at least 200 plate appearances, scored the same way.

## Results (`python run.py`)

![Rules to a strikeout](figures/rules_to_strikeout.png)

- **Raw lifts overstate everything.** "Curveball then curveball, plus a four-seamer" ends in a strikeout 41% of the time: a lift of 1.71 against every plate appearance. But at-bats that long strike out 33% of the time anyway. The honest lift is **1.21**.
- **After matching on length, breaking balls doubled up still win:**

  | Sequence | Strikeout rate vs length-matched |
  | --- | --- |
  | Sweeper then curveball | **+34%** |
  | Four-seamer, sweeper, sweeper | +33% |
  | Three curveballs in a row | +30% |
  | Three splitters | +24% |

- **Sinker sequences are where hitters survive.** Three sinkers in a row go **−27%**, and four-seamer, four-seamer, sinker goes **−34%**.
- **Put-away pitches,** compared to at-bats of the same length:
  - Curveball, splitter and sweeper all finish strikeouts about 28% more often than expected.
  - The four-seamer is about average (−5%).
  - The cutter is −22% and the sinker −38%. Those are contact pitches, and they're thrown for weak contact rather than strikeouts.

## Limitations

- Counts, locations and the hitter aren't in the baskets. A 0-2 curveball isn't a 3-1 curveball, and the next step is to add the count as an item.
- Association isn't strategy: pitchers choose sequences *because* of the hitter, so these are descriptions, not prescriptions.
- One month plus a postseason, about 31k plate appearances. Rare pitch types (knuckleballs, eephus) are dropped.

## Exam corner (COMP40370, mock Q4 style)

Five baskets: {FF, SL, K}, {FF, CH}, {FF, SL, K}, {SL, CU, K}, {FF, SL, CH}. Minimum support 40% (2 of 5).

| Level | Frequent itemsets |
| --- | --- |
| L1 | FF 4 · SL 4 · K 3 · CH 2. CU (1) is pruned. |
| L2 | FF,SL 3 · SL,K 3 · FF,K 2 · FF,CH 2 |
| L3 | FF,SL,K 2. Candidate SL,K,CH is pruned without counting, because SL,CH (support 1) is infrequent. |

- **Rule {FF, SL} → K:** confidence 2/3, lift (2/3)/(3/5) = 1.11.
- **Rule {SL} → K:** confidence 3/4, lift 1.25.

## Run it

```
pip install -r requirements.txt
python fetch.py      # once, needs internet (~5 min)
python run.py        # ~15 s
pytest
```
