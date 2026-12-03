# Bounded independent check of the M15 source

Reviewed `family_fine.md` analytically on 2026-10-25. No numerical
evaluation, enumeration program, old-round write, or source alteration
was used. The check covers legality, every pair, the unrestricted flat
benchmarks, actual adjacent prices, the M15 hypotheses, and the lower
bound for arbitrary noncontiguous at-most full chains.

**Verdict:** the family proves the claimed Theta(L^(1/3)) normalized
separation and disproves the proposed cube/log bound in the stated M15
subclass. No correction to the family or its main proof was needed.

## 1. Original masses and entropy

Put L=b^3, w=exp(-L), E=exp(b^2). The source has

    m=(sqrt(w), w, w, wE/b^2, w, 1-sqrt(w)-3w-wE/b^2),
    x=(w^2, b^(-2), 1-b^(-1), 1-E^(-1), 1-E^(-2), 1-w^2).

For all sufficiently large real b, m_6 tends to one, m_4/w=E/b^2
tends to infinity, and m_1/w tends to infinity. Consequently the
minimum original mass is exactly gamma=w. All masses are positive,
all means are strictly increasing and interior, and x_2<1/2<x_3.
Thus the task's actual L is exactly b^3, with no extra normalization
or substitution of an aggregate mass.

The individual entropy scales are

    H_1=O(w^(5/2)L),
    H_2=w(2 log b+1+o(1))/b^2,
    H_3=w(log b+1+o(1))/b,
    H_4=w(1+b^(-2)+o(b^(-2))),
    H_5=O(wE^(-2)b^2),
    H_6=O(w^2 L).

In particular H_0=(1+o(1))w. Retaining H_4 is essential; dropping
this intrinsic entropy would change both U_4 and U_5.

## 2. All fifteen pair calculations

For a nearly pure merged cell, write z for its minority-label mass
and M for its total mass. The expansion

    R=z[log(M/z)+1]+O(z^2/M)

is valid in every unequal-mass tail calculation below. Subtracting
the two intrinsic entropies gives the stated Jensen gaps. Equal-mass
pairs tending to opposite labels are evaluated directly at their
limiting mean.

| Pair | Check of d_ij |
|---|---|
| 12 | z=w/b^2+o(w/b^2), M~sqrt(w); d_12~wb/2. |
| 13 | one mass ~w against M~sqrt(w); d_13~wb^3/2. |
| 14 | one mass ~m_4 against M~sqrt(w); log(M/m_4)=b^3/2-b^2+2log b+o(1), hence d_14~wbE/2. |
| 15 | one mass ~w against M~sqrt(w); d_15~wb^3/2. |
| 16 | zero mass ~sqrt(w), M~1; d_16~b^3 sqrt(w)/2. |
| 23 | two masses w tending to opposite labels; d_23~2w log 2. |
| 24 | its zero mass is exactly w: w(1-b^(-2))+w/b^2; M~wE/b^2, so d_24~wb^2. |
| 25 | two masses w tending to opposite labels; d_25~2w log 2. |
| 26 | zero mass ~w, M~1; d_26~wb^3. |
| 34 | zero mass=w/b+w/b^2 and M~wE/b^2; d_34~wb. |
| 35 | zero mass~w/b and M=2w; subtraction of H_3 leaves d_35~(w/b)log 2. |
| 36 | zero mass~w/b, M~1; d_36~wb^2. |
| 45 | adding mass w to m_4 changes its tail entropy by o(w), so d_45=o(w). |
| 46 | zero mass=w/b^2+o(w/b^2), M~1; d_46~wb. |
| 56 | zero mass~wE^(-2), M~1; its gap is O(wE^(-2)L)=o(w). |

These fifteen calculations agree with the file. The pair 14 and pair
16 scales are both much larger than wb^3. Every pair outside

    E_cheap={23,25,35,45,56}

has TOTAL pair risk at least (1/2+o(1))wb, uniformly over that finite
set. The smallest such leading scale is pair 12. Pair containment is
legitimate for every noncontiguous cell because merged TOTAL entropy
cannot decrease when additional positive-mass atoms are included.

The needed group calculations are also consistent:

    R_456~wb, R_345~wb, R_3456~wb^2, R_23456~wb^3,
    R_235~(3log 3-2log 2)w.

For the first four, their zero masses are respectively asymptotic to
w/b^2, w/b, w/b, and w, and their total masses are respectively
asymptotic to 1, m_4, 1, and 1. For 235 the total mass is 3w and its
label masses tend to w and 2w.

## 3. Complete unrestricted flat censuses

Let c=1+2log 2. The flat values are

    U_5~w, U_4~cw, U_3~wb, U_2~wb^2.

For U_5, H_0 is a universal lower bound and retaining 56 attains it
to leading order.

An exact-four partition has shape 2+2+1+1 or 3+1+1+1. If it avoids
all pairs outside E_cheap, its disjoint pair choices are only
23 together with 45, or 23 together with 56. The only three-clique
of E_cheap is 235. Thus all O(w) exact-four partitions are exactly

    A=1|23|45|6, B=1|23|4|56, C=1|235|4|6.

The first two have leading cost cw. The third has leading cost
(1+3log 3-2log 2)w, larger by log(27/16)w. This accounts for the
noncontiguous C and for every extra cheap edge 25 and 35.

For U_3, exclude pairs

    13,14,15,16,24,26,36,

each of which has risk much larger than wb. If the cell containing
1 is 12, the remaining bipartitions are exactly

    3|456, 34|56, 35|46, 345|6.

Every resulting three-cell risk is (3/2+o(1))wb. If 1 is singleton,
the only allowable partitions are

    1|23|456, 1|235|46,

both of cost (1+o(1))wb. These six possibilities exhaust all exact
three-cell partitions at O(wb) scale, including noncontiguous ones.

For U_2, avoiding the pairs 13,14,15,16,26 forces the cell containing
1 to be 12: taking 1 alone would leave 26 in the other cell. The
unique partition at O(wb^2) scale is therefore 12|3456. Its risk is
(1+o(1))wb^2. All competitors have risk at least
(1/2+o(1))wb^3. There is no missing lower-cost noncontiguous competitor.

At-most flat partitions can be split to their capacity without
increasing risk. The means are distinct, so a nonsingleton cell can
in fact be split with strict improvement. The exact-capacity censuses
therefore establish the true at-most flat values as well.

## 4. The adjacent denominator and actual M15 assumptions

The interval S_4=B=1|23|4|56 refining S_3=1|23|456 gives
tau_34<=1+o(1). Refining B to the five-cell partition retaining 56
gives tau_45<=1+o(1). Both adjacent prices are at least one, so both
tend to one.

The matching 12|34|56 refining 12|3456 gives tau_23<=3/2+o(1).
For a matching lower bound, any bounded-price third layer must be
one of the six partitions in Section 3. The four containing cell 12
already have third-layer ratio 3/2+o(1). For either of the other two,
every coarse two-cell ancestor either keeps 1 singleton and merges
23456, or joins 1 to a cell containing 3, 4, 5, or 6. Its second-layer
ratio then diverges. Thus tau_23 tends to 3/2 and T tends to 3/2.

This also checks the actual thresholds rather than replacing them
by a convenient constant:

* t=2T tends to 3;
* both matching 2/3 witness ratios are eventually below t;
* both actual S_3/S_4 witness ratios are eventually below t;
* rho_23/U_5 tends to c<3, so rho_23<=tU_5 eventually;
* C_4(P_3)~wb/2, so C_4(P_3)>2tU_4 eventually.

All these comparisons have fixed limiting margins, apart from the
last which diverges. Hence one sufficiently large lower cutoff on b
ensures all of them simultaneously.

## 5. Full-chain lower bound: no hidden ancestry restriction

Consider any deterministic noncontiguous at-most 2/3/4/5 chain with
price below b/16. Its capacity-four risk is below

    (c/16+o(1))wb < wb/4.

Every pair outside E_cheap has risk greater than wb/4 eventually,
so none occurs in this fourth layer. Moreover a fourth layer with at
most three cells has risk at least U_3~wb, which is impossible.
It follows that the fourth layer is exactly A, B, or C above.

Now examine any at-most-two ancestor. If 1 is singleton, the other
cell is 23456 and has risk ~wb^3. If 1 is not singleton, ancestry
forces it to join a whole cell of A, B, or C. Every such cell other
than {1} contains at least one of 3,4,5,6; atom 2 is never alone in
A, B, or C. Therefore the ancestor contains pair 13,14,15, or16,
with risk at least (1/2+o(1))wb^3. A one-cell ancestor satisfies the
same lower bound. Dividing by actual U_2~wb^2 contradicts price<b/16.

This argument uses neither a fixed fine pair nor a fixed third layer.
It explicitly handles every at-most coarse layer. No exactification
of the whole hierarchy is required to obtain the lower bound, so
there is no potential dependence on a forced padding convention.

The matching upper chain is

    12|3456 <- 12|34|56 <- 12|3|4|56 <- 1|2|3|4|56.

Its actual ratios in capacity order 2,3,4,5 are

    1+o(1), 3/2+o(1), (1/(2c)+o(1))b, 1+o(1).

Thus the claimed Theta(b) full price follows, using one actual chain
and all four actual denominators.

## 6. Mass-floor conclusion and consistency

For every sufficiently small gamma, take the real parameter
b=[log(1/gamma)]^(1/3). The source then has exact minimum mass gamma.
Since T<=2 eventually and tau>=b/16, it gives the finite lower bound

    tau/T >= [log(1/gamma)]^(1/3)/32.

Its ratio to [1+L/log(e+L)]^(1/3) diverges. This is a strict
disproof of the proposed universal constant for the expanded M15
subclass, not just a failure of one chosen hierarchy.

There is no conflict with the positive opposite-side lemmas in
`opposite_bridge.md`: on this family, the three four-cell shapes
1|2|345|6, 1|2|3|456, and 12|3|45|6 all have cost of order wb and
are not affordable at the actual tU_4=Theta(w) budget. The actual
cheap interval middle is 1|23|4|56, in the other branch.

No numerical runs were made. This check certifies the internal
mathematical argument only, not a global upper bound, a sharp
constant, external originality, or training benefits.
