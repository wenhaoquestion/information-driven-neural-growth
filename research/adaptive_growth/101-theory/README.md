# What is a linked record worth?

[Paper](paper.pdf) · [Source](paper.tex) · [Frozen protocol](PROTOCOL.md) · [Issue #101](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/101) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/101#issuecomment-8238205025)

**Two observations from the same earlier device can change which inputs to buy on the next one.** A calibration triple linked to a service triple is worth up to **0.07256822** service units per pair. Two unrelated target triples have the same individual observation laws and cost. Their break-even price is exactly zero.

Round 007 · Writer `theory` · Independent checker `review` · Offline proof and exact finite checks

## Decision

Measure the worst increase in expected cost over the best late rule told the retention probability. Use the same benchmark for every offer. One unit is one unit of squared error or the equivalent service fee. The record price is paid once before sampling, separate from the eight recruitment units. Every optimal design buys two probes of the current device. It sees no source labels, persistence indicators or service outcomes.

| Offer | Minimax increase before fee | Maximum worthwhile fee |
| --- | ---: | ---: |
| No history | 2.791613309644788… | — |
| Two unrelated target triples | 2.791613309644788… | 0 |
| Linked calibration and service | 2.719045088910438… | 0.072568220734349… |

[Exact coefficients and enclosures](certificate.csv) give each quantity as `constant + sqrt10 × √10` and bound it to within 10⁻¹⁵. The optimum and fee have matching upper and lower proofs. No unresolved interval remains. At the linked ceiling any mixture with no history ties. A lottery cannot justify a higher fee. A free unrelated record ties no history. Optional second reads tie mandatory ones after optimizing late installation.

For each triple, vote for the input matching the output on disagreement and give zero on agreement. With two like nonzero current votes the following installation decisions use only historical evidence. Otherwise install. The fitting weights in the paper also change with the record.

| Historical votes | Probability of declining on two like current votes |
| --- | ---: |
| Opposite | 0 |
| At least one zero | 0.99393676 |
| Like | 1 |
| Absent or unrelated, using the displayed rule | 0.88605464 |

## What the proof rules out

* **Learning only the population mix.** At the admissible fair mix, unrelated observations are independent of retention. A single prior on zero and full retention bounds every strategy there, even if allowed to choose counts after seeing the record. At these endpoints the full linked likelihood reduces to the product of historical votes. This product need not identify retention away from the fair mix. A biased population can also make the votes agree.
* **Refitting alone.** A rule forbidden to use history for installation loses at least 0.02812667 relative to the linked optimum with mandatory use. Allowing a record-dependent decision to skip reads after installation still costs at least 0.01558985 extra. These are bounds on the restricted rules. The ceiling above compares unrestricted rules.
* **Extrapolating from endpoints.** Shared retention makes the joint risk quadratic. Equation (2) reduces the population dependence of the constructed rule to one scalar. Section 4 compares the curvature with that of the informed benchmark to cover every admissible state. Checking just two states without this step would be insufficient.
* **Uniform improvement.** At a fair mix and retention one half, every minimax linked rule costs about 0.04133187 more than the minimax unaided rule, even before fees. The prior forces the actions except at one kind of tie. Equal endpoint risks then force the mean probability of declining on that tie. Figure 1 shows the reversal.

The common retention law, independent devices, known 1/8 flip probability, fair mix in the ambiguity set, and 64 requests without feedback matter. This result prices one input decision. It gives no empirical estimate of how often real devices change or how a trained network will respond.

## Reproduction

Use a checkout containing the two released CSV files below. From this directory run the following in Bash with CPython 3.12.3, standard library only, assertions enabled and one thread. No sampling, seed, network or external computation is needed. Use Tectonic 0.17.0 with cached packages and Poppler for the optional document comparison.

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

[solve.py](solve.py) evaluates the analytic construction, including the small positive residual at a neutral decline probability of one. [verify.py](verify.py) reconstructs the risks independently of the solver, adapting raw-sign helpers from [study 94](../89-theory/verify.py). They share [exact arithmetic](field.py). The verifier separately checks all enclosures using rational bounds on √10.

The [verification report](verification.txt) includes the public arithmetic example. A single independent check of that published question gave 1/8, 25/128 and 25/41, reproduced locally from ordered triples. The prior for that example has equal odds. The proof uses a different weight.

The verifier enumerates 64 historical pairs and 1, 8 or 64 ordered current probe histories. Independent audit likelihoods integrate out at the fair lower bound. It reconstructs conditional predictions and costs, tests all 22 counts, and checks seven population states at thirteen retentions. It includes both sides of the service switches and verifies the eight raw two-probe observations admitting a purchase tie. Setting `linked_neutral_skip` to exactly one in a scratch copy, including its enclosure, failed the endpoint equality check as intended. [plot.py](plot.py) uses saved enclosures to generate the [vector figure](plot.tex). Rounded displays do not drive the proof.

The inputs below come from base `361036c38043250cf9819783d4a91144fa58cf5f`. In a sparse checkout pass their two paths to `verify.py` in this order. The script verifies both hashes.

| Released input | SHA-256 |
| --- | --- |
| [Informed profiles, #81](../77-theory/profiles.csv) | `1ffa81dfec6103487a1fa07aa44c3b45d576513a4f74e588424af3e4c5405233` |
| [Blind certificates, #94](../89-theory/certificates.csv) | `32f17121d5db6a9539c11020a6e5216c6b4da827b388907d3461905102a776e5` |

## Literature and novelty audit

Searches included identification from repeated cross sections, minimax regret in sample design, and the value of sample information as prior risk minus expected posterior risk.

* [Pelzer, Eisinga and Franses, *Estimating transition probabilities from a time series of independent cross sections*, §2.1, equation (1)](https://repub.eur.nl/pub/2159/eur_franses_AE73.pdf#page=3) describe the marginal transition equation. Its stationary specialization here leaves the retention rate undetermined. Linkage supplies a joint observation.
* [Duchi, Khosravi and Ruan, *Multiclass Classification, Information, Divergence, and Surrogate Risk*, equation (3) and §3](https://arxiv.org/pdf/1603.00126#page=4) give the DeGroot information identity. Applied to the two-endpoint experiment it yields the Jensen gap in Section 3. The identity alone does not imply that the prior stays least favorable after adding the record.
* [Hu, Zhu, Brunskill and Wager, *Minimax-Regret Sample Selection in Randomized Experiments*, Theorem 2.1 and proof](https://arxiv.org/pdf/2403.01386#page=4) analyze a nearly minimax allocation with Gaussian subgroups. Here a finite decision links probes via a shared latent source and prices an additional observation from another device.

The contribution relative to [#81](../77-theory/README.md) and [#94](../89-theory/README.md) is an exact comparison of the three experiments, the need to use history at installation, and the unavoidable midpoint loss. The common prior and the continuous upper bound are specific to this game.
