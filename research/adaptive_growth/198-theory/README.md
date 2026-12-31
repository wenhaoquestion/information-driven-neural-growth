# The price of verifying a historical vote pair

[Paper](paper.pdf) · [LaTeX](paper.tex) · [Protocol](PROTOCOL.md) · [Issue #198](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/198) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/198#issuecomment-8254553174)

Offline round 015 · Sole writer `theory` · Independent checker `review`

**At a record fee of 0.01 and a further audit fee of 0.01, only the buyer who can decide after seeing the pair earns a guaranteed improvement.** The bit says whether the pair changed. It supplies no clean votes. Both buyers can first select whether to buy the record after two current probes and a warning.

## Decision

For every positive allowance ε, the reduction in maximum regret against the best flag-only learner is strictly positive below the corresponding audit cutoff and zero at or above it. Here are certified enclosures from [certificate.csv](certificate.csv).

| Verification right after payment for the record | Lower bound on cutoff | Upper bound on cutoff |
| --- | ---: | ---: |
| Audit every purchase | 0.009107915742777 | 0.009107915742778 |
| Audit selectively | **0.079010454523024** | **0.079010454523025** |
| Audit every purchase, fixed fits | 0.007783978656462 | 0.007783978656463 |
| Audit selectively, fixed fits | 0.065183583288241 | 0.065183583288242 |

- Zero allowance forbids purchase, even with a free audit. With any positive allowance free audits help both buyers. Unavailable audits give the [earlier null](../186-theory/README.md) at every allowance.
- Keeping the original installation lottery on every history and allowing full refits gives zero even with free audits. This control reads both installed inputs. The fixed-fit comparisons in the table retain the freedom to change installation.
- With ε = 0.0001 and both fees 0.01, the unrestricted selective policy guarantees at least 0.00000110 service units of improvement. We solve the sign of the gain. Its optimal size below the cutoff remains open.

## Why the order of decisions matters

Exactly 1/16 of historical calibration and service vote pairs change. Both delivered marginals survive, including zeros. At each law the free warning fires on 3/4 of changed records and 1/8 of intact records. Within each group the detector can depend on both pairs. Nature sets the joint law before probes or policy coins and independently of the current device conditional on the parameters. The learner sees no clean pair, change mechanism, population parameters or true retention.

The protected bill averages both fees when incurred, selection, installation, reads and actual loss over 64 requests before maximizing over populations and laws at each retention. Keep the separately maximized [unaided protection baseline](../101-theory/certificate.csv) and [informed late benchmark](../77-theory/README.md).

1. In the adverse tests, after two like nonzero current votes the current installation is tied. The intact probability of historical disagreement must still differ between retention endpoints by at least 1/128. To extract its value the learner needs to know which records changed.
2. For the selective rule, buy at this current tie with a small probability, about 1.02856 times as often after a warning as after silence. Skip audits when either historical vote is zero. On nonzero pairs, an agreement favors a single input and a disagreement favors both. Reverse the response after verifying a change. Use the actual conditional fits and unpaid lottery of Sections 5–9.
3. Theorem 2 gives necessary limiting audit rates as the unrestricted price approaches its cutoff. On the fair test the buyer checks about 12.34% of agreements and 79.42% of disagreements after silence, and 14.29% and 77.10% after a warning. Even randomizing whether to verify before seeing the record cannot reach this cutoff. The exact cutoff for that intermediate right is open.

## Reproduce

Use Bash and CPython 3.12 with assertions enabled, standard library and one thread. Run in this folder with the released sibling studies present. The last checks need cached Tectonic 0.17.0 and Poppler. PDF metadata may differ.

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

The [manifest](SHA256SUMS) covers every other file here. At main `fe4de96eeecbc198f6a5939223d4020d29b01386`, [solve.py](solve.py) uses the pinned [outward arithmetic](../149-theory/interval.py). The separate [verification](verify.py) uses the pinned [ordered sign checks](../186-theory/verify.py), [no-audit couplings](../186-theory/laws.csv) and their [released dependencies](../186-theory/README.md). It has no solver import. [plot.py](plot.py) uses the saved certificate.

## Mathematical and computational audit

- Sections 4–5 price all raw-history policies by constructing ordered joint laws at both endpoints. Sections 6–7 give a matching policy against all allowed transports. Losing a zero product can finance at most two arrivals containing a zero. The endpoint score bound handles that possibility. Only the clean contribution is quadratic. The curvature of unaided regret handles every intermediate rate.
- The three explicit certificates are in Section 8. For the unrestricted selective cutoff an exploratory floating point search suggested four simultaneous audit ties. A variant allowing the zero-product mass in each warning state to vary was numerically inconclusive. Sections 9–10 prove a root exists by a 13-dimensional interval contraction and check the signs for the full uncertainty set. No floating optimizer is needed for reproduction.
- In each certificate block the first thirteen rows give the vector in Section 9. The remaining rows give the smaller probe value before fees, zero-product lottery, endpoint scores, curvature, unpaid adjustment and average purchase multiplier. In the selective block the two determinants certify the necessity argument. The 15-place decimal intervals summarize the calculations. Exact ties follow from the equations.
- [Raw checks](verification.txt) rebuild the transports with a different orientation choice, condition on each ordered observation, integrate service losses and check the decisions and scores to 1e-11 with exact arithmetic on rounded inputs. They include eight population settings and neighbors of both service switches. The fixed-fit selective law assigns no changed positives at rate one. The verifier reinstates that exact boundary before checking feasibility.
- Development checks caught a missing audit charge on mandatory zero products and an inappropriate free-refit check for the fixed-fit control. Changed destinations tie only at rate zero in the fixed-fit selective case. The final proof uses an inequality at one. The raw verifier now tests positive mass explicitly before division and verifies the lower bound separately from the strictly better interior interpolation of the two test laws.

## Prior work and scope

[Gouleakis, Tzamos and Zampetakis, Section 2 and Theorem 1](https://arxiv.org/pdf/1709.03926#page=5) study certification by checking validity. [Fu, Li and Liu, Theorem 2.3](https://arxiv.org/pdf/2207.09545#page=5) give an ordered inspection structure with the option to take an unopened box. [Li and Libgober, Theorem 1](https://jonlib.com/assets/papers/DynamicVerificationFinal.pdf#page=14) obtain intermediate verification probabilities from incentive constraints. [Fauß, Poor and Zoubir, Theorem 8](https://arxiv.org/pdf/1811.04286#page=15) analyze minimax sequential tests via least favorable transitions. Here a common joint law couples both branches, the first signal costs money, and the second reveals only provenance. The audit rates follow from sensitivity of endpoint bills to changed destinations. Section 12 compares the assumptions. These are offline results for one record and a truthful audit, with no inference about field performance.
