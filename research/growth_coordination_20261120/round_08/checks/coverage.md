# How soon an admitted interaction can change a forecast

Let the current coefficient vector be w, its shared sum of squared residuals be G, and the added term on visit s be u_s = z_i z_j. At admission, set its coefficient to zero and copy w and G. The next forecast then agrees exactly with the parent for every input. If the first subsequent label gives residual r, both models update the existing coordinates and accumulator identically. The new coordinate becomes 0.2 r u_s / sqrt(G+r²). On the **second** subsequent visit, the expanded logit minus the continuing parent logit therefore equals 0.2 r u_s u_(s+1) / sqrt(G+r²). This identity uses the specified shared scalar optimizer and holds before a later structural change. I verified it on 512 two-visit paths, both labels and every combination of four signed input bits. The first logit difference was exactly zero; maximum second-step identity error was 2.1e−16. [Executable check](coverage.py) · [Receipt](coverage.json)

There are 990 unordered pairs of 45 predicates and a full scan takes 63,360 visits to one warmed route. For pair index m starting from one, the earliest tested influence is route visit 64m+2. This is an upper bound on opportunity under the registered lexicographic search. It gives every qualifying test immediate admission and ignores early filling of the four slots. It applies to the actual pair coefficient's influence; correlated or duplicated features may let an earlier term represent the same function.

| Archived stream | Scored hours | Of 990 pairs, maximum that could influence any forecast on any route | Expected fraction of hours where a uniformly located true pair could already have influenced a forecast |
|---|---:|---:|---:|
| I‑94 | 23,084 | 119 | 5.06% |
| Beijing | 39,724 | 275 | 9.16% |
| Jersey City | 17,516 | 138 | 4.31% |
| Italian CO | 4,414 | 28 | 0.95% |

The last column is a design diagnostic for a uniformly positioned persistent pair, available from the outset, under immediate successful testing. Calendar and lag features in the real dictionary have a fixed order and correlations, so these numbers do not give probabilities of real-world success. Their upper bounds on individual pair opportunities remain useful for interpreting a negative result. The calculation uses only existing route counts and verifies them against the archived ledgers. [Per-route counts and bounds](coverage.json)
