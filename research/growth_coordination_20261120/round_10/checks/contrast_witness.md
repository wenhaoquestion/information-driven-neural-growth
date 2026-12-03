# How a filtered or already served product can change a nomination

On a 12-cell ordered-predicate grid, a parent probability error of half a percentage point on a main effect causes the registered sketch to nominate a pair with **zero exact residual score**. The same happens when the error concerns an already served interaction. In both examples the exact eligible ranker selects the sole missing interaction. The calculations integrate over a designed Bernoulli law with a fixed parent forecast. They describe population scores and do not estimate the frequency of these events under a trained policy. [Registered formulas](../BRIEF.md) · [Executable rational-arithmetic witness](contrast_witness.py)

## What gets projected

Let \(M\) be the symmetric matrix of exponentially weighted scores \(r z_i z_j\), with zero diagonal. Under the registered update \(H=MS\) exactly, even on a realized sequence with adaptive forecasts, because \(z_i^2=1\) and both statistics start at zero. Write \(G=SS^\top/4\). The decoded score matrix is

\[
D=\tfrac12(MG+GM),\qquad
D_{ij}=M_{ij}+\tfrac12\sum_{k\ne i,j}(M_{ik}G_{kj}+M_{jk}G_{ki}).
\]

The additional sum can contain products excluded from nomination. The implementation masks candidate outputs after projection. With a fixed parent and identically distributed draws, the population scores below are the expectations of the actual signed statistics after \(m\) updates divided by the common factor \(1-(1-\rho)^m\). Taking the largest absolute expected score is a population operation. A finite sequence adds sampling noise.

## Two witnesses on the same grid

Let a three-level hour category \(X=0,1,2\) have probabilities ¼, ½, ¼. Use ordered cuts \(z_0=2[X\ge1]-1\) and \(z_1=2[X\ge2]-1\). Let \(z_2,z_3\) be independent fair signs, also independent of hour. Then \(g=z_0z_1=1-z_0+z_1\) is an additive main-effects function and \(E[g]=0\). For a synthetic route with ID zero, the four registered sign rows are \((+,-,+,-),(+,-,-,-),(-,-,+,-),(-,-,+,+)\). Set \(a=1/800\) and let \(v=z_2z_3\) be the interaction to discover. Treat \((0,2)\) as the most recently tested pair, as it is the lexicographic opening probe after \((0,1)\) is filtered. The two cases allow that opening probe to have been declined or accepted.

| Parent and true event probability | Nonzero population moments | Exact nominee | Compressed nominee |
|---|---|---|---|
| Main effect underfit. Parent \(p=1/2\), truth \(q=1/2-4a g+a v\). | \(M_{01}=-4a,\ M_{23}=a\) | \((2,3)\) | \((0,3)\), by lexicographic tie-break |
| Served pair underfit. Let \(u=z_0z_2\) be served. Parent \(p=1/2+0.05u\), truth \(q=1/2+(0.05+4a)u+a v\). | \(M_{02}=4a,\ M_{23}=a\) | \((2,3)\) | \((0,3)\), uniquely |

Both truths have logits exactly linear in their stated two terms. For signs \(u,v\), the logit of \(1/2+cu+av\) is odd under simultaneous sign reversal, so it has the form \(b u+d v\). In the first example use \(u=g\), which is a linear combination of the intercept and mains. In the second, the parent already serves a nonzero coefficient on \(u\). Averaging over the target sign leaves a discrepancy of magnitude \(4a=0.005\) in event probability along the underfit direction in either case.

| Eligible pair | Exact score, both cases | Compressed score, main underfit | Compressed score, served pair underfit |
|---|---:|---:|---:|
| (0,3) | 0 | +1.25a | +1.25a |
| (1,2) | 0 | −1.25a | +0.75a |
| (1,3) | 0 | 0 | 0 |
| (2,3) | +a | +a | +a |

The winner crosses above the target when the nuisance moment has the indicated sign and magnitude greater than \(3a\). Both nuisance and target can be made arbitrarily small at a fixed ratio. Removing the nuisance moment before multiplication by \(S\) restores the target as the unique top score in these examples. Doing this generally requires additional information about excluded moments.

The route filter correctly excludes the redundant \((0,1)\), and the served-pair rule correctly excludes \((0,2)\) after acceptance. Neither exclusion changes how the raw projection is updated. Even checking the incremental rank of the nominee would retain \((0,3)\) here. Fixing \(z_2\) reduces the already served \(z_0z_2\) to a main effect, while varying hour and \(z_3\) gives \(z_0z_3\) a nonzero mixed difference. These witnesses locate a source of wasted nominations. Whether a discarded or selected pair passes its separate 64-label confirmation requires its own evidence. [Registered nomination and confirmation contract](../BRIEF.md)
