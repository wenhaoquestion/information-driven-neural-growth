# Three issued blocks after each original split review

On the main common-shift-then-subgroup law with two-block feedback, adding the parent hurdle **lost 15.52 nats on the unguarded policy's reached reviews and gained 13.31 on the guarded policy's reached reviews**. The corresponding generating-law expectations were −5.78 and +11.69 nats. The mean per seed was −0.65 [−1.85, +0.56] and +0.55 [−0.61, +1.72], respectively, using all 24 seeds and 1.96 sample standard errors. Both rules see identical evidence within a review. Which reviews the policies reach changes the answer. [Results by original path and seed](continuation_controlled.json)

| Delayed main-law original path | Split reviews with any continuation | T to refitted P, count and gain | T to retained I, count and gain | Quiet / busy contributions | Changed reviews favoring / disfavoring guard |
|---|---:|---:|---:|---:|---:|
| Unguarded | 642 | 38, +7.32 | 12, −22.84 | +13.12 / −28.65 | 25 / 25 |
| Guarded | 966 | 48, +21.42 | 9, −8.11 | +19.51 / −6.21 | 33 / 24 |

**The shared reviews can be checked directly.** The paths have 307 identical supported reviews by seed, opening, decisive issue and the three frozen tree IDs. Their original fit-history and continuation forecast digests also match. In the 26 shared reviews with a changed decision, the guard lost 8.42 nats (expected −2.46). The 24 changed reviews unique to the unguarded path lost a further 7.10 (expected −3.32). The 31 unique to the guarded path gained 21.73 (expected +14.15). On both paths, choosing a parent fallback instead of T gained in aggregate. Retaining the incumbent instead of T lost on both. All delayed main-law changes occurred after legacy split support had disappeared. Each path contained 26 earlier reviews still eligible on its own history. [Overlap check and all laws](continuation_controlled.overlap.json)

### Timing and losses

| Delayed main-law original path | First future issue, gain | Second, gain | Third, gain | Pre-120 targets, gain | From issue 120, gain |
|---|---:|---:|---:|---:|---:|
| Unguarded | −3.66 | −8.41 | −3.45 | −8.92 | −6.61 |
| Guarded | +6.51 | +9.00 | −2.21 | +11.99 | +1.32 |

On the unguarded path, the two decisions' held-out A losses were 18,152.28 and 18,167.80 nats (unguarded then guarded) across 30,760 reading visits. Across all frozen functions there, T lost 197.82 nats to P, P gained 115.34 over I, and T lost 82.48 to I. On the guarded path the decisions lost 26,721.29 and 26,707.98 nats over 46,132 reading visits. The corresponding T-over-P, P-over-I and T-over-I gains were −442.67, +110.55 and −332.13. Most of these proposed splits were rejected by both rules. In the delayed main-law record, the unguarded path had five zero-service, one one-block, one two-block and 640 full continuations. The guarded path had 21, three, four and 959, respectively. [Steps, loss classes, exposures and individual reviews](continuation_controlled.reviews.jsonl.gz)

### All five laws

Each cell gives total realized / generating-law expected gain from the guarded decision over the same original continuation, in nats. Each path includes all of its original split reviews.

| Law | Delay 2, unguarded history | Delay 2, guarded history | Delay 1, unguarded history | Delay 1, guarded history |
|---|---:|---:|---:|---:|
| Common then subgroup | −15.52 / −5.78 | +13.31 / +11.69 | −2.44 / +2.21 | +12.46 / +11.15 |
| Common throughout | −8.32 / −0.52 | +15.74 / +15.28 | +2.44 / +11.33 | +8.44 / +10.61 |
| Persistent subgroup | +6.79 / +2.13 | +7.06 / +5.23 | +1.07 / +4.18 | +7.95 / +5.92 |
| Transient subgroup | +10.92 / +11.54 | +26.73 / +16.95 | +18.92 / +12.44 | +29.60 / +21.88 |
| Stationary | +6.76 / +6.93 | +6.87 / +9.04 | +9.15 / +8.62 | +5.22 / +5.60 |

## What the continuation measures

Each scored split review fixes its incumbent I, the unsplit parent P fitted to the original four-release history, and nominee T. Start at the issue immediately following receipt of the decisive release, including that issue. A release of block j under delay d first affects issue j+d. Stop after at most three issued blocks or at the original end of the tape. This includes rejected splits, ordinary decisions to retain I, parent fallbacks and terminal reviews with zero service. A score uses only the permanently withheld A readings at each future target. The expected score averages over A with that same hour's generating probability. [Registered diagnostic](continuation_protocol.md) · [Original ledger contract](../prototype/STUDY_API.md)

Both decisions use the same recorded confirmation evidence. With positive gains favoring the nominee, unguarded takes T if its gain over I reaches ln(20). Guarded also requires T to gain ln(10) over P. When T does not qualify, either rule takes P if it gained ln(20) over I, otherwise I. A positive future decision gain means the guarded choice had lower held-out loss. On the first service-eligible issue, all three recomputed direct A vectors must match the sparse original archive bit-for-bit, and the actual served role must match its dense forecast and SHA-256 commitment. During later issues the three functions stay frozen while their issue-specific base probabilities and routing features advance. An intervening real tree change is flagged. [Reconstruction and deterministic fixture](continuation_controlled.py)

### Coverage, costs and reproduction

The 21,278 original split reviews include 404 with zero subsequent service (248 administratively censored), 126 with one block, 74 with two and 20,674 with three. On supported reviews both rules retained I 19,200 times, both chose P 322 times, and both chose T 567 times. The hurdle redirected 570 decisions to P and 215 to I. A further terminal T-to-I disagreement had no subsequent service. Across 62,296 continuation panels, the actual serving tree had changed from its first-panel tree on 824 later panels. All 20,874 supported first panels matched the recorded I/P/T vectors and actual forecast commitments exactly.

The audit priced 3,986,944 hour visits, including 995,742 held-out A visits (401,129 quiet and 594,613 busy). Keeping law and seed distinct leaves 1,368,576 unique target hours and 341,604 unique held-out readings. Overlap therefore accounts for 2,618,368 hour visits and 654,138 held-out visits. Across laws the same seeds and designs reuse 286,720 distinct seed/issue/hour positions. Every latent A was generated. The assessment mask keeps the other hours out of this held-out score. Three frozen forecasts were reconstructed per hour visit, with zero additional fits. The original arms themselves paid for 480 commissioning fits and 5,280 commissioning candidate evaluations, 24,179 scored rankings and 43,597,725 scored candidate evaluations. Native scoring charged 7,845,732 ordinary comparison-loss row operations and 3,476,461 parent comparison-loss row operations, and retired 3,483 shadow panels. [Original archive manifest](../prototype/results/controlled.json)

Run `.venv/bin/python -B research/growth_coordination_20261120/round_22/checks/continuation_controlled.py` from the project root, or add `--fixture` for the synthetic FIFO and digest check. Run the adjacent `continuation_controlled.overlap.py` on the verified review output to reproduce the common-history comparison. The continuation measures the local consequence of replacing one action on an archived history. Its panels overlap, and each deployed rule's later nominations respond to its earlier actions. [Overlap reconstruction](continuation_controlled.overlap.py)
