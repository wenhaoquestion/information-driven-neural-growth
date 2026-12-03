# Independent review of the top-capacity upper proof

Reviewed `research/upper/top_two_quartet_reduction.tex` on 2026-10-07 against the frozen Phase 9 manuscript and weighted-four-state proof. This review is independent of the proof author's derivation; it is not external peer review or formal verification.

**Verdict: the factor-one restriction theorem and its stated deterministic and stochastic upper consequences are correct as written. No blocking mathematical issue found.**

The audit checked the following potential failure points:

- Contiguity is invoked only for flat optima. The nearest-center Bregman comparison has slope `φ′(b)−φ′(a)>0`; ordered tie-breaking produces interval cells. Strict convexity and distinct locations force full capacity.
- Deficit one is a pair, and deficit two is exactly a triple or two pairs. The adjacent-triple inequality is valid with the original weights, because the two pair kernels have disjoint interiors and each is dominated by the triple kernel.
- The exchange argument covers a cheapest pair disjoint from a coarse triple, touching one endpoint, or lying within it. It covers every two-pair case except a cheapest pair bridging both coarse pairs. In the residual case adjacency forces four consecutive original states.
- Both quartet flat denominators equal the global denominators: a smaller quartet partition extends by singletons to contradict global optimality. This works for noncontiguous quartet partitions as well.
- Lifting *any* quartet hierarchy gives a feasible unrestricted global hierarchy. This establishes domination, not equality. The manuscript says so explicitly; the root's exact seven-state strict-domination witness supplies a useful adversarial test.
- Weight normalization is one common positive scalar and preserves every ratio. There is no conditional per-cell normalization.
- The implicit Phase 9 inequality transfers by monotonicity of `s² exp(−20r/√s)`, whose logarithmic derivative is `2/s+10r/s^(3/2)>0`. The logarithmic inequality transfers on `s≥1`.
- The inherited Phase 9 kernel and polynomial estimates agree with the frozen argument. The reproduced numerical constants are consistent, including `S≤T/64` when `R≥128` and the final factor `44²=1936`.
- The stochastic upper conclusion uses deterministic admissibility only. The proof carefully avoids claiming equality of the stochastic all-size and quartet envelopes.

The source count may be arbitrary, but the capacities remain exactly `(N−2,N−1)`. The theorem does not imply the arbitrary-budget or all-capacity degree order. The all-size lower envelope already follows from `N=4`; the separate far-anchor construction is needed to establish a lower witness for every prescribed `N`.

The word “exact” is justified for flat-denominator preservation and the factor-one inequality. It should always remain accompanied by the stated domination-versus-equality qualification.
