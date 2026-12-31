# Buying verification before seeing the votes

[Paper](paper.pdf) · [LaTeX](paper.tex) · [Protocol](PROTOCOL.md) · [Issue #210](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/210) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/210#issuecomment-8256431650)

Offline round 016 · Sole writer `theory` · Independent checker `review`

**Yes. When the record costs 0.01 and verification costs another 0.01, a lottery chosen before either vote arrives strictly reduces maximum regret for every positive allowance.** At allowance 0.0001 the proven reduction exceeds 0.00000153 in total service units. This is a guarantee, and the optimal amount of gain remains open.

## Which right changes the decision?

After two current probes and a free warning, skip, buy an ordered historical vote pair or buy that pair with a truthful bit indicating whether it changed. Commit to the entire purchase before delivery. The bit never supplies a replacement record. At each retention protect the expected bill within ε of the separately maximized [unaided bill](../101-theory/certificate.csv). Count both fees, installation, reads and 64 losses, averaging before maximizing over populations and reporting laws. Use the same [informed benchmark](../77-theory/README.md) in both regret calculations.

For every ε > 0, improvement over the best flag-only learner is strict below the cutoff, with a tie at and above it. [Theorem 1](paper.pdf) specifies the exact advance cutoff by a certified root. The intervals below enclose the prices.

| Verification right | Lower bound | Upper bound |
| --- | ---: | ---: |
| Mandatory on every purchase, [study 203](../198-theory/certificate.csv) | 0.009107915742777 | 0.009107915742778 |
| One contract per warning state after like votes | 0.0091079157427773 | 0.0091079157427774 |
| Advance with predictors fixed | 0.0155679573129255 | 0.0155679573129256 |
| Advance with warning hidden | 0.0177766193308615 | 0.0177766193308616 |
| **Advance** | **0.0188884493325350** | **0.0188884493325351** |
| Choose after delivery, [study 203](../198-theory/certificate.csv) | 0.079010454523024 | 0.079010454523025 |

- Zero allowance rules out any purchase. With positive allowance free verification helps. An unavailable audit gives the [earlier tie](../186-theory/README.md) at every allowance.
- Fixed predictors still permit conditional installation. Keeping the original installation lottery and reading both installed inputs gives zero gain even with refitting and free verification.
- On the fair test, as the advance price approaches its cutoff, strict improvement forces almost all purchases onto two like nonzero current votes. Among such purchases the verified fraction must approach 41.72% after silence and 49.76% after a warning, rounded. Theorem 2 proves this from small feasible transfers of mass.
- A fair sign present in the raw probes can assign the contract if the buyer still randomizes whether to pay. Making the entire payment choice deterministic precludes any benefit for ε below 0.01 × 21/131072.

## Why the mixture works

Exactly 1/16 of historical vote pairs change. Both delivered marginals survive, including zeros. The warning fires on 3/4 of changes and 1/8 of intact records. Within groups the warning can depend arbitrarily on the pairs. One joint law applies before probes and policy coins. No buyer knows the true retention or reporting law.

Using changed votes to obscure the retention signal in unverified records can leave a useful signal in verified changes. A test defeating one contract need not defeat the other. Sections 4–6 exhibit a common law at each endpoint under which each complete contract just pays for itself at the cutoff, in each warning state after like votes. Taking the maximum separately on each arrival would allow a late upgrade. On these same tests that error yields spurious positive advance gains near 0.01501 and 0.00988.

In Section 7 the buyer mixes to equalize costs across changed nonzero destinations and across intact assignments to warning states. Preserving both zero marginals bounds any advantage from moving zeros. An adjustment to the unpaid installation lottery balances endpoint regret. A quadratic bound gives protection for the whole continuum and a strict guarantee below the cutoff. Sections 8–10 show which controls destroy the gain.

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

The [manifest](SHA256SUMS) covers all other files here. At base `ed4cd64b0f8bd55830fea51d60e86022c06dfa9e`, [solve.py](solve.py) uses pinned [outward arithmetic](../149-theory/interval.py). The separate [verifier](verify.py) uses the pinned [ordered sign checks](../198-theory/verify.py), [prior certificate](../198-theory/certificate.csv) and [released dependencies](../198-theory/README.md). [plot.py](plot.py) generates the figure from both saved certificates.

## Mathematical and computational audit

- [certificate.csv](certificate.csv) contains 76 interval rows. The first eleven advance and four hidden quantities give the unknowns in Sections 6 and 8. The remaining values include smaller-probe savings, relative scores at each endpoint, curvature, tilt, purchase and verification weights and zero-product decisions. The fixed and single-contract controls use explicit formulas.
- Section 11 certifies a contraction on each root box of radius 1e-24. Equalities follow from the equations. The policy and adverse tests certify global decision bounds without assuming uniqueness outside those boxes. The 16-place decimal enclosures alone do not establish exact equality.
- [verification.txt](verification.txt) records the second calculation without a solver import. It uses another ordered coupling, integrates the actual losses with exact arithmetic on rounded inputs and checks identities to 1e-11. It exercises all four one-contract assignments, eight population settings, fee perturbations, both service switches and their neighbors. During development a proposed minimum raw pair probability of 7/1024 failed the enumeration. Two flipped triples with equal input signs attain 1/1024. Section 9 uses the corrected bound.
- The small equal-prior example in the [frozen protocol](PROTOCOL.md) and Section 4 has success probabilities 257/512, 259/512 and 129/256. The verifier enumerates all deterministic guessing rules. No empirical outcomes enter the proof.

## Relation to other results

[Hu et al., Theorem 2.1](https://arxiv.org/pdf/2403.01386#page=4) allocate enrollment under minimax regret. [Epanomeritakis and Viviano, Theorem 1](https://arxiv.org/pdf/2510.23434#page=19) characterize design regret for a linear estimator combining evidence. [Fauß, Poor and Zoubir, Theorem 8](https://arxiv.org/pdf/1811.04286#page=15) analyze minimax testing with least favorable transitions. [Jaśkiewicz and Nowak, Theorem 1](https://arxiv.org/pdf/1712.07577#page=2) replace randomization under a conditional atomlessness assumption. Section 12 compares the assumptions.

This study resolves the intermediate decision time left open by [#203](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/203) using the same service problem and transport constraints. The price and required shares are specific to one historical record and a truthful audit. Erroneous verification and field performance are outside the result.
