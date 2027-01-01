# Development and negative checks

[Design freeze](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/1da3382ea3f63031c4e0d82741a263924978413f)

The original argument covered the plus menu on a frozen fit. Starting with that menu would assume the very thing that a refit might escape. At 0.86, let each old code choose a fresh table and lower-bound the cheapest continuation of any type. Taking the lowest of the four knot bounds before interpolation is conservative by concavity of the minimum attainable cost. The largest difference between the plus and free lower knots in the possible prior interval exceeds 105 millionths. A small gap between two lower bounds alone would not prove a common best table either.

The first pass with a 256 by 256 reference grid and refinement to 8,192 gives an inconclusive left-tail test. Changing to the earlier 512 and 16,384 grids gives a strict margin even allowing every code to choose its own menu. The zero-price floor still falls below a feasible upper. At four the extra cost from one rare code is too small to bridge this slack directly. Use the near-optimal prior restriction to establish an exact unpriced comparison first. Then a larger auxiliary price on a code can bound partial avoidance by interpolation on each fixed assignment.

The auxiliary price list was chosen during exploration. Include both low and high values even when the lower bound is negative. Only four is charged per actual query in the experiment. The analytic comparison between tariffs up to four asks whether optimal assignments respond at all. Its strictness need not be resolved by numerical subtraction.

## Locating the cheapest avoidance

The first omission floor is above 25.10 millionths. Its most concerning classes are 7, 8 and 9 in zero-based order. I tried a legal upper by suppressing a single action only where the signs of the two calibration axes would have produced it. This suggested rebuilding the lower bound separately in the four sign sectors. The stronger relaxation discloses the sector to the new encoder and decoder and removes one ordered action in the affected sector. This narrows the least cost interval and separates the competing classes.

The comparison for locating the cheapest class uses a single feasible upper as origin on both sides. Subtracting the entire uncertainty in the optimal common value a second time would obscure this ordering. The reference policy in the partial-avoidance example charges four when choosing each cell. Its nominal mass moves very little. The strict response argument uses continuity of action costs and does not interpret a small difference of computed bills as evidence.
