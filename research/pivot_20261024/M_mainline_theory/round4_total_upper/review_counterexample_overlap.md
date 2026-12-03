# Independent overlap and escape review of the new counterexample

Verdict: the [alternating family](counterexample_draft.md) has no noncontiguous-cell, triple-cell, different-refinement, or at-most-capacity escape. Its exact asymptotic total hierarchy price is

    tau ~ [1/(2+2 log 2)] sqrt(L/log L).

This is an independent symbolic check of the family supplied by the adversarial agent, with no numerical experiments or parameter search.

## Family and two total risks

Use ordered vertices A,B,C,D,E,F, masses (a,v,w,w,v,a), and posteriors (epsilon,eta,delta,1-delta,1-eta,1-epsilon), where

    w=e^(-L), v=wL, epsilon=w^2, eta=L^(-2),
    delta=(L log L)^(-1/2), a=(1-2v-2w)/2.

For all sufficiently large L the posterior values are distinct interior probabilities and the minimum mass is gamma=w, so L=log(1/gamma).

Put Q=A|BC|DE|F and P=AB|CD|EF. For binary entropy h with natural logarithms, the exact fine-pair centroid is z=(L^(-1)+delta)/(L+1). Hence

    B_Q = 2a h(epsilon)+2(v+w)h(z)
        ~ 3w sqrt(log L/L),

    A_P = 2(a+v)h((a epsilon+v eta)/(a+v))+2w log 2
        ~ c0 w,                 c0=2+2 log 2.

These are total risks, not excess risks. The baseline is retained in both.

## Pair certificate

The following table lists all thirteen pairs except BC and DE. Entries are excess Jensen costs J; reflection groups pairs with exactly equal costs.

| Pair or reflected pair | Asymptotic J |
| --- | --- |
| AB, EF | w |
| AC, DF | w delta L |
| AD, CF | w L |
| AE, BF | w L^2 |
| AF | log 2 |
| BD, CE | w log L |
| BE | 2w L log 2 |
| CD | 2w log 2 |

These follow directly from h(x)=x log(1/x)+x+O(x^2). Thus the minimum forbidden-pair cost is (1+o(1))w. Every nonadjacent pair has cost omega(w).

For any arbitrary cell S containing a pair i,j, the exact merge decomposition gives D(S)>=J(i,j). Consequently:

* A partition with no forbidden pair can contain only singletons and the matching edges BC,DE. At most four cells force both edges to be used, giving exactly Q. Every other fine partition has total risk at least (1+o(1))w. Since B_Q=o(w), Q is the unique fine optimum eventually.
* A partition with no nonadjacent pair can contain only singletons and adjacent pairs. At most three cells force three disjoint pairs covering the path. Its unique perfect matching is AB,CD,EF, giving exactly P. Every other coarse partition has total risk omega(w), whereas A_P is order w. Thus P is the unique coarse optimum eventually.

Both arguments cover fewer-than-capacity partitions and noncontiguous cells. Every triple necessarily contains a forbidden pair in the first argument and a nonadjacent pair in the second.

## Coarsening certificate and exact constant

The four Q cells have masses (a,v+w,v+w,a) and centroids (epsilon,z,1-z,1-epsilon). Their six pair-merge increments are:

| Merged Q cells | Increment asymptotic |
| --- | --- |
| A with BC; DE with F | w delta L |
| BC with DE | 2w L log 2 |
| A with DE; BC with F | w L^2 |
| A with F | log 2 |

Every at-most-three-cell coarsening merges at least two Q cells, so its increment is at least the smallest row. Merging the first or last adjacent pair attains that minimum; the other two Q cells stay separate. Since B_Q=o(w delta L), the minimum coarse total risk among coarsenings of Q is asymptotic to w delta L.

For every hierarchy whose fine partition differs from Q, the fine ratio is at least

    [(1+o(1))w]/B_Q
      = (1/3+o(1)) sqrt(L/log L).

For a hierarchy retaining Q, the best coarse ratio is

    [w delta L (1+o(1))]/A_P
      = (1/c0+o(1)) sqrt(L/log L).

Because c0=2+2 log 2>3, the latter branch is strictly better eventually. It is attained by Q and either endpoint pair coarsening, and its fine ratio is exactly one. This proves the displayed exact asymptotic price. In particular, splitting the middle CD pair of P does not escape: that refinement retains both AB and EF costs, each asymptotic to w.

The result exceeds every fixed multiple of L^(1/4), since L^(1/4)/sqrt(log L) tends to infinity. It does not establish the general sharp envelope; the inherited upper order remains O(sqrt L).
