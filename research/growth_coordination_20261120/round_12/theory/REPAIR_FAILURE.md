# Fresh validations can repeatedly install the worse correction

On this stream, the replaceable slot makes **63 swaps** during 192 scored blocks. Every swap wins a fresh 64-row comparison by at least 9.79 nats. Nevertheless, replaceable pays **349.3005 to 381.3006 more nats than permanent on every realization**, with expected excess 365.300545. The excess grows linearly if the stream continues. Both heads use the registered two-block release delay and the same issued base. [Numerical contract](../prototype/API.md) · [Native replay](check_repair_failure.py)

## Stream and decisions

Set \(J=12\), retain all 66 pairs and all four registered offsets, set every input sign to \(+1\), and issue base \(1/2\) on all rows. Every pair has the same product, so the tie order picks \((0,1)\) within each offset class. Starting with the first warm block, repeat the three block types **high, low, high**. On a high block the first 63 labels are ones; on a low block they are zeros. The last label of each block is a new independent fair coin. All labels are valid. Use 24 warm blocks, then number scored blocks \(b=1,2,\ldots\). At issue \(b\), only labels through \(b-2\) have arrived. This is a constructed input and label law for the registered policies.

Both heads open a \(+0.5\) challenge on scored block 1. Its gain on that block is at least 13.5204 nats, so both first serve \(+0.5\) on block 3. Permanent retains that correction. The table gives replaceable's subsequent cycle, where each row is one issue and the challenger, when present, uses only that issue's future labels.

| Scored block modulo 6 | Type | Best historical offset | Served offset | Newly opened challenger |
|---:|---|---:|---:|---|
| 1 | High | +0.5 | +0.5 | None |
| 2 | Low | +0.5 | +0.5 | None |
| 3 | High | +1 | +0.5 | +1 |
| 4 | High | +0.5 | +0.5 | Pending |
| 5 | Low | +0.5 | +1 | +0.5 |
| 0 | High | +1 | +1 | Pending |

Only the two common empty-commissioning issues \(b=1,2\) differ from the served column. On blocks \(3+6r\), the independently settled \(+1\) challenge gains **9.792179 to 10.292179** nats on its high validation block. Two issues later it first serves on a low block. That low block's \(+0.5\) challenge gains **21.207821 to 21.707821** nats, and returns the slot to \(+0.5\) two issues later. The historical score and the fresh test both favor each accepted challenger on their respective data. The forecast comparison reverses on some of the rows reached after installation.

## Why the rankings hold for every coin sequence

Let \(\gamma=2^{-1/4}\), \(W\) be the total discounted valid-row count since the first warm release, and \(h\) its discounted success fraction. With the constant input, the exact score at offset \(d\) is
\[
 S_d=W[d(h-1/2)-\log\cosh(d/2)].
\]
For \(h>1/2\), the boundaries from empty to \(+0.5\), and from \(+0.5\) to \(+1\), are \(0.5618596072\) and \(0.6783694067\). They follow by equating adjacent scores. Negative offsets score below empty.

For reference, first replace each coin by its block type. On an infinite periodic history the success fractions at issue phases \(b\bmod3=1,2,0\) are
\[
 (h_1,h_2,h_0)=
 \frac{(\gamma+\gamma^2,\;1+\gamma^2,\;1+\gamma)}{1+\gamma+\gamma^2}.
\]
The finite history has \(n=22+b\ge23\) released blocks. Its ideal fraction \(h_f\) differs from the infinite-periodic fraction by at most \(\gamma^{23}(\max h_j-\min h_j)/(1-\gamma^{23})<0.002177\). This follows by subtracting the periodic tail of relative mass \(\gamma^n\) and renormalizing. Restoring the random labels gives \((63/64)h_f\le h\le h_f+(1-h_f)/64\). The three corresponding enclosing intervals are \([0.59590,0.61582]\), \([0.65736,0.67728]\), and \([0.70905,0.72897]\). Each lies strictly in the ranking region shown in the table. The winning offset leads every different offset by more than 0.034 nat even using only \(W\ge64\). Rounding each score to twelve decimals preserves these comparisons.

## Served loss

The two policies differ only on blocks \(5+6r,6+6r\), where replaceable serves \(+1\) and permanent serves \(+0.5\). Let \(K\) count successes across these two blocks. The low block has zero or one, and the high block has 63 or 64, so \(63\le K\le65\) and \(E K=64\). Directly subtracting the two Bernoulli log losses gives the six-block excess
\[
 128[\log\cosh(0.5)-\log\cosh(0.25)]+\tfrac12(64-K)
 =11.415642027+\tfrac12(64-K)\ \text{nats}.
\]
Each complete cycle therefore costs between 10.915642 and 11.915643 nats. At 192 blocks there are 32 complete cycles, one shared fill, 32 served swaps to \(+1\), and 31 back to \(+0.5\). The last reverse challenge qualifies at terminal settlement and serves no forecast.

The checker replays both native heads, verifies the discounted scores of all 265 entries, and reconstructs each gain from the original sealed probabilities. Seed 1203 gives **364.800545 excess nats**. Replays with all final-row coins equal to one or zero attain the two endpoints of the finite range. [Run the fixture](check_repair_failure.py)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_12/theory/check_repair_failure.py
~~~
