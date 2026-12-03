# The price of skipping two refinements on nine rows

There is an explicit family in the original nine-row domain on which one nested chain is asymptotically optimal at **every** capacity, yet the cheapest chain forced to keep the same partition at capacities five, six and seven has price asymptotic to half the family parameter. This family establishes the necessity of an order-\(B\) allowance for that restriction. The question of a universal upper constant over the entire domain remains open. [Original question](../../pivot_20261024/M_mainline_theory/round103_five_cell_hold_full_chain/QUESTION.md)

## Definitions and theorem

A cell whose joint label masses are $x$ contributes $F(x)=\sum_{a:x_a>0} x_a\ln(\|x\|_1/x_a)$. A partition's cost $R$ is the sum over its cells. $U_k$ minimizes $R$ over all deterministic partitions with at most $k$ cells. $H$ is the cost of all singletons. For capacities 2 through 8, a chain must refine its previous partition, and its price is the largest $R(P_k)/U_k$. Let $\tau$ be the minimum chain price, $T$ the maximum of the six separately optimized adjacent-pair prices, and $\tau_h$ the chain optimum with $P_5=P_6=P_7$. The parameter $B=\sqrt{1+\ln(1/\gamma)}$ uses the declared minimum row mass. The domain D8 requires $BH<U_4<B^2H$ and $U_7>U_4/B\ge U_8>0$.

**Theorem.** Write $\lambda=\ln2$, $b=\sqrt{2\lambda}$. There are positive rational row masses and rational four-label posteriors, on nine named rows, such that as integer $t\to\infty$,
$$
T\to1,\qquad \tau\to1,\qquad \tau_h\sim t/2,\qquad
\frac{\tau_h}{TB}\longrightarrow\frac{1}{2b}\simeq0.42466.
$$
All sufficiently late members lie in D8. In particular, no bound of order $o(B)T$ holds there for this restricted class of chains.

## The source

Take $t\ge 4$, $n=t^2$, $m=2^{-n}$, $w=(1,1,1,4/t)$ and $S=\sum_iw_i$. Four pure anchors of equal mass $A=(1-mS-m^2)/4$ have distinct labels. Satellite $i$ has mass $mw_i$ and label probabilities $1-1/n$ on label $i$ and $1/n$ on the next cyclic label. The ninth row has mass $m^2$ and uniform posterior. Set $\gamma=m^2/2$. Every row meets that lower bound. Thus $B^2=1+(2n+1)\lambda$ and $B/t\to b$. With $h$ the binary entropy,
$$
H=mS h(1/n)+m^2\ln4 \sim 6m\ln(t)/t^2.
$$

## The entire menu at capacities four through seven

Let $L_s$ be the sum of the smallest $4-s$ entries of $w$. For each $0\le s\le3$,
$$
U_{4+s}=m\lambda L_s+O\!\left(m\frac{\ln t}{t^2}\right).
\tag{1}
$$
The absolute error is $o(m/t)$, which also controls the relative error when only the light satellite remains.

For the upper bound, separate the four anchors. Isolate the $s$ largest satellites and assign the others to their own anchors. Attach the uniform row to one fixed anchor for the entire construction. Without the uniform row, an anchor plus its own satellite has mass $M=A+mw_i$ and only one off-color mass $d=mw_i/n$. Its cost is between $d\ln(M/d)$ and $d\ln(M/d)+d$. Since $\ln(1/m)=n\lambda$, $4/t\le w_i\le1$, and $M$ stays bounded away from zero, this is $mw_i\lambda+O(mw_i\ln(t)/n)$. A released satellite contributes $mw_i h(1/n)$. Adding the uniform row increases the total cost by $O(nm^2)$. Its added internal entropy is $m^2\ln4$, and the extra mixing cost is at most the binary entropy of the source-of-origin indicator times the enlarged cell mass. In detail the latter is at most $m^2[1+\ln(1/m^2)]$. These estimates give the upper side of (1).

For the lower bound, each summand $F$ is coordinatewise nondecreasing and superadditive. The first property follows from its derivative $\ln(\|x\|_1/x_a)\ge0$ and continuity; the second from concavity and positive homogeneity. A cell containing two different anchors costs at least $2A\ln2$. The exhibited $O(m)$ price in raw risk rules out such an optimum for large $t$. There are exactly four anchor-containing cells, leaving at most $s$ cells without an anchor.

In any anchor-containing cell, every off-anchor label has joint mass at most $mS+m^2\le5m$, while the cell mass is at least $A\ge1/8$ eventually. Thus the entropy terms for off-anchor labels pay at least $n\lambda-\ln40$ per unit of off-anchor mass. Each satellite assigned to that cell contributes at least $mw_i/n$ in off-anchor mass. This statement also covers assignment to a different anchor, including the one matching its cyclic tail label. Hence every satellite in an anchored cell pays at least $mw_i(\lambda-\ln40/n)$.

In each anchorless cell, discard the uniform row if present and discard each satellite's off-color component using coordinatewise monotonicity. Its remaining satellite masses are $(1-1/n)mw_i$ on distinct labels. In a nonempty group of satellites, select one heaviest. Every other satellite has at most half the retained mass and contributes at least $(1-1/n)mw_i\ln2$ to the entropy. At most $s$ satellites escape charging across all such cells. Their total weight is at most the sum of the $s$ largest weights. Combining all cells gives at least $m\lambda L_s-O(m/n)$. Empty groups, ties, unused capacities and all assignments of the named rows are covered.

## Early and final capacities, and one compatible chain

Dropping all non-anchor contributions gives a lower bound at capacities two and three. For four equal distinct pure labels the minimum is attained by anchor group sizes $(2,2)$ at capacity two and $(2,1,1)$ at capacity three, by minimizing $\sum_g A|g|\ln |g|$ over the possible sizes. These groupings can be nested. Their costs tend to $\ln2$ and $(\ln2)/2$. Put every satellite with its own anchor and the uniform row with the fixed anchor. The two costs have the same limits by continuity. Then separate all four anchors at capacity four and release the three heavy satellites, one per stage, at five through seven. Release the light satellite at eight. That last partition costs at most $H+O(nm^2)$ because only one anchor and the uniform row remain together. Since $U_8\ge H$, we have $U_8\sim H$.

Consequently $U_4\sim3m\lambda$, $U_5\sim2m\lambda$, $U_6\sim m\lambda$, and $U_7\sim4m\lambda/t$. The single chain just constructed attains all seven optimal risks to relative $1+o(1)$. Therefore $1\le T\le\tau\le1+o(1)$. The four D8 comparisons follow from $BH/U_4\to0$, $B^2H/U_4\to\infty$, $U_7/(U_4/B)\to4b/3>1$, and $U_8/(U_4/B)\to0$.

## What the two skipped refinements cost

Every held chain has $|P_7|=|P_5|\le5$, hence its seventh-stage price is at least $U_5/U_7\sim t/2$. For the matching upper bound, use the displayed free chain through capacity five, keep that partition at six and seven, then jump directly to its compatible eight-cell descendant. Among the repeated stages the smallest denominator is $U_7$. All other stages cost $1+o(1)$ in relative units. This proves the theorem.

**Consequence for a universal coefficient.** Replace the light satellite's weight $4/t$ by $d/t$, with an arbitrary fixed rational $d>3/b$. Use sufficiently large integer $t$ so this weight is at most 1. In (1) the smallest weight is now $d/t$, and the absolute error stays $O_d(m\ln(t)/t^2)$. The arguments only used that one weight is of order $1/t$; the bound on $\ln(n/w_i)$ now has a constant depending on $d$. Thus $U_7\sim d m\lambda/t$, $U_5\sim2m\lambda$, and $U_7/(U_4/B)\to db/3>1$. The other strict domain comparisons and the free chain follow as before. Consequently
$$
\lim_{t\to\infty}\frac{\tau_h}{TB}=\frac{2}{db}.
$$
If a single finite $C$ satisfies $\tau_h\le CTB$ on all of D8, it must dominate this limit for every such rational $d$. Rationals can approach $3/b$ from above, hence **$C\ge 2/3$**. This consequence takes a supremum over admissible families and never invokes the excluded boundary $U_7=U_4/B$. The numerical follow-up used $d=4$ only.

This family eventually has $U_2\ge B U_4$ and so also lies in a branch where M103 gave a $99TB$ held-chain upper bound. M100 used four anchors, two large satellites, two small satellites and a rare pool for a different purpose. The separation here concerns the best free and held chains on the *same* family. It gives a finite positive lower bound on the coefficient in a possible universal upper bound. [M103 upper branches](../../pivot_20261024/M_mainline_theory/round103_five_cell_hold_full_chain/THEORY.md) · [M100 precursor, §4](../../pivot_20261024/M_mainline_theory/round100_fixed_residual_domain_feasibility/existence_note.md)

The initial finite grid was specified before its results. This parameterized family was chosen after examining that grid. The proof covers its entire tail analytically. Two collaborators checked the partition lower bound, one also using the fact that the four anchors and three heavy satellites must occupy separate cells at capacity seven. These were internal technical checks. [Design](DESIGN_ZH.md) · [Numerical evidence](NUMERICS_EN.md)
