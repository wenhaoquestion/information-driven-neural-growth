# Fresh confirmation after the physical identity and coefficient have been frozen

On the weak law, a review given the correct triple **and** its true coefficient −0.25 at opening passes on **1.17–1.20%** of single panels and **68.20–68.97%** of eight-panel reviews. Doubling the nominated magnitude to −0.5 increases one-panel approval to about 9% even though that candidate retains under 1% of the available expected saving. Approval frequency alone can therefore favor a less accurate coefficient. [Population fits](FIT.md) · [First-passage checker](check_power.py)

## Fresh-block law

Start from a correct warm \(+AB\), an empty residual and a single fixed nominee \(b\,ABC\). Write \(V=ABC,\ x=.4E+.65H+AB,\ \psi(x)=\log(1+e^x)\). Under true coefficient \(b_*\), a fresh binary outcome \(Y\) has probability \(\sigma(x+b_*V)\). Incumbent loss minus nominee loss on one row is

\[
g_b=YbV-\psi(x+bV)+\psi(x).
\]

There are 16 equiprobable \((E,H,AB,V)\) designs and two possible labels per design. Summing these 32 atoms gives the mean log saving per panel. When \(b=b_*\) it equals 64 times the expected Bernoulli KL divergence from truth to incumbent. For other coefficients it equals 64 times the difference between incumbent and nominee KL risks. The table uses independent designs and labels, a constant law throughout confirmation, 64 valid cases on every release and original unrounded logits. The two barriers are \(\pm\log 10\). A timeout retains the incumbent.

| Truth | Nominee | Expected gain per block, nats | Upper by H=1 | Upper by H=8 | Lower by H=8 | Mean used at H=8 |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | −.25 | −.370532 | [.00090, .00094] | [.0413, .0431] | [.6793, .6870] | 5.52 |
| −.25 | −.125 | +.277410 | [0, .000002] | [.4996, .5188] | [.00022, .00027] | 7.01 |
| −.25 | −.25 | +.369708 | [.0117, .0120] | [.6820, .6897] | [.0405, .0423] | 5.51 |
| −.25 | −.5 | +.003276 | [.0896, .0904] | [.4592, .4629] | [.4550, .4586] | 3.65 |
| −.625 | −.5 | +2.181238 | [.4726, .4744] | [.9924, .9926] | [.0073, .0075] | 1.77 |
| −.625 | −.625 | +2.270653 | [.4956, .4971] | [.9719, .9723] | [.0273, .0277] | 1.77 |
| −1 | −1 | +5.628487 | [.8446, .8451] | [.9902, .9903] | [.0097, .0098] | 1.17 |

At the weak truth, the coarse −0.5 nominee is almost indifferent to empty in expected loss. Across eight panels it reaches each boundary about 46% of the time. Under medium truth, the best coefficient earns more expected saving than −0.5, while the smaller magnitude has a higher eight-release approval probability. The probability of ever reaching the upper barrier is not a proper score for comparing two learning algorithms.

The mean gain for eight **unconditionally scored** panels at the correct weak coefficient is \(8(0.369708)=2.95766\) nats. For this fixed stationary comparison, a bounded stopping time \(\tau\) instead gives \(E[G_\tau]=E[g_{\rm panel}]E[\tau]\). To see this, expand the stopped sum and use independence of each panel's gain from the decision to examine it. With mean stopping time about 5.51 the expected stopped gain is about 2.04 nats. Retaining only upper crossings biases the observed evidence upward. For changing truth or a history-updated base the independent, identically distributed increment calculation has to be replaced by conditional increments. [Conditional test and dependence](SEQUENTIAL.md)

On either registered clock these conditional-on-opening first-passage probabilities coincide for the stationary IID comparison. A decision on used release \(k\) has first possible service at \(t+k-1+L\) under lag \(L\). At most \(\min(H-k,L-1)\) further shadows have already been issued and must be charged on an interior decision. The registered clocks can create different training histories, review openings and serving durations. Reviews entirely after the switch and reviews spanning the return to zero have different increment laws. [Native delay and obsolescence examples](LOCKOUT.md)

## Numerical enclosure

The checker rounds each possible row gain to the nearest multiple of \(1/8192\) nat and computes the largest absolute rounding error \(\delta\) among the atoms. Positive convolution gives the entire discrete law of a 64-row panel. At release \(k\), rounded cumulative gain differs from the unrounded value by at most \(64k\delta\) for **every** path. Couple the actual process to two processes with the same rounded panels, shifted cumulatively by \(\pm64k\delta\). If a lower path crosses the upper barrier before the lower one, each pointwise higher path also does so by that time. The reverse ordering applies to a lower crossing. Absorb only at panel ends and propagate the surviving mass. The two shifted processes give the displayed probability brackets, rounded outward. The mean panel count uses the unshifted lattice and is approximate.

The inner convolution for surviving paths uses double-precision FFT. The checker verifies probability conservation to \(2\times10^{-10}\) at each stage and tests the two-boundary recursion against explicit enumeration of all paths in a three-release fixture. The brackets account for rounding of the row gains, with ordinary floating-point error in the numerical convolutions. They describe the specified frozen comparison, with discovery and coefficient sampling studied separately. [Independent-history discovery experiment](DISCOVERY.md)
