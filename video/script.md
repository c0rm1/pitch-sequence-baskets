# Day 6 · What pitchers buy together: market-basket analysis on pitches

## Short (~55 s)

| # | Time | Camera | On screen | Line |
| --- | --- | --- | --- | --- |
| 1 | 0-4s | HEAD | – | Supermarkets know you buy beer with nappies. I ran the same algorithm on pitchers. |
| 2 | 4-12s | SCREEN | one at-bat turning into a basket: FF, SL, SL, K | Every at-bat is a shopping basket. The pitches are the items, and the strikeout is what's at the till. |
| 3 | 12-22s | SCREEN | rules_to_strikeout.png, grey bars first | Thirty thousand baskets. First trap: long at-bats strike out more anyway. Grey's what length alone predicts. |
| 4 | 22-35s | SCREEN | orange bars landing past the grey | What still beats it: breaking balls doubled up. Sweeper then curveball, a third more strikeouts. Three curveballs in a row, thirty percent more. |
| 5 | 35-45s | SCREEN | pair_lift.png, the blue sinker row | And where hitters live: sinkers. Three in a row and strikeouts drop by a quarter. |
| 6 | 45-55s | HEAD | – | Winter Meetings this week, so somebody's buying a curveball. Code's in my bio. |

## Walkthrough (~3.5 min)
1. **Baskets (0:00-0:30).** What an item is; why pairs and the last pitch are items too.
2. **Apriori by hand (0:30-1:20).** The five-basket exam example: join, prune, count; the rule's confidence and lift.
3. **FP-growth (1:20-1:55).** The tree, the header table, conditional bases; same answer, 40× faster.
4. **The trap (1:55-2:30).** Why raw lift lies here; the length-matched baseline.
5. **What survives (2:30-3:15).** Breaking balls doubled up, put-away pitches, the sinker hole.
6. **Limits (3:15-3:30).** Counts and hitters next.
