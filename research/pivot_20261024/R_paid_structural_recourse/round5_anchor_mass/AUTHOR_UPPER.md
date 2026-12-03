# R5 upper-route note: entropy envelopes and the missing displacement charge

P09-R5-ANCHOR-MASS-AMORTIZATION. Analytic author exploration; no formal independent review.

## 1. Outcome and scope

No absolute bound on `C_anchor` is proved in this note. No source-certified counterexample to such a bound is proved either. In particular, this note does not improve the accepted general-N linear mass bound, and it does not present a source-parameter bound as a general-N sublinear theorem.

The proved auxiliary facts are two elementary TOTAL-risk envelopes, including an entropy-weighted atom-mass envelope. They restrict the number of halving anchors for sources with controlled atom masses. They do not control the ordered injection cost of an anchor transition. Section 4 states two precise sufficient displacement estimates and proves their amortization, while marking the estimates themselves as unproved. This separates the part of the proposed potential argument that is valid from its missing scientific step.

Read: R5 QUESTION.md and OPERATION_PROTOCOL.md; accepted R4 THEORY.md, AUTHOR_EPOCH.md, AUTHOR_LOWER.md, and COORDINATOR_ACCEPTANCE.md. The live `research/continuous_20261012/STOP.json` was absent at intake and before writing. Only this author file is written. Scientific numerical evaluations, scans, simulations, training, installations, uploads, and external searches: all zero.

## 2. A Bayes-threshold envelope for the original TOTAL optimum

Let

\[
H_0=\sum_i m_i h(x_i),\qquad
e_i=\min\{x_i,1-x_i\},\qquad e=\sum_i m_i e_i.
\]

Interpret the source as a random atom I and a binary label Y with
`Pr(Y=1 | I=i)=x_i`. Set B=0 for `x_i<=1/2` and B=1 otherwise. This is a deterministic interval partition with at most two nonempty cells. The predictor B has error probability e. Writing `E=1_{Y != B}`, Y is determined by (B,E), and E is determined by (B,Y). Therefore

\[
U_2\le H(Y\mid B)=H(E\mid B)\le H(E)=h(e).
\tag{U1}
\]

If B has only one nonempty cell, this remains an admissible at-most-two competitor for the original benchmark. The accepted intervalization and strict splitting result still supplies an exact two-cell interval optimum; no benchmark is changed here.

Concavity of h between 0 and 1/2, followed by reflection, gives

\[
h(x)\ge 2\log(2)\min\{x,1-x\}.
\]

Since `H0/(2 log 2)<=1/2` and h is increasing on `[0,1/2]`,

\[
\boxed{
U_2\le h(e)\le h\!\left(\frac{H_0}{2\log 2}\right).
}
\tag{U2}
\]

All quantities are original TOTAL entropies; no excess-risk denominator is introduced. The envelope can make U2 small when H0 is small. It does not bound `U2/H0` by an absolute constant: its displayed upper ratio grows logarithmically as H0 tends to zero. In particular, substituting (U2) into the accepted anchor-count estimate does not solve R5.

## 3. An atom-mass envelope and its exact anchor-count consequence

The same threshold partition gives the more informative source-dependent inequality

\[
\boxed{
U_2\le H_0+
\sum_i m_i e_i\left(1+\log\frac1{m_i}\right).
}
\tag{U3}
\]

Here is a direct proof retaining normalization inside each threshold group. In a nonempty left group A, let

\[
s=\sum_{i\in A}m_i,\qquad
t=\sum_{i\in A}m_ix_i,\qquad q=t/s\le1/2.
\]

The Jensen excess of this cell is

\[
s h(q)-\sum_{i\in A}m_i h(x_i)
=\sum_{i\in A}m_i x_i\log\frac{x_i}{q}
+\sum_{i\in A}m_i(1-x_i)\log\frac{1-x_i}{1-q}.
\tag{U4}
\]

For every i in A, `q >= m_i x_i/s`, so the first sum is at most
`sum_{i in A} m_i x_i log(s/m_i)`. Since `1-x_i<=1`, the second sum is at most

\[
-(s-t)\log(1-q)
=-s(1-q)\log(1-q)\le sq=t.
\]

The last inequality follows from `-(1-q) log(1-q)<=q`. Thus the excess in A is at most

\[
\sum_{i\in A}m_i x_i\left(1+\log\frac{s}{m_i}\right)
\le\sum_{i\in A}m_i e_i\left(1+\log\frac1{m_i}\right).
\]

Reflecting `x -> 1-x` proves the analogous bound on the right group. Summing the nonempty groups and using their risk as a feasible at-most-two competitor proves (U3).

Define the intrinsic-entropy-weighted log inverse mass

\[
W_H=\frac{\sum_i m_i h(x_i)\log(1/m_i)}{H_0},
\qquad m_{\min}=\min_i m_i>0.
\]

The pointwise inequality used for (U2) now implies

\[
\boxed{
\frac{U_2}{H_0}
\le 1+\frac{1+W_H}{2\log 2}
\le 1+\frac{1+\log(1/m_{\min})}{2\log 2}.
}
\tag{U5}
\]

For the frozen strict-halving anchors, `U_(a_s)<2^{-s} U2` for s>=1, while `U_(a_L)>=H0`. Consequently the accepted loose integer convention yields

\[
\boxed{
L\le\min\left\{
N-3,\left\lfloor
\log_2\!\left(1+\frac{1+W_H}{2\log 2}\right)
\right\rfloor\right\}.
}
\tag{U6}
\]

It is also valid to replace WH by `log(1/m_min)`. For `m_min>=N^{-p}` with fixed p>0, this is `L=O(log log N)`. This last statement concerns a restricted mass class and the number of anchors only. The frozen problem allows masses arbitrarily smaller than any power of N. Moreover, an anchor count does not by itself upper-bound the displacement in each anchor transition. Thus (U6) is an auxiliary parameter envelope, not an R5 mass theorem.

## 4. Two valid amortization calculations, conditional on missing geometry

For clarity, a sufficient endpoint estimate must respect shared middle anchors. One suitable formulation is:

> For every current exact optimum P in O_a, where a is a frozen anchor, there is an exact optimum Q in O_b at its next frozen anchor b, with the claimed upper bound on D(P,Q).

This fixed-current formulation can be applied inductively. It produces one list `P_(a_0),...,P_(a_L)` in which every middle partition is actually shared. A statement only about the independent pair minimum at each epoch would not supply this conclusion.

### 4.1 Absolute-risk power charge

Suppose, for constants K<infinity and alpha>0 independent of the source, the preceding fixed-current assertion held with

\[
D(P,Q)\le K U_a^\alpha.
\tag{U7, unproved}
\]

Then the single recursively selected anchor list would satisfy

\[
C_{\rm anchor}
\le K\sum_{s=0}^{L-1}U_{a_s}^\alpha
\le\frac{K(\log 2)^\alpha}{1-2^{-\alpha}}.
\tag{U8, conditional}
\]

The last inequality uses `U2<=log 2` and the actual strict-halving rule. In particular, a square-root displacement charge would suffice. Formula (U2) does not prove (U7): it controls serving entropy, while D counts displacement through atom mass, even when posteriors are extremely close to an endpoint.

### 4.2 Intrinsic-to-current-risk power charge

Alternatively, suppose the fixed-current assertion held with

\[
D(P,Q)\le K\left(\frac{H_0}{U_a}\right)^\alpha.
\tag{U9, unproved}
\]

For each s<L, the later halving relations and `U_(a_L)>=H0` give
`U_(a_s)>2^{L-s}H0`. Therefore the same recursively selected list would satisfy

\[
C_{\rm anchor}
\le K\sum_{s=0}^{L-1}\left(\frac{H_0}{U_{a_s}}\right)^\alpha
\le\frac{K}{2^\alpha-1}.
\tag{U10, conditional}
\]

This calculation shows why a small ratio H0/Ua, rather than an upper bound on the total number of anchors, could be an effective charge. No version of (U9) is established here, and no numerical evidence is offered for it.

If either missing estimate were eventually proved with the stated shared-current scope, the accepted R4 minimum-injection/early-birth construction would turn the selected list into one complete factor-2 path. Its mass would be the displayed sum of D, with `J<=T`, `S=N-3`, and the accepted buffer and serving-risk accounting. This is a conditional implication only; it is not a new executable path certificate in this note.

## 5. Where the attempted proof stops

1. **A count of risk halvings is not a charge for mass movement.** Equations (U2)-(U6) concern scalar risks. They do not limit the number of old tokens that cross a particular atom in an anchor injection. Multiplying L by a conjectured constant per-epoch charge would insert an unproved geometric lemma.

2. **An atom's intrinsic entropy is not its movement fee.** The fee for crossing atom i is m_i. Its contribution `m_i h(x_i)` can be arbitrarily smaller. A proof charging crossings to H0 must explain why small-entropy atoms are avoided, isolated, or crossed with appropriately small multiplicity; the pointwise entropy bound supplies none of those facts.

3. **The accepted comparison chain is not an amortized certificate.** Its per-stage cheap direction gives the accepted linear upper bound. Keeping only its anchor endpoints reduces the possible charge but does not prove either (U7) or (U9). The unexecuted comparison chain cannot be paid for only through its net entropy change without a further inequality linking that change to token displacement.

4. **Independent endpoint choices do not glue automatically.** Even a sharp bound on each independently optimized pair would leave the shared-middle-anchor requirement unresolved. The conditional statements in Section 4 explicitly retain the fixed-current quantifier.

5. **No failed source family is being claimed.** These are gaps in this attempted proof route. They are not a counterexample to a universal displacement estimate, a failure of the frozen mechanism, or an N-growing lower bound.

## 6. Resource and claim ledger

The only established new calculations in this author note are the auxiliary entropy envelopes and their source-parameter anchor-count consequence. The root's separately developed structural lemmas are not silently imported as proved mass bounds. The original denominators, exact optimal anchor sets, strict first-halving rule, indivisible masses, permanent ordered tokens, and fixed quality factor are unchanged.

Source access, entropy evaluation, exact optimum selection, weighted-envelope evaluation, injection optimization, rejected candidates, report preparation, routing, and storage are separate resources. This note establishes no complexity improvement, training advantage, linear action bound, or external originality claim. Scientific numerical evaluations, scans, simulations, training, and external searches remain zero. Formal independent reviews performed by this author: zero. The absolute `C_anchor` question remains open.
