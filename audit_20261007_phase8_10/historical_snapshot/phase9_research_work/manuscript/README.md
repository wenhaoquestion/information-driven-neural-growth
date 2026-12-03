# Phase 9 standalone English working paper

Main source: `phase9_weighted_quartet.tex`.

Main result: the four-state, arbitrary-positive-weight, two-/three-capacity
deterministic and stochastic degree envelopes are Θ(r²/log² r), with
explicit upper constant 1936. This does not settle the arbitrary-source-count
two-capacity or all-capacity degree orders.

The source is self-contained for its mathematical conclusions: it includes
the complete new upper proof, the full matching Phase 8 lower construction,
stochastic flat-optimum equality and rounding, coordinate-comparison upper
and lower estimates, restricted indicator oracle bridge, and classical
endpoint-moment/asymmetry appendix. References are in `references.tex`.

Build with an existing TeX installation:

```sh
sh build.sh
```

This runs three `pdflatex` passes with `-no-shell-escape`. The PDF is copied
to this directory, and build logs are retained in `build/`. An optional
first argument selects another output directory. The project validation used
`sh build.sh ../qa/paper_build`.

`coordinate_method_obstruction.pdf` is an included, source-backed plot. Its
data and generation script are in the accompanying `research/experiments`
bundle. Numerical scripts/receipts are distributed separately from the TeX
build inputs; compilation does not execute them.

Internal independent review is documented in the review bundle. It is not
external peer review or formal verification. Historical priority remains
unverified. Earlier research phases were read only and remain preserved.
