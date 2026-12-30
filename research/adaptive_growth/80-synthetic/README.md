# Buying a second live input during service

[Issue #80](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/80) · [Protocol](PROTOCOL.md) · [Proof and error bounds](PROOF.md) · [All bills](results.txt) · [Interval certificate](bounds.txt)

**Waiting to install can save money if access is immediate. A one-request activation delay eliminates the saving at every prior in this model.** At prior 9/16, paying only after certain histories saves 0.006393 over the best date chosen before service. With delay, never buying is optimal throughout. Both results allow the learner to switch its first input freely on every request.

## What changes at 9/16

Across 64 requests the same hidden source, X or Z, supplies the outcome with a flip rate of 1/8. Each request has fresh independent fair signs. The learner predicts before seeing the outcome. Installing before the current signs costs 1/2 once. Using the second input costs 5/32. For either delay, paying before request one can imitate any later binding date at the same cost by leaving access unused until needed. Thus the fixed comparison includes **every** finite date, never, and lotteries over those choices.

| Policy | Squared error | P(pay) | Extra reads | Access fee | Use fees | Total |
|---|---:|---:|---:|---:|---:|---:|
| Never | 30.466172 | 0 | 0 | 0 | 0 | 30.466172 |
| First date, immediate (Live) | 29.457353 | 1 | 3.224288 | 0.500000 | 0.503795 | 30.461148 |
| **Adaptive0** | 30.253321 | 0.198893 | 0.652724 | 0.099447 | 0.101988 | **30.454755** |
| First date, delayed (Order1) | 29.588616 | 1 | 3.521620 | 0.500000 | 0.550253 | 30.638869 |
| Adaptive1 | 30.466172 | 0 | 0 | 0 | 0 | 30.466172 |
| Select, prepaid audits | 29.708553 | 1 | 3.213826 | 0.500000 | 0.502160 | 30.710713 |

Entries are expectations. Every policy makes 64 first reads. Adaptive0 starts with one sign. For instance, after two X matches and one X miss in that order, posterior odds are $(9/7)(7/4)^2/4=63/64$. At request four it installs and reads both. On roughly 80% of histories it never pays. Immediate prepayment has lower error, but the avoided fees more than cover the extra error. At 11/16 the **best fixed** choice is Never, yet Adaptive0 still saves 0.012447.

**Select** pays 1/2 before service for the right to buy a missing sign *after* the outcome. It can choose separately after a match or miss. That sign can improve future fits only. At 64 requests, Select's total is at least 0.24406 above Never for every prior, hence also above the best fixed date and Adaptive under both delays. At 9/16, its error plus use fees is 30.210713. Learning from audits has value before charging for access, but cannot recover the entire fee.

## Coverage between priors

Let $G=65536$ and $R=p/(1-p)$, with $p$ the starting probability of X. These are finite-horizon, computer-assisted bounds under the [frozen law](PROTOCOL.md). The [proof](PROOF.md) gives the recursions, independent mass reconstruction and integer inequalities.

- **Immediate access.** The initial buy and wait costs cross exactly once at $\alpha$ in $(36463/G,36474/G)$, about 0.5564 to 0.5566. From 1/2 through $\alpha$ the first fixed date attains the adaptive value, including the indifference point. Above $\alpha$ the timing saving is strictly positive through odds $R_*=65535\cdot4^{20}$. Within the bracket the saving is at most 0.000166.
- **Fixed choice.** The first fixed date and Never cross once in $(37195/G,37205/G)$, about 0.56755 to 0.56771. The first date is better below, Never above, and Never wins the tie by convention. The bill difference inside this bracket is at most 0.000171. The adaptive timing advantage holds on both sides of this change.
- **Size.** The largest immediate timing saving over the full prior interval lies between **0.015836 and 0.016004** for the whole 64-request bill. The lower witness is $p=52429/G$. The calculation does not locate an exact maximizer.
- **One-request delay.** At every belief and remaining horizon from 1 to 64, ordering with delay costs at least 0.14132 more than Never. Backward induction gives exactly zero timing gain. At a fair prior, immediate, Never and prepaid Select reproduce the [previous results](../68-synthetic/results.txt) within $10^{-12}$ at 30.479394253354, 30.545112331734 and 30.800265670175. At certainty every policy has error 28 and zero use fees. Compulsory access adds 1/2.

**A single cutoff for positive savings fails near certainty.** Write $K=4^{38}$. At odds $K/2$ the immediate timing saving is zero, at $K$ it is positive, and at $2K$ it is zero again. Only 38 consecutive X misses can make the learner sufficiently uncertain while leaving enough requests to recover the fee. For $R\ge K/2$ the strict region is exactly $K/k<R<Kk$, with $k=q/(1-q)$ for the unique 26-request immediate versus Never crossing $q$ in $(32941/G,32942/G)$. The open range $R_*<R<K/2$ is unclassified. All savings above $R_*$ are below $10^{-15}$. Exact odds keep this counterexample distinct from certainty.

## Interpretation and limits

[Earlier work on this law](../68-synthetic/README.md) priced live and retrospective inputs with access prepaid. Here the option to decline the irreversible fee is the only addition to the fixed live menu. The strongest fixed policy can still learn on each history. [Bellinger et al., §3](https://arxiv.org/pdf/2005.12697#page=3) couple actions and costly measurements. [Tolonen-Weckström, Theorem 5.1](https://arxiv.org/pdf/2508.21731#page=14) studies investment boundaries when investment reveals past information. Our order never recovers skipped signs.

This is synthetic evidence about charging for an information channel. It assumes a known law, exact filtering, no discount, and free computation, switching, memory and outcome delivery. It establishes no general claim about adding neural parameters, learning unknown dynamics or performance on field data.

## Reproduce

Run inside this directory with Python 3.12.3 and NumPy 2.3.5, assertions enabled. Only the interval check needs NumPy. The commands leave the released files intact.

```bash
set -eo pipefail
python -B example.py
python -B plan.py | diff -u seal.json -
python -B replay.py | diff -u results.txt -
python -B continuum.py | diff -u bounds.txt -
```

The [protocol freeze](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/3d9c514fcd6b64963f9af2bdce2b01521f9591da) preceded calculation. The [seal](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/e2712c8f0e90996d9b89c1682bb5250060e87525) preceded replay. Each prior covers 262,144 decision nodes per policy. Replay verifies all maps, then checks all 66 bills against backward values. The interval program also compares them with its independently calculated bounds.

The separate two-request example forces a final use if active. One isolated public arithmetic replication and local raw enumeration agreed on payment probability 1/5 and immediate and delayed bills 8771/6400 and 8751/6400. Here the forced use raises the bill. The 64-request optimizer can decline every use.
