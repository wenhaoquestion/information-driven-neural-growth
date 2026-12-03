# A correct warm anchor that mutable-two weakens and cannot restore

On a possible 192-block path of the registered stationary law, mutable-two incurs **227.72 more nats** than protected-two with a two-block delay. Both start with the correct $+1$ coefficient on the true pair. Five misleading blocks let mutable-two nominate and freshly validate a reduction to $+0.5$. Every later restoration trial favors the original coefficient, but each falls **0.8334 nat short** of the required $\ln 10$. Protected-two keeps the original coefficient throughout. Each additional block of the same final pattern increases the excess by **1.4692 nats**. [Study contract](../BRIEF.md) · [Executable fixture](check_adverse.py)

## An explicit path in the full 265-entry dictionary

Relabel the warm anchor as coordinate 0 and the true pair as $(1,2)$, with product $U$. Each block has 64 valid rows indexed by $i=0,\ldots,63$. For mask $m$ define a signed feature $z(m)=(-1)^{\operatorname{popcount}(i\mathbin{\&}m)}$. Use the following masks in feature order:

~~~
0, 32, 48, 1, 2, 3, 4, 5, 6, 7, 8, 9
~~~

The anchor sign is always positive. Set the exogenous logit to $+0.4$, so the common base logit is $h=1.05$. The true product $U=z(16)$ is balanced. Choose $K\in\{36,44\}$ and set $2Y-1=U F$, where $F=+1$ if $i\bmod16<K/4$ and $F=-1$ otherwise. Exactly $K$ labels agree with $U$. The other 65 pair products are balanced and orthogonal to both $U$ and $2Y-1$. To verify this, a pair’s mask is the XOR of its feature masks. The top two bits for $U$ are 01. For every other pair they are 00, 10 or 11. Multiplication by a function of the low four bits preserves the top-bit pattern of the label character. The checker verifies each inner product directly.

For $B(s)=\log(1+e^s)$ write $C(d)=32[B(h+d)+B(h-d)-2B(h)]$. The block’s realized gain from $dU$ over empty is

$$
d(K-32)-C(d).
$$

The incidence and offset IDs are those of the unfiltered 12-sign dictionary. The rankings of the two relevant IDs are determined by $C(0.5)=1.5312636101$ and $C(1)=6.0620844796$.

| Valid matches $K$ | Gain of ID 47, $+0.5U$, over empty | Gain of ID 48, $+1U$, over empty | Realized advantage of $+1U$ over $+0.5U$ |
|---:|---:|---:|---:|
| 44 | 4.468736 | 5.937916 | +1.469179 |
| 36 | 0.468736 | −2.062084 | −2.530821 |

A different pair $W$ has zero empirical label moment. When added to either $dU$, its linear label term vanishes and the softplus term strictly increases by convexity since $W$ is fair conditional on $U$. The same argument with $d=0$ handles replacing $U$ by an unrelated pair. Negative offsets on $U$ score below the positive ones because $K>32$. Thus the full neighbor scan has no profitable proxy. At the correct anchor the mutable neighborhood has 525 distinct states and the protected neighborhood has 261, including unchanged in each. The checker enumerates them, rounds four-block totals to ten decimals, orders ties by cardinality then tuple, and requires strict improvement. All decisive comparisons have margins far larger than either rounding precision. [Native interface](../prototype/INTERFACE.md)

## Four-block nomination, first release, and subsequent service

All 24 warm blocks have $K=44$. Every arrived warm block favors ID 48, so the EW warm score (rounded to twelve decimals) selects the unique correct anchor under both clocks. Scored issues are numbered 1–192. Issues 1–32 have $K=44$, issues 33–37 have $K=36$, and issues 38–192 have $K=44$. The model can first see a four-block window containing two misleading blocks when issues 31–34 have all arrived. On this window $+0.5U$ has 2.123283 nats less loss than $+1U$. It wins the mutable scan and scores **2.530821 nats** better on the distinct fresh test. The protected scan cannot edit its anchor and opens no test.

| Release lag | Fresh downshift trial | First issue serving $+0.5U$ | First restoration trial | Restoration trials including terminal | Realized mutable minus protected |
|---|---:|---:|---:|---:|---:|
| Two blocks | 36 | 38 | 42 | 76 | +227.722765 |
| One block | 35 | 36 | 41 | 152 | +222.661123 |

Three returning $K=44$ blocks suffice for the four-block history to rank $+1U$ first again. A pending review occupies its full release interval. Subsequent trial blocks each reach only 1.469179 nats of gain, below 2.302585, so no restoration installs. There is one terminal failed trial under each clock. Under prompt release, mutable-two serves its weaker coefficient on two extra misleading blocks, saving 2.530821 nats on each. Under delay two it first serves that coefficient just as the blocks turn favorable to the true term. Numerous small held-forward wins for restoration do not pool across independent review windows.

## Realized excess and generating-law risk

Every prescribed covariate, exogenous-offset and label sequence has positive probability on a finite horizon under the registered ideal IID stationary law, conditional on the designated hidden IDs. The rounded score comparisons and validation tests are strict. Extending the same path by any finite number of final-pattern blocks preserves the failure and each such extension still has positive probability. This construction gives no typical frequency or unconditional long-run mean for the registered seeds.

On the displayed inputs and served paths, scoring each issued forecast against the generating probability $\sigma(1.05+U)$ gives **223.879316** additional nats for mutable-two under delay two and **226.768082** under prompt release. Those are sums of conditional row risks on the exhibited history. Separately, condition only on the history through first installation and draw the *next* full block independently from the actual stationary generator. The incumbent states are fixed for that issue. Averaging the KL from $\sigma(h+U)$ to $\sigma(h+0.5U)$ across all four $h$ values and both $U$ signs gives **1.558185** expected additional nats on that next block. The adverse conclusion therefore includes a genuinely out-of-sample conditional cost after the bad edit.

## If the warm anchor is empty

Empty commissioning produces a different comparison. Mutable-two still has two editable slots, while protected-two has just one residual slot. A separate four-sign fixture repeats the full cube four times per 64-row block with $q=0.5$. During warm-up two copies of each input have each label, so empty wins. Twelve subsequent blocks have labels exactly matching $z_0z_1$. In twelve more blocks labels agree with the sign of $z_0z_1-z_2z_3$, with two successes in four copies whenever that sum vanishes. Both arms acquire $+z_0z_1$. Mutable-two later also installs $-z_2z_3$, reaching the two full-strength terms at scored issue 19 under delay two and 17 under prompt release. Protected-two finishes with one term. Realized mutable-minus-protected loss is **−71.704170** and **−91.316854** nats respectively. This two-stage fixture illustrates the empty-anchor rule and is separate from the stationary counterexample. [Fixture and chronology](check_adverse.py)

The independent replay matched the native `EditHead` on both fixtures and both clocks, including warm commissioning, every history window and winner, the full IDs of served and proposed states, issued and shadow probabilities, validation gains, and actual effective issue dates. [Production implementation](../prototype/edit_head.py)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_14/theory/check_adverse.py --prototype
~~~
