# What can a sparse override afford?

[Paper](paper.pdf) · [LaTeX](paper.tex) · [Protocol](PROTOCOL.md) · [Bills](bounds.csv) · [Audit](AUDIT.md) · [Issue #245](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/245)

**A toll of one millionth per actual firing still pays.** After the flat fee of one millionth per three visits, adding this toll leaves an optimized saving of **0.01916 to 0.91063 millionths** over the best common Boolean selector. The break-even toll is between **1.90514 and 36.86694 millionths per firing**. These are bounds for the released Gaussian experiment under its numerical assumptions.

| What triggers the extra charge? | Break-even toll | Net saving at a toll of one |
|---|---:|---:|
| Actual address change | 1.90514 to 36.86694 | 0.01916 to 0.91063 |
| Every band visit | 0.39932 to 9.31332 | −0.06068 to 0.83973 |
| Every episode | 0.04033 to 0.94074 | −0.95967 to −0.05926 |

Units are millionths per indicated event for tolls and per episode for savings. Endpoints here are rounded outward. Charging every episode reverses the decision at one. Charging every band visit still admits a tie. Zero exceptions lose one millionth under actual-event billing at every toll. At zero toll the gross endpoints reproduce [the six-change row of #241](../233-mechanism/bounds.csv). A toll of two per firing remains unresolved. A toll of 64 rules out a strict gain.

## What is being optimized?

The [earlier study](../233-mechanism/README.md) limited the number of changed addresses. This study prices how often the learner reaches them. Choose both maps and one physical alignment before play. Count a firing once when the score is 0.60 through 0.69 inclusive and the actual old ordered pair is one of at most six disagreements. The decoder still sees the full score and one selector bit. The new encoder still sees the score, the old pair and legal new evidence. Either design uses 28,512 direct decoder bits. A 36-bit mask and an indicator test can implement the override. No extra prediction slots or service feedback are available.

The two old weights are fitted predictions that serve twice. All asymmetric assignments, both clue decisions and randomization remain available. Average over 99 scores and histories before maximizing over the hidden copy rate. The charged event depends only on the first task given the score. A zero-edit fallback makes half copying a worst law for class optimization. The [endpoint argument](paper.pdf#page=3) does not require this property of each map pair.

For a fixed program, net saving in millionths at half copying is affine in the toll with slope equal to minus the firing probability. The optimized saving is the supremum of these lines. It is convex, continuous and nonincreasing, with a positive value at one and a negative value at 64. Hence exactly one toll ties. The numerical bracket leaves its location open.

## Evidence and interpretation

- **Construction.** [Equation (4)](paper.pdf#page=7) starts with an unknown optimal common map or its full-law reflection. Keep the outside program and replace the band fit. Under the released old fit all members of an orbit are equally likely, so each actual flip has a known price. Optimize one physical mask across all ten scores. Take the worst guarantee over the 749 surviving common candidates. The limiting construction at one fires with probability 0.02117205 per episode.
- **Converse.** [Equation (2)](paper.pdf#page=5) puts the toll inside the old assignment inequality before any fit is chosen. Reintegrate the [signed columns](anchor.csv) at 128 millionths. Allow free nonsigned alternatives and separately check the skipped clue. Interpolate against zero toll for each fixed program. [Equation (5)](paper.pdf#page=8) compares with extending the paid outside rule and with using the product sign. Search all 3,966 outside candidates that could beat the original 0.85 cutoff. The resulting slopes are coefficients of a bound and cannot be interpreted as actual firing rates.
- **Crossing.** [The integer search](toll.py) uses the [released screens](../233-mechanism/screen.json) and checks the prefix inequalities. For each orientation and prefix, take at most six positive savings after the toll. Iterate the ratio of excess gross gain to slope until the best remaining residual is zero. [witness.json](witness.json) stores exact crossing ratios and the limiting assignments. Counts use the orbit order on page 4. A flip is an orbit index and a within-orbit rank, both starting at zero, with ones listed before zeros. The retained witnesses precede the zero-edit floor or the discard cutoff. The two endpoints can use different masks.
- **Frequency.** The [exploratory calculation](REFINEMENT.md) bounds how often near-optimal programs must fire at one. It tests the same program at other multipliers, including an [auxiliary credit](credit.csv) at half copying. [The 16 inequalities](frequency.csv) confine limiting optimal frequencies to 0.823% through 4.529% of all episodes. This interval excludes never firing and firing on every band visit. A candidate must already meet the positive-price hurdle for these inequalities to apply.
- **Example.** Start with product sign. Override opposite signs whose smaller magnitude is 0.2 and larger magnitude is at most 0.6. The uniform-pair control fires with probability 5/297. The original fit fires with probability 0.02117205. [Refitting](refit.py) both old clue branches on an integrated grid while freezing the new rules gives 0.02116771 at zero and 0.02116755 at one. Even at 128, the nominal gain over freezing the zero-toll fit is below the numerical allowance. [Examples](examples.csv) store uncharged redraw and copy bills and charged half-copy bills. [Fit rows](fits.csv) retain both clue branches. The fixed examples alone cannot certify the class comparison.

## Scope and sources

The [freeze](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/38be8b670eee1375a955ed351e6d7df7e0b7b529) precedes the [price bounds](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/609003f7f7d52235d00e02d60fd17543a94fd627) and later rate diagnostic. [Chakravorty and Mahajan, Problem 1](https://arxiv.org/pdf/1505.04829#page=3) price communication alongside estimation. [Wu et al., equation (3)](https://arxiv.org/pdf/1711.08393#page=4) trade residual block use against accuracy. [Wen et al., Section 3.1](https://arxiv.org/pdf/2511.06494#page=3) distribute a fixed activation budget over tokens. Here the hard cap concerns a set of addresses. The first fit determines the mass on that set. This is an offline calculation about fixed circuits. No hardware benefit, physical growth or field effect is established.

As in the [earlier arithmetic contract](../209-mechanism/paper.pdf#page=9), assume aggregate integration and tail errors including the new price terms fit the allowances. Deduct 0.000001 per lower bill and add 0.0000002 per feasible bill. Signed knots use 0.0000001 padding. The main comparisons use integers scaled by 10⁴⁴ on decimal receipts. [The second implementation](verify.py) uses a dynamic program over physical entries. It reuses numerical inputs and checks the two crossings, including signs 0.0001 millionths to either side of each computed endpoint. [Event checks](events.txt) reconstruct the examples and physical masks. These diagnostics cannot certify the allowances.

## Reproduce

From this directory use Python 3.12.3 and NumPy 2.6.0 with assertions enabled. There are no sampled data or random seeds. To check the final comparisons from the numerical receipts, run

```sh
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum -c inputs.sha256
python3 -B verify.py | cmp verify.txt -
python3 -B events.py
```

The [full replay](replay.sh) also checks the predecessor screens, rebuilds both anchors and every old fit, runs a separate unpruned assignment grid at score 0.64, and compares the chart, PDF text and links. It uses python-flint 0.9.0, g++ 13.3 with extended precision long double, Tectonic 0.17 with its standard bundle cached and Poppler. Byte comparisons target this environment. Supply an empty output directory.

```sh
out=$(mktemp -d)
bash replay.sh "$out"
```

A clean, single-thread replay matched 127 pinned inputs, earlier screens, the positive and negative multipliers, the original comparison and both crossing ratios, refits, rate limits, ordered events, grid check, chart, PDF text and links. Including compilation and typesetting it took 90.39 seconds elapsed, 90.34 CPU seconds and about 400 MiB peak resident memory.
