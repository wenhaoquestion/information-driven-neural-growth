# How much memory preserves the value of a second port?

[Issue #56](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/56) · [Frozen design](PROTOCOL.md) · [Proof and checks](PROOF.md) · [Controller results](grid.txt) · [Exclusion results](exclusions.txt)

**Seventeen states suffice.** A stationary learner with no clock pays 30.543122492 over 64 requests, including the second port. The unrestricted one-port planner pays 30.545112332. This leaves only **0.001989840 per deployment** for memory and other extra work. A 49-state learner leaves 0.055801697.

The minimum remains open. The lower bounds cover arbitrary stationary deterministic tables within each observation rule, including tables outside the search family.

| Permitted state updates | Proven failures | Unresolved state counts | Winning size |
|---|---:|---:|---:|
| Match or disagreement events | 1–7 | 8–16 | 17 |
| Every raw own-audit tuple | 1–5 | 6–16 | 17 |

With only likelihood events, the eight-state proof search reached its frozen limit of 100,000 partial graphs. The raw search covered its full declared range. Even an uninformative sign can help a deterministic machine choose between successors. That is why the grouped exclusion cannot simply be carried over to raw updates.

## The 17-state machine

As in [#47](../43-synthetic/README.md), one fair hidden choice determines whether X or Z is the source for the whole deployment. Each request starts with fresh independent fair signs X and Z. The outcome Y copies the source with flip probability 1/8. The learner picks its reads before seeing either sign, predicts, then receives Y. It never sees a skipped sign. Using both costs 5/32 and the second port costs 1/2 even when idle.

Start at level zero on the integers from −8 to 8. The level is the only variable carried between requests.

1. At −1, 0 or 1, read both. Keep the level if the signs agree. Otherwise add 2 if Y matches X and subtract 2 if it matches Z.
2. At higher levels read X. At lower levels read Z. A match moves one step farther from zero, stopping at the endpoint. A mismatch moves two steps toward zero, except at an endpoint where it moves one.
3. Use the [fixed weights](grid.txt) for the current level **before** the update. At zero the prediction is 3(X+Z)/8. At +2 it is approximately 0.651484X. The weights are conditional means fitted once from the public model, pooling all visits to each level. The [sealed generator](machines.py) supplies the exact fractions.

The extra read always costs more than its maximum immediate error reduction of 9/64 under the full belief model. What it buys is a more informative audit. This controller concentrates those reads near zero, where the evidence for either source is weak. Both the bounded and unrestricted one-port comparisons allow learning and free switching.

## What the budget buys

All rows use the fair prior and the same underlying requests. Error sums over all 64 predictions. The installed bill adds the use charge and the port fee. The bounded rows show the best tested bill at each listed allocation. The matched one-port search also checked smaller reachable implementations from the entire grid.

| States | Ports | Error | Expected extra reads | Use charge | Installed bill |
|---|---:|---:|---:|---:|---:|
| Unrestricted | 1 | 30.545112 | 0 | 0 | 30.545112 |
| Unrestricted | 2 | 29.465439 | 3.289313 | 0.513955 | 30.479394 |
| 15 | 2 | 29.533486 | 3.416895 | 0.533890 | 30.567376 |
| 17 | 1 | 30.735934 | 0 | 0 | 30.735934 |
| 17 | 2 | 29.515103 | 3.379324 | 0.528019 | 30.543122 |
| 49 | 1 | 30.550291 | 0 | 0 | 30.550291 |
| 49 | 2 | 29.530043 | 2.939313 | 0.459268 | 30.489311 |

The 17-state saving is **0.192811354** against the matched one-port grid winner. Most of that advantage vanishes against unrestricted One. The matched search need not find the best one-port table, but even the unrestricted one-port optimum loses to the witness. At 49 states the matched saving is 0.060980615. This larger controller has slightly higher prediction error than the 17-state witness and saves more by reducing reads.

Of 4,454 sealed tables, 400 use one port and 4,054 use two ports including the three-state check. In total 237 beat unrestricted One. Of the 365 two-port tables with 17 slots, only one wins. At 15 slots all 293 fail. No smaller reachable implementation in the tested family wins. Some parameter choices tie, including two best seven-slot two-port choices that reach only five states. The [full grid summary](grid.txt) gives ties and coverage. These counts describe the construction search alone.

| States | Mutable bits | Safe total charge | If charged per state | If charged per mutable bit |
|---|---:|---:|---:|---:|
| 17 | 5 | 0.0019898399 | 0.0001170494 | 0.0003979679 |
| 49 | 6 | 0.0558016969 | 0.0011388101 | 0.0093002828 |

These are alternative per-deployment budgets rounded down for the exact predictors, charging only the two-port learner. A charge equal to the true saving gives a tie. Fixed tables, arithmetic, design search, routing and feedback delivery are unpriced. The [precision bound](PROOF.md#fixed-table-precision) shows how to retain a strict saving with rounded outputs. The conclusion concerns selective use of a preinstalled port under this synthetic law. It gives no physical cost estimate or evidence that changing the architecture during service is necessary.

## Reproduce

Use Python 3.12 with assertions enabled from this directory. Only the standard library is needed. The first command is the decisive upper-bound check. The second reproduces both exclusion searches.

```sh
python -B replay.py | diff -u grid.txt -
python -B bound.py | diff -u exclusions.txt -
python -B machines.py | diff -u seal.json -
python -B check.py
```

Expect three empty diffs. The last command reconstructs the two unrestricted costs and checks 6,561 labeled three-state graphs with all three actions. The [protocol](PROTOCOL.md) was pushed at `56e323747aa99b4e8874d64513e2b57df0f5a30d` and the [decision seal](seal.json) at `cdf5899e200d33bf3179f082e00b74e84072cff0` before pricing. No data files, previous study execution, network access or random seeds are needed for reproduction.
