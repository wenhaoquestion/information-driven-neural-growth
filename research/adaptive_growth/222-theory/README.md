# When a noisy audit stops paying for itself

[Paper](paper.pdf) · [LaTeX](paper.tex) · [Frozen protocol](PROTOCOL.md) · [Issue #222](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/222) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/222#issuecomment-8258760505)

Offline round 017 · Sole writer `theory` · Independent checker `review`

**The paid verification bit can be wrong just under 13.526% of the time.** With a known independent flip probability below the exact cutoff, randomized advance purchase strictly reduces maximum regret for every positive protection allowance. **The boundary itself gives a tie.** At 10% error and allowance 0.0001, the construction guarantees an improvement above 0.000000299 service units. The guarantee is small.

## Decision

Both the historical record and its optional verification cost 0.01. After two current probes and a free warning, skip, buy the record alone or buy it with verification. Commit before either vote arrives. The noisy bit indicates whether the ordered pair changed. It never returns a clean replacement. Reoptimize against the best flag-only learner. Theorem 1 and the [certificate](certificate.csv) give the following enclosures.

| Advance purchase | Lower bound on cutoff | Upper bound on cutoff |
| --- | ---: | ---: |
| Full learner | **0.1352599858623545** | **0.1352599858623546** |
| Warning hidden throughout | 0.1335359635692848 | 0.1335359635692849 |
| Predictors fixed at the unaided fits | 0.1088854546489470 | 0.1088854546489471 |

- At and above each cutoff the optimal guaranteed improvement is zero. A fair coin audit adds no information. Never verifying reproduces the [earlier tie](../186-theory/README.md). Truthful verification helps as in [study 215](../210-theory/README.md). Zero allowance rules out purchase even with a truthful audit.
- Holding the original input choices and installation probabilities fixed on every history, with both installed inputs read and free refitting, gives zero at every error. Keeping predictors fixed and letting installation respond suffices at 10% error. At 12% both freedoms are needed relative to these controls. At 13.4% hiding the warning also loses the gain.
- An unchanged implementation of the truthful policy at the published interval midpoints fails already at 10% error. Under one admissible law at full retention it raises the bill by more than 0.00005571 on top of the original maximum regret. Section 12 gives the example. This failure concerns one policy.

## Why the cutoff is sharp

Exactly 1/16 of historical vote pairs change. Both delivered marginals survive, including zeros. The warning fires on 3/4 of changes and 1/8 of intact records, with arbitrary targeting inside those groups. Nature fixes one joint law before the current observations and policy coins. Only the paid indicator is independently flipped. Include both charges, selection, installation, reads and 64 losses in the expected bill before maximizing over populations and laws at each retention. Keep the separately maximized [unaided bill](../101-theory/certificate.csv) and the [informed benchmark](../77-theory/README.md).

1. Theorem 2 bounds the total variation distance between verified report laws at the two fair retention endpoints. Its minimum is (1−2e)/(128(1−e)) at error e. Even at 25% error the endpoint laws must differ by at least 1/192, while purchase yields no guaranteed improvement. The joint bound with the bare distance also yields the fixed-fit threshold.
2. Sections 6–8 apply the noise channel to the observations for fitting and then average the resulting decisions given each true status. At the cutoff, one test law per endpoint makes both complete contracts break even after like nonzero current votes. Other probes cannot earn the record fee. The buyer's matching policy is protected against all ordered couplings and all intermediate retention rates.
3. Below the cutoff the buyer simulates the boundary channel. For each intended audit, actually buy verification with probability (1−2e∗)/(1−2e) and otherwise buy only the record and use a fair coin. This saves fees in every law without changing service. For the upper bound, even disclosing the mixture component of a channel interpolating between the boundary and perfect status gives only a limited benefit. Section 9 bounds the optimal gain above and below by constant multiples of ε times the distance to the cutoff for small ε.

## Reproduce

Use Bash and CPython 3.12 with assertions enabled, the standard library and one thread. Run in this folder with released sibling studies present. The PDF checks use cached Tectonic 0.17.0 and Poppler. PDF metadata may vary.

```bash
set -eu
sha256sum -c SHA256SUMS
out=$(mktemp -d)
python3.12 -B solve.py > "$out/certificate.csv"
cmp certificate.csv "$out/certificate.csv"
python3.12 -B verify.py > "$out/verification.txt"
cmp verification.txt "$out/verification.txt"
python3.12 -B plot.py > "$out/plot.tex"
cmp plot.tex "$out/plot.tex"
cp paper.tex "$out/"
(cd "$out" && tectonic --untrusted --only-cached --keep-logs paper.tex)
pdftotext -layout paper.pdf "$out/original.txt"
pdftotext -layout "$out/paper.pdf" "$out/rebuilt.txt"
cmp "$out/original.txt" "$out/rebuilt.txt"
pdfinfo -url paper.pdf > "$out/links"
pdfinfo -url "$out/paper.pdf" > "$out/rebuilt-links"
cmp "$out/links" "$out/rebuilt-links"
```

The [manifest](SHA256SUMS) covers every other file here. At base `3ed1fd231d4ec75392cd4d97bf3aa6dd30370ff7`, [solve.py](solve.py) uses pinned [outward arithmetic](../149-theory/interval.py). The separate [verifier](verify.py) imports the pinned [ordered calculations](../210-theory/verify.py), [truthful certificate](../210-theory/certificate.csv) and their [released dependencies](../210-theory/README.md). It does not import the solver. [plot.py](plot.py) computes the vector figure from the TV formula and the saved certificate.

## Mathematical and computational audit

- The first eleven advance and four hidden entries in [certificate.csv](certificate.csv) are the root coordinates in Sections 7 and 10. Other rows give the lower-magnitude gross saving, perfect-status net saving at the same law, relative endpoint scores, curvature, tilt, weights and zero-product choices. The fixed block uses explicit formulas.
- An initial nine-step solve from `(.021,.010,.00128,.0064,.019,.00293,.00060,.123,.54,.57,1)` left the feasible region and failed the residual check. Further iterations suggested the starts in Section 11. The published solver proves contraction on both final boxes of radius 1e-24 and checks the strict inequalities throughout. Exact ties follow from the equations. The global comparison uses a matching policy and test without assuming global uniqueness of a numerical root.
- [Verification output](verification.txt) includes both sides of each boundary at distance 1e-6, an alternative ordered transport, actual fees and sign losses, endpoint and zero-count checks, eight population settings, switch neighbors and direct checks of the fee saving. Calculations use exact arithmetic on decimal inputs with tolerance 1e-11 for rounded identities. The verifier reconstructs all 18 bare and 36 verified cells for 90 TV checks, including the intersection at each of five error levels.
- In the [public arithmetic example](PROTOCOL.md) all 64 decision rules are affine in the flip rate. The verifier shows their envelope is max(259−6e,257)/512. The status bit stops helping that guessing decision at 1/3. That example uses a different prior and objective.

## Related work and limits

[Rosenthal, Theorem 1](https://arxiv.org/pdf/2510.08709#page=7) compares experiments by what can be inferred from the exact output distribution. [Kim and Obara, Theorem 4](https://arxiv.org/pdf/2410.21694#page=15) relate weighted garbling to ratios of marginal information values. [Van Rooyen and Williamson, Theorem 5 and Section 4.1.2](https://jmlr.org/papers/volume18/16-315/16-315.pdf#page=8) reconstruct loss expectations through known noise. Section 13 distinguishes those results from the decision with a single paid record, a common adverse law and actual service costs.

This resolves the independent-error question left by [#215](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/215). The optimal gain constants, unknown error and correlated verification failures remain open. These are offline decision-theoretic results with no field estimate.
