# Directed merge-increment check and retained lemma verification

2026-10-25. Pure analysis, numerical runs zero.

## Proposed strengthening

The proposed statement was that some flat-four optimum Q satisfies

    Delta(Q) <= c C U5,
    C=(L+1)/log(L+1),

for an absolute constant c. This would have implied a global matched three-level upper bound through the parent's three-chain comparison.

The parent subsequently supplied the pair-exchange agent's explicit counterexample and instructed this search to stop. Its reported parameters are

    w=e^-L, s=sqrt(L), v=w e^s, eta=e^-s/s,
    delta=1/4, epsilon=w^2, a=(1-2v-2w)/2,

with masses (a,v,w,w,v,a) and means
(epsilon,eta,delta,1-delta,1-eta,1-epsilon). The supplied complete counterexample analysis establishes uniqueness of the flat-four optimum and

    U5 ~ (2+2log2)w,
    Delta(Q) ~ delta wL.

At the interface level these imply

    Delta(Q)/(C U5) ~ [delta/(2+2log2)] log L -> infinity.

Thus the strengthening is false if those companion-certificate inputs hold. This note does not duplicate that certificate, claim an independent proof of its flat-optimum uniqueness, or continue a parameter search. The failed strengthening is not used in adversarial.md.

## Narrow verification of the retained compatibility lemma

The conditional result in adversarial.md was independently reread after this failure. No blocking issue was found.

For a left-tail triple x1<=x2<=x3<=t, put lambda=log(L+1), s=log(1/x2)>=lambda. The accepted two-cell tail bound gives

    J12 <= (L+1)(H1+H2)/s.

Evaluating the second merge at x2 gives

    J23 <= m3 x3(s+2) <= (s+2)H3/lambda.

The geometric mean and sqrt((H1+H2)H3)<=sum(H_i)/2 give exactly

    min(J12,J23)
      <= 0.5 sqrt[C(1+2/lambda)] sum(H_i).

The reflected right-tail proof is identical. For three middle centroids, two lie in one closed half interval. On the left half, t<x<=y<=1/2 implies

    J(a,b;x,y) <= b y(lambda+2),
    h(y) >= 2y log2.

Hence the coefficient is exactly (lambda+2)/(2log2). Reflection covers the other half. No mass normalization or equality-of-masses assumption is present.

The chosen first merge stays inside one threshold bucket, and its mean remains in that bucket. Consequently the original threshold partition really is a coarsening of the resulting four-cell partition. If fewer than three buckets are nonempty, splitting along those four cells gives exactly three coarse cells without increasing risk. Thus R4<=(1+B_L)H and R3<=KH belong to one deterministic chain.

Applying the construction to one flat-five optimum and comparing with a complete flat-three-retaining chain gives

    tau345 <= max(sqrtK,1+B_L)=O(sqrtC)

under the stated bucket condition. The only uncovered five-cell bucket cardinalities are (2,2,1), (2,1,2), and (1,2,2). This conditional theorem remains valid despite failure of the stronger global merge-increment lemma.

No further expansion, numerical diagnostic, old-result review, or claim of a global matched order is made here.
