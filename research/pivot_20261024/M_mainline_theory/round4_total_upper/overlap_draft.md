# M4 overlap reduction: the unique disjoint-edge obstruction

Status: proved structural lemma. It was developed while testing the fourth-root upper conjecture. The later [counterexample](counterexample_draft.md), independently checked in [the overlap review](review_counterexample_overlap.md), disproves that conjecture using the surviving alternating geometry.

This note uses the accepted scalar contiguous-flat and ordered-cell chain lemmas. It introduces no experiments. All flat and hierarchical objectives in the M4 application retain the original total Bayes baseline.

## Setting and notation

Order six distinct scalar posteriors as A<B<C<D<E<F. Choose contiguous flat optima P at capacity three and Q at capacity four. Color the three deleted boundaries of P red (R), and the two deleted boundaries of Q blue (B). Suppose the deleted-edge sets are disjoint and their union is connected. Then the union is the full six-vertex path, with a word of length five containing three R and two B.

Write d(XY)=D({X,Y}) and d(XYZ)=D({X,Y,Z}) for excess Jensen costs, and similarly for larger blocks. We use the accepted chain inequality

    d(X_i ... X_j) >= sum_{h=i}^{j-1} d(X_h X_{h+1}).

All displayed replacement partitions are feasible at their indicated capacities. Because P and Q are flat optimal, any feasible coarse replacement with cost at most D(P) is itself coarse flat optimal. No claim below restricts the eventual hierarchy to contiguous cells.

## Lemma

In the setting above, one of the following holds:

1. There is a coarse flat optimum refined by Q, so the hierarchy has total-risk price one.
2. There is a coarse flat optimum sharing a deleted edge with Q, reducing the problem to the accepted shared-edge contraction case.
3. The original word is RBRBR, namely

       P = AB | CD | EF,       Q = A | BC | DE | F.

In particular, any connected disjoint-edge obstruction can be reduced to the alternating word. If Q contains a triple, case 1 always holds.

## Exhaustive proof

Reflection exchanges A with F, B with E, and C with D and preserves all arguments. There are six representatives including reflection orbits:

| Word | Reflection | Outcome |
| --- | --- | --- |
| BBRRR | RRRBB | simultaneous flat nesting |
| RBBRR | RRBBR | simultaneous flat nesting |
| BRBRR | RRBRB | simultaneous flat nesting |
| BRRRB | itself | simultaneous flat nesting |
| BRRBR | RBRRB | a shared-edge flat replacement |
| RBRBR | itself | unresolved alternating obstruction |

### BBRRR

Here P=A|B|CDEF and Q=ABC|D|E|F. Fine optimality against the fine partition with pairs CD and EF gives

    d(ABC) <= d(CD)+d(EF).

The coarse partition ABC|DE|F refines compatibly from Q and satisfies

    d(ABC)+d(DE)
      <= d(CD)+d(DE)+d(EF)
      <= d(CDEF) = D(P).

Thus it is coarse flat optimal.

### RBBRR

Here P=AB|C|DEF and Q=A|BCD|E|F. Fine optimality against pairs AB and DE gives

    d(BCD) <= d(AB)+d(DE).

The coarse partition A|BCD|EF is compatible with Q and has cost

    d(BCD)+d(EF)
      <= d(AB)+d(DE)+d(EF)
      <= d(AB)+d(DEF) = D(P).

Thus it is coarse flat optimal. These two cases and their reflections exhaust all four words with adjacent blue edges, proving the fine-triple assertion.

### BRBRR

Here P=A|BC|DEF and Q=AB|CD|E|F. Fine optimality against pairs BC and DE gives

    d(AB)+d(CD) <= d(BC)+d(DE).

The compatible coarse partition AB|CD|EF has cost

    d(AB)+d(CD)+d(EF)
      <= d(BC)+d(DE)+d(EF)
      <= d(BC)+d(DEF) = D(P).

Thus it is coarse flat optimal.

### BRRRB

Here P=A|BCDE|F and Q=AB|C|D|EF. Fine optimality against pairs BC and DE gives

    d(AB)+d(EF) <= d(BC)+d(DE).

The compatible coarse partition AB|CD|EF has cost

    d(AB)+d(CD)+d(EF)
      <= d(BC)+d(CD)+d(DE)
      <= d(BCDE) = D(P).

Thus it is coarse flat optimal.

### BRRBR

Here P=A|BCD|EF and Q=AB|C|DE|F. Fine optimality against pairs BC and DE cancels the common DE cost and gives

    d(AB) <= d(BC).

Replace P by P'=AB|CD|EF. The chain inequality yields

    D(P') = d(AB)+d(CD)+d(EF)
      <= d(BC)+d(CD)+d(EF)
      <= d(BCD)+d(EF) = D(P).

Therefore P' is coarse flat optimal and shares edge AB with Q. After keeping this common pair, the remaining conflict is CD|EF versus DE on the ordered quartet C,D,E,F. Reflection handles RBRRB.

This exhausts all ten words and proves the lemma.

## Consequences and exact limitation

Together with the accepted M1 component alignment and shared-edge contraction arguments, the genuinely disjoint six-state part of M4 needs only the alternating geometry

    P = AB | CD | EF,       Q = A | BC | DE | F.

The six-state cases with a shared edge remain relevant. In particular, the statement about triples above applies only to the connected disjoint-edge overlay: a fine triple containing a shared edge cannot simply be discarded. Contraction must carry the entire original H0 plus the contracted within-cell excess into every total denominator.

The present result is valid for scalar strictly convex Jensen costs and is stronger than an enumeration of overlap patterns: nine of the ten words are rigorously eliminated or reduced to the previously recognized shared-edge case. At the time of this reduction, the remaining proposed step was a fourth-root bound in the alternating and shared-edge geometries. The later [alternating counterexample](counterexample_draft.md) rules out that bound. The structural lemma remains valid; the open quantitative question is now the general sharp order above the new lower bound.
