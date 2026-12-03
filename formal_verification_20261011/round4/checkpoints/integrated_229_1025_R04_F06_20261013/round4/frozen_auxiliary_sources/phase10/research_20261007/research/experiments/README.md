# Phase10 actual finite checks

The three scripts in `code/` were actually executed in the existing Python3.12.14 project environment. They use Python standard-library Fraction exact arithmetic and install nothing. JSON results contain every input grid, exact ratios, source hashes, scopes and local durations; stdout logs preserve actual returns.

1. `check_top_capacity_reduction.py`:300cases,N4–8,5positiveSOScurvatures×3grids×4weightvectors. Exact optimization covers67,860compatible hierarchy candidates, including noncontiguous partitions;807optimalchoicebrancheschecked.49casesprice>1; allrespectthequartetdichotomyanddenominatorpreservation. FullpartitionenumerationcrosscheckN4–6. Runtime0.5273s.
2. `find_strict_quartet_relief.py`: targeted diagnostic using an independent quadratic pairwise-variance formula, searching32previousdegree0candidates. FindsN7price1.016729<restrictedquartet1.026795; exactinputs,winningpartitionsandfractionsretained. Runtime0.03167s.
3. `check_tiny_mass_padding.py`: independentquadraticformula,5rationalepsilonvalues;coreprice7/6andpaddedprice1. Fullintervalclaimbelongs toanalyticproof. Runtime0.001982s.

Run each script with an existing Python3 interpreter, in the listed order. No shell environment special setup or external Python package is needed. These are finite rational checks, not a degree-uniform proof, stochastic numerical optimization, far-anchor numerical experiment, neural training or performance benchmark. No passed Phase9 scientific calculation was rerun. See `../../reviews/computation_review.md` for independent source/result audit and precise counting limits.
