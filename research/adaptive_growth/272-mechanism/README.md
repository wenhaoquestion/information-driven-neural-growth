# When should a gate buy the answer?

[Paper](paper.pdf) · [Source](paper.tex) · [Protocol](PROTOCOL.md) · [Issue #272](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/272) · [Audit](AUDIT.md)

**At four millionths per query the selective gate strictly beats both optimized controls.** It saves at least 0.06941 millionths per three visits over the best common map. Compulsory purchase loses at least 2.08937 millionths. The first price where selective purchase ties the common rule is **above 4.28 and at most 58 millionths per query**. It remains tied thereafter. Buying selectively beats buying every time at every positive price. At and above the first tie, that second comparison is attainable just by declining all queries.

| Price per query | Optimized selective saving | Optimized compulsory saving |
|---:|---:|---:|
| 0 | 1.01916 to 1.91063 | 1.01916 to 1.91063 |
| 1 | 0.78203 to 1.62157 | 0.01916 to 0.91063 |
| 2 | 0.54256 to 1.33570 | −0.98084 to −0.08937 |
| 4 | 0.06941 to 0.89188 | −2.98084 to −2.08937 |
| 8 | 0 to 0.36343 | −6.98084 to −6.08937 |
| 58 | Exactly zero | −56.98084 to −56.08937 |

Both savings are against the optimized common rule, in millionths per episode, rounded outwards. The unit compulsory price reproduces the [perfect indicator baseline](../245-mechanism/bounds.csv). Never asking ties the common rule exactly. These are numerical bounds under the [paper’s integration assumptions](paper.pdf#page=12). No sampling or live assessment is involved.

## What changes

Fit the actual old weights from legal evidence. Serve them twice. The selector sees only this ordered pair when choosing whether to buy the exact indicator for scores 0.60 through 0.69. Every purchase costs the query price, even on a negative answer. A realized override costs one more millionth. Both aligned Boolean functions and the query set are committed before play. At most six entries may differ. The decoder retains the exact score and the selected address. Each class fits its own old predictions, both clue decisions, maps and downstream policies under one hidden copy rate.

One can erase unqueried disagreements, then omit every query on a matching entry. This preserves all predictions. The resulting mask has at most six entries but its probability depends on how the old learner fits. [The uniform control](CONTROL.md) makes the distinction explicit.

At a unit query price, [the responding example](examples.csv) buys on 24.87046% of episodes. Negative replies occur on 22.75372% of all episodes and overrides for 2.11674%. [The panel](scores.csv) gives both uncharged endpoint bills, the first clue decision and the query and override rates by score. The [rate bounds](frequency.txt) apply even in the limit as programs approach optimality. At price one, negative replies exceed 5.662% of episodes and overrides lie between 0.586% and 4.373%. Thus over 56% of purchases must give a negative answer.

## Why the comparison holds

- [Price the fitted choices](paper.pdf#page=6). Integrate old assignment bounds with a positive price and an auxiliary credit on each ordered entry. For a free optimizer one can choose a gate buying at most 55.539% of the time in the limit. Keeping that gate proves a saving above 0.44461 times the price relative to compulsory purchase. This resolves overlapping marginal intervals near zero.
- [Optimize the masks](paper.pdf#page=7). Keep every common or outside map that can still win. The [direct calculation](bounds.csv) changes actual ordered entries under a single alignment. Divide active numerators by 990000000000 and take the maximum with zero. Negative constructive values are retained. The remaining fields identify limiting counts, prefix, group, edits by orbit and band and outside coefficients. They describe a bound. The optimizer remains unidentified.
- [Restore the same codes](paper.pdf#page=10). Compare to a common program keeping the old fit and undoing each override. The combined test uses [later price bounds](later_limits.csv) and the same outside candidate and edit count in [both inequalities](joint.csv). At 57 the four-edit upper residual can still be positive. At 58 no candidate passes both. The exact first tie and the sign at eight remain open. [Refinements and negative tests](REFINEMENT.md) include a failed numerical shortcut.

[Asnani, Permuter and Weissman](https://arxiv.org/pdf/1010.1309#page=1) study cost-constrained channel-state probing. [Bingham](https://arxiv.org/pdf/2610.21919#page=2) analyzes cost-penalized feature acquisition. Here the learner can change the frequency of the very predictions used to decide whether to pay. Direct decoder storage is 28,512 bits on either side. Selective use adds one 36-bit mask to the common 36-bit rule. The result concerns access at fixed capacity and leaves the case for physical expansion open.

## Reproduce

Use Python 3.12.3, NumPy 2.6.0 and python-flint 0.9.0 with assertions enabled. From this directory the short checks use saved numerical inputs.

```sh
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum -c inputs.sha256
python3 -B uniform.py | cmp uniform.txt -
python3 -B recheck.py | cmp recheck.txt -
python3 -B ordered.py
```

The [full replay](replay.sh) also uses g++ 13.3 with extended precision long double, Tectonic 0.17 with its standard bundle cached and Poppler. It repeats the numerical integrations, refits, full-grid checks and PDF text and link comparisons. Supply an empty directory. Byte comparisons target this environment.

```sh
out=$(mktemp -d)
bash replay.sh "$out"
```
