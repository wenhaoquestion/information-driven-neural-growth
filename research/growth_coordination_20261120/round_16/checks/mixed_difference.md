# Eight cells distinguish a triple from every sum of pair effects

On the actual 2025 valid-cell masks, **826 of 828 physical triple–month combinations** have an eight-cell witness that rules out every additive sum of hour–day, hour–direction and day–direction corrections. That covers 3,304 of the 3,312 signed triple–month combinations. The two remaining physical cases have explicit three-pair representations on their month's support. These results concern corrections to the logit, conditional on a common base and anchor. [Month-by-month certificates](mixed_difference.json) · [Verified source mask](../evaluation/source/source_verification.json)

| 2025 month | Valid direction-hours | Distinct supported cells | Complete eight-cell cubes | Physical triples with witness / 69 |
|---|---:|---:|---:|---:|
| January | 1,488 | 144 | 828 | 69 |
| February | 1,344 | 144 | 828 | 69 |
| March | 1,120 | 144 | 828 | 69 |
| April | 706 | 142 | 782 | 68 |
| May | 1,150 | 144 | 828 | 69 |
| June | 756 | 142 | 782 | 68 |
| July | 1,104 | 144 | 828 | 69 |
| August | 1,488 | 144 | 828 | 69 |
| September | 1,440 | 144 | 828 | 69 |
| October | 1,488 | 144 | 828 | 69 |
| November | 1,438 | 144 | 828 | 69 |
| December | 1,058 | 144 | 828 | 69 |

A supported cell has at least one accepted direction-hour in the month. Corners can occur on different dates. A complete cube uses two hours, two day types and both directions, with all eight combinations supported. A cube certifies a specific triple when the hour levels straddle its cut and the day levels include its target day type and one other. A full grid supplies between 46 and 288 witnesses per triple. In April and June the 68 witnessed triples each have between 23 and 276. [Exact counts and one witness per triple](mixed_difference.json)

## Why the contrast is conclusive

For $g=cH_tD_jR$, orient the cube's three axes from below to at-or-above cut $t$, from another day type to $j$, and from south to north. Let $x,y,z$ be the resulting signs. Define the unnormalized mixed difference on logit corrections as $\Delta f=\sum_{x,y,z\in\{-1,1\}}xyz\,f(x,y,z)$. Any term missing one axis cancels when summing over that axis. Thus $\Delta[u(h,d)+v(h,r)+w(d,r)]=0$ for **arbitrary real two-way tables**, including any sum of the registered pairs. Meanwhile, $\Delta g=\sum c(xyz)^2=8c$. The four registered coefficients give exact signed contrasts −8, −4, +4 and +8. This argument uses integer signs and cancellation throughout.

The same certificate gives an exact worst-cell approximation error on a witnessed support. For any lower-order sum $f$, $8|c|=|\Delta(g-f)|\le8\max|g-f|$. The zero correction attains $|c|$, since $g$ is everywhere $+c$ or $-c$. Frequency weighting and predictive log loss are separate questions.

## The two missing witnesses have exact aliases

In April, both directions were absent from the valid-cell mask at **Saturday 00:00**. In June, the missing cell pair was **Sunday 00:00**. Let $j$ be that month's affected day type. For $H_1D_jR$, the combination $H_1=-1$, $D_j=+1$ is absent, so $(1-H_1)(1+D_j)=0$ throughout the retained support. Consequently,

$$
H_1D_jR=R+D_jR-H_1R=-H_1R-\sum_{i\ne j}D_iR.
$$

The final equality uses $\sum_iD_i=-1$ for the three one-versus-rest day signs. The right side uses three registered physical pairs and remains exact after scaling by any registered $c$. It differs from the unit triple by magnitude four on each of the two omitted direction cells. A single pair still fails to reproduce this triple on the complete grid. [Single-pair support analysis](public_identifiability.md)

The script verifies the receipt hash of the directional reason ledger and uses only timestamp, direction and whether the reason is `accepted`. It checks the 12 two-way indicator cancellations and all 95 dictionary pair contrasts on one concrete witness for each of the 826 certified cases. It also tests each exceptional formula on all 144 cells. The JSON records the first accepted timestamp for every supported monthly cell so each certificate can be located directly. Reproduce with `python3 -B mixed_difference.py` from this directory. [Script](mixed_difference.py) · [Support and witness ledger](mixed_difference.json)
