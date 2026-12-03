# M13: the depleted two-atom side does not force a quartic bridge

P09-M13-MATCHING-BRIDGE, 2026-10-25. Pure analysis; numerical and training runs remain zero. This note addresses the prioritized branch: a genuine matching 2/3 witness, an affordable four-cell refinement, and a cheap cross-half pair 23 crossing the two-cell ancestor.

**Outcome.** The hoped-for universal quarter-power repair is false even in this branch. The new unequal-mass family checked in [family_fine.md](family_fine.md) has T tending to 2 and full price asymptotic to (2/5)b, while its true logarithmic mass floor is asymptotic to 4b^3 log b. The failure is unrestricted over all output hierarchies. The calculations below identify precisely why the two-atom depletion certificate cannot be transferred to the four-atom side.

## 1. The actual matching certificate and affordable fine pair

Use the source of family_fine.md, with q=log b, L=4b^3q, w=exp(-L), original minimum mass gamma=w/q, and actual ell=log(1/gamma)=L+log q. Its relevant actual flat totals are

\[
U_2\sim wb^3,\quad U_3\sim4wb,\quad
U_4\sim wb,\quad U_5\sim\tfrac52w.
\]

The required witness and its best four-cell refinement are

\[
P_2=12\mid3456,\qquad
P_3=12\mid34\mid56,\qquad
P_4=12\mid34\mid5\mid6.
\tag{1}
\]

Their normalized risks tend to 2,1,2 respectively. The matching P3 is the unique flat three-cell optimum, but P2 is an inexpensive actual witness rather than the flat optimum; the latter is 123|456. The adjacent prices satisfy T->2, so t=2T->4, and all required witness bounds hold eventually.

Moreover

\[
C_4(P_3)\sim2wb\leq2tU_4
\]

for all sufficiently large b. Thus this is the cheap-middle branch, not an obstruction created by insisting on an unaffordable four-cell refinement.

The independent fine witness retains e=23. Its exact-five total is rho(23)=U5, and its exact-four parent is the flat partition 1|23|45|6. The pair crosses the matching ancestor P2 and satisfies x2<1/2=x3. All conditions targeted in the dispatch therefore hold.

## 2. Exact receiving-label scales for the two relabelings

For the actual chain (1), the fine receiver cells adjacent to e are C_L=12 and C_R=34. In the notation of the accepted M12 relabeling theorem, let

\[
Z_L=m_1x_1+m_2x_2,
\qquad Z_R=m_3(1-x_3)+m_4(1-x_4),
\]

\[
A=m_2(1-x_2),\qquad B=m_3x_3.
\]

The frozen source gives

\[
\begin{aligned}
Z_L&=m_1w^2+\frac{w}{2b^2q}
\sim\frac{w}{2b^2q},\\
Z_R&=\frac{w}{2q}+\frac{w}{2bq}
\sim\frac{w}{2q},\\
A&=\frac{wb}{q}\left(1-\frac1{2b^3}\right)
\sim\frac{wb}{q},\\
B&=\frac{w}{2q}.
\end{aligned}
\tag{2}
\]

Hence the two multiplicative transfer parameters are

\[
\boxed{A/Z_R\sim2b,\qquad B/Z_L\sim b^2.}
\tag{3}
\]

The simultaneous relabeling theorem remains valid: it yields an order-b complete-chain upper bound here. What fails is the additional inference that one of these directions must have quarter-power cost in the true mass parameter.

The pair's smaller endpoint label mass is B, not A:

\[
B\sim w/(2q),\qquad A/B\sim2b,
\qquad\rho(23)\sim\tfrac52w.
\]

Thus the small-fine-budget certificate goes to the LEFT receiver. For large b, A/rho(23) tends to infinity, whereas B/rho(23) is asymptotic to 1/(5q). The cheap pair may therefore have strongly unequal relevant endpoint label masses even though it is the uniquely best fine pair.

## 3. The left side is strongly depleted but has only two atoms

The certified left receiver obeys

\[
\frac{Z_L}{\rho(23)}\sim\frac{1}{5b^2q}.
\tag{4}
\]

It is much more depleted than an inverse-b bound. However, it contains only original atoms 1 and 2; there cannot be a four-atom same-half guard on that side ending at endpoint 2. Small receiving mass does not supply missing original atoms.

Nor can this depletion be assigned to an ancestor or to the opposite side. The actual right receiving mass satisfies instead

\[
\frac{Z_R}{\rho(23)}\sim\frac1{5q}.
\tag{5}
\]

Since b/q tends to infinity, (5) is not O(1/b). This is an explicit lawful source calculation, not merely a warning about a potentially missing implication.

## 4. Four right-side atoms with expensive edges have only logarithmic depletion

The original atoms G={3,4,5,6} all lie in the right posterior half, including x3=1/2 at its boundary. Their intrinsic entropy and total minority-zero mass are

\[
H_G=H_3+H_4+H_5+H_6\sim2w,
\]

\[
Z_G=\frac{w}{2q}+\frac{w}{2bq}+\frac{w}{2b^2q}+m_6w^2
\sim\frac{w}{2q}.
\]

Thus

\[
\boxed{Z_G/H_G\sim\frac1{4\log b},}
\tag{6}
\]

not an inverse-b depletion. Their three successive pair TOTAL risks are

\[
R(34)\sim bw,\qquad R(45)\sim bw,\qquad R(56)\sim2bw.
\tag{7}
\]

The combined right-side risk is

\[
R(3456)\sim2wb^3.
\tag{8}
\]

Equations (6)–(8) fit the accepted entropy product and minority-amplification bounds. Three expensive links force a cubic risk amplification, while the available depletion supplies only the logarithmic factor q. The actual mass scale ell~4b^3q is consistent with those bounds. It does not supply the extra factor b required by the conditional quartic conclusion.

One can state this directly at the original graph thresholds. Set r=b/20 and use the actual t=2T. Then eventually tau2345>rt, since tau2345~(2/5)b and t->4. Also tU5~10w, so

\[
rtU_5\sim\tfrac12bw.
\]

All three right-side pair edges in (7) are absent from E_(rt) eventually. Thus the expensive four-atom guard really exists on the right. Nevertheless its minority mass divided by tU5 is asymptotic to 1/(20q), not O(1/(r-2)). The left receiver is depleted but lacks four atoms. The two hypotheses of the conditional quartic bridge occur on different sides and cannot be combined.

## 5. Arbitrary layer changes cannot restore the proposed rate

The preceding quantities describe the mechanism, but the negative result does not rest on failure of the named relabelings. The unrestricted proof in family_fine.md covers every exact chain and, by compatible exactification, every at-most chain:

- If the exact-five layer keeps any pair other than 23, its risk ratio is at least (2/5-o(1))b.
- If it keeps 23, every three-cell ancestor retaining that pair has risk at least (2-o(1))wb^2. Since U3~4wb, that layer's ratio is at least (1/2-o(1))b.

These alternatives include every noncontiguous output partition and permit changing all four original witnesses. A matching-order actual chain is

\[
12\mid3456
\ \longleftarrow\ 12\mid34\mid56
\ \longleftarrow\ 12\mid34\mid5\mid6
\ \longleftarrow\ 1\mid2\mid34\mid5\mid6,
\]

with normalized risks tending to 2,1,2 and asymptotic to (2/5)b at level five. Therefore

\[
\tau_{2345}\sim\frac25b,
\qquad \tau_{2345}/T\sim b/5.
\]

Finally ell=4b^3 log b+log log b, so

\[
\frac{\tau_{2345}}{T(1+\ell)^{1/4}}
\sim\frac1{5\,4^{1/4}}
\left(\frac b{\log b}\right)^{1/4}\longrightarrow\infty.
\]

The proposed quarter-power upper bound is therefore false within the exact matching-witness subclass and in the general six-state model. The stronger lower rate is of order (ell/log ell)^(1/3); no matching universal upper rate is asserted.

## 6. Scope and cost

The earlier M12 relabeling and conditional product lemmas remain valid with their stated hypotheses. This example disproves the hoped-for additional structural implication: a certified depleted two-atom side need not admit a cheap quarter-power repair, and it need not force inverse-r depletion on the opposite four-atom guard. Cheap pair endpoints need not have comparable label masses.

The detailed source, pair, flat-denominator, adjacent-price, retained-pair, and mass-floor checks are preserved in family_fine.md. No numerical run, parameter scan, old-proof re-audit, other-line write, or new/contacted user chat was performed. The result does not certify external originality or a neural-network training/compute advantage.
