# When two accurate warning rates hide the signal

[Paper](paper.pdf) · [LaTeX](paper.tex) · [Frozen protocol](PROTOCOL.md) · [Issue #186](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/186) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/186#issuecomment-8252773796)

Offline round 014 · Sole writer `theory` · Independent checker `review`

**The advertised warning rates alone guarantee zero gain from buying the record.** Even knowing that exactly 1/16 of records changed leaves the same answer. Every allowance ε ≥ 0 gives both reoptimized learners maximum regret 2.79161331 (rounded). At positive price any policy with positive take-up somewhere strictly worsens that maximum. Declining and using the unaided installation rule attains the bound.

The result concerns worst-case decisions. A specific detector can still help. Here is what changes with the detector assumption at fee 0.01. The entries are the reduction in maximum regret over the best flag-only learner per unit of ε, rounded, for 0 < ε ≤ 0.00074. All cases tie at ε = 0.

| Actual change probability | What is known about the warning | Gain per unit |
| --- | --- | ---: |
| Zero | Either assumption | [15.39330938](../137-theory/README.md) |
| Exactly 1/16 or up to 1/16 | Fresh random bit given change status | [0.17168234](../174-theory/README.md) |
| Exactly 1/16 or up to 1/16 | Only the two group rates | **0** |

## What the learner can see

An older device offers ordered calibration and service votes. Nature sets the joint law of the clean pair, the delivered pair and a warning before any current probes or policy coins. Keep the clean law and both delivered vote marginals including zeros. At every law of change probability a, require joint warning mass 3a/4 on changes and (1−a)/8 on intact records. This allows a detector to target disagreements within either group.

Both learners see two current calibration triples sharing one source and the free bit. Only the buyer can then pay once to see the delivered votes. Neither sees the historical clean pair, change status, retention, population parameters or kernel. Average selection, fees, installation, reads and actual loss on 64 requests before maximizing over populations and laws at each retention. Protect relative to the separately maximized [unaided bill](../101-theory/certificate.csv) plus ε and use the same [informed late benchmark](../77-theory/README.md).

## How the guarantee disappears

1. At the fair population, retention zero and one give different historical agreement rates. Move each ordered table to their midpoint. Use additional changes within each product to attain exactly 1/16. The two warning frequencies both equal 21/128.
2. Move **5/2048** of joint warning probability between agreeing and disagreeing votes within the unchanged group, in opposite directions at the two endpoints. This is enough to match **all 18** bit and delivered-pair outcomes simultaneously. One can instead move that amount entirely within the changed group. No smaller total movement suffices. See Sections 4–6.
3. Interpolate the whole joint law for each intermediate retention. Even revealing the entire report for free leaves the endpoint test weights unchanged. Their mean makes the original installation lottery optimal given every current probe pair. Charging a fee can only increase its test risk.
4. In a separate check, concentrate all unchanged warnings on surviving agreements at retention one. This preserves the delivered table and warning frequency of the fresh-coin control but makes its rounded policy exceed the unaided bill by 0.00673590 at take-up 0.1 after silence on two like nonzero votes, over eight times the allowed 0.00074647. Section 9 explains why the original result holds under its own assumption.

**Information and price.** With only aggregate rates, simultaneous erasure starts at 9/256 change probability. Sections 5–7 give the exact tradeoff under restrictions on both groups and a policy whenever one of three observable scores separates the endpoints and the fee is small enough. At zero price and positive allowance, erasure exactly characterizes zero gain. At price 0.01 a cap of 1/32 permits strict improvement. At 35/1024 the record still distinguishes the endpoints, yet all six conditional purchase prices are negative on one admissible test. The precise positive-fee transition between these caps is open. The assigned 1/16 result has no gap.

## Reproduce

Run in this folder with sibling studies present, using Bash, CPython 3.12 with assertions, the standard library and one thread. The final PDF check uses cached Tectonic 0.17.0 and Poppler. Compare text and URLs since PDF metadata can vary.

```bash
set -eu
sha256sum -c SHA256SUMS
out=$(mktemp -d)
python3.12 -B witness.py > "$out/laws.csv"
cmp laws.csv "$out/laws.csv"
python3.12 -B witness.py frontier > "$out/frontier.csv"
cmp frontier.csv "$out/frontier.csv"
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

[SHA256SUMS](SHA256SUMS) covers every other file here. At base `ef42da8a78ba18c261ada223a4d69506d3b6943f`, [verify.py](verify.py) checks the pinned [prior verifier](../174-theory/verify.py) and [certificate](../174-theory/certificate.csv) and uses their [released dependencies](../174-theory/README.md). It does not import [witness.py](witness.py). [plot.py](plot.py) reads the exact frontier and rounds only for drawing.

- [laws.csv](laws.csv) gives nonzero joint masses by example, retention, clean votes, sent votes and bit. Missing masses are zero. The examples cover least change, targeting either group, splitting the shift, the changed-only threshold and the informative paid counterexample.
- [frontier.csv](frontier.csv) gives change mass, changed-group budget, least unchanged-group budget, actual unchanged shift at rate one and actual changed shift at each rate. The unchanged shift at zero equals the least budget. Units are joint probabilities.
- [Verification](verification.txt) reconstructs raw ordered sign laws, checks all marginal and joint constraints, rebuilds the frontier with a different transport for 348 budget pairs and checks the price formulas against service losses. It repeats the released independent control including all three contacts, eight population settings and neighbors. Proof covers the continuum.
- During development, the first upper bound for delivered disagreements omitted changed inflow. The first unpaid lottery also failed to compensate for replacement of the baseline lottery on paid paths. The grid and raw loss checks caught these respectively. The final formulas include both terms. Summing positive shifts avoids an unsupported absolute value in the exact quadratic field. The figure uses a cached font size after a smaller size failed to load.

## Relation to prior work

[Robust binary testing, Fact 2.8](https://arxiv.org/pdf/2605.24741#page=10) describes least favorable distributions under total variation constraints. The midpoint bound alone says nothing about simultaneous warning outcomes. [Discrete measurement error, Section 2](https://arxiv.org/pdf/2012.12449#page=3) gives the general joint-mass linear programming approach. Here three score inequalities and explicit transports solve feasibility. [Natarajan et al., Lemma 1](https://dept.stat.lsa.umich.edu/~tewaria/research/natarajan13learning.pdf#page=3) explain the inverse channel behind one score. Multiplying the correction by an observed disagreement requires control of conditional bias. [De Oliveira, Ishii and Lin, Theorem 1](https://arxiv.org/pdf/2106.00088#page=13) address arbitrary dependence under known marginal experiments. The delivered experiment here is uncertain, purchase is selective and protection must hold at every retention. This is an offline proof with finite computational checks. It gives no field estimate or learned-detector guarantee.
