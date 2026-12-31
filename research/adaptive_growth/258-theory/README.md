# When paying for one more reply changes the installation

[Paper](paper.pdf) · [LaTeX](paper.tex) · [Issue #258](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/258) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/258#issuecomment-8263818055) · [Frozen protocol](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/4bf38644a2c7e1310091ea874a8f12a0104663ae/research/adaptive_growth/258-theory/PROTOCOL.md)

Round 020 · Sole writer `theory` · Independent checker `review` · Offline proof and finite checks

**Yes.** At 0.01 for the record and 0.01 for each reached reply, the buyer can reduce maximum regret at every positive allowance. The decision to buy again after seeing replies matters. Even after seeing the delivered votes, committing to a batch of any size leaves the buyer unable to guarantee an improvement.

| Decision | Compared with the optimal nonbuyer |
| --- | --- |
| Choose the whole count before delivery, or once after delivery | Tie, including lotteries of unbounded support |
| Stop after any reply with a cap of four or six | Tie, even with arbitrary refits |
| Stop by 16, keep both predictors fixed and change installation | Strict gain |
| Stop by 21, audit only disagreements and allow two small refits | Strict gain |
| Fix the original input choices and read both on installation, refit only | Tie, even with unrestricted stopping |
| Free record and replies | Three tie, four suffice by [#253](../246-theory/README.md) |
| Zero allowance | Tie even for free |

The minimum paid cap lies in **[7, 16]**. Its exact value, the best gain and whether the warning improves the optimum are open. For cap 16 the guaranteed reduction is only (25/128) × min(ε, 0.01) × 0.0001. A fair intermediate population actually loses in [the example](verification.txt). Protection bounds the increase at each retention. The strict improvement concerns maximum regret.

## What to verify

1. [Endpoint experiments](tests.csv) and [price ceilings](upper.csv). Each row has a probability mass in units of 1/128 and a single error rate at an ordered tuple. Take each weight **once per index** within test and endpoint. Split it equally with the sign reversal of the whole law. [bounds.py](bounds.py) checks the 72 components including all budgets. Paper Sections 4–6 use the same experiment for every decision within each class. A word has one shared latent bias, charged on each continuation. For a batch of at least 76, disclosure of that bias at the 76-reply price dominates the entire batch. This shortcut applies only to committed counts.
2. [Fixed predictors](fixed.csv) and [disagreements only](policy.csv). Section 8 specifies the acquisition and skip lotteries. On audited products a missing reachable row continues. Otherwise the three probabilities in millionths are continue, install and use one input. No hidden quantities enter these rules. The first table uses either nonzero sign. The second uses only the negative sign and always takes one input on positives. Zero products never buy replies.
3. [Backward certificate](fixed.py) and [forward certificate](certify.py). Both consume the saved witnesses directly. The first imports the common subdivision routines from the second. [Fixed output](fixed.txt) and [refit output](certificate.txt) certify the entire error intervals using rational Bernstein coefficients. Sections 9–10 transfer these inequalities to every permissible population and joint law, paying the record fee even on zeros.
4. [Second calculation](check.py) uses the CSVs alone. It evaluates Bayes costs by summing squared errors over signs, reprices all six bounds, compares continuation mass against mean terminal length and checks sample bills. It also enumerates the separate three-reply bit exercise from the protocol. The floating point service check supplements the rational proofs. [Figure source](plot.py) reads the two saved result files.

## Search and audit record

Compared with [the previous advance price test](../246-theory/prices.csv), the new lower bound allows selection after seeing the votes. The two adverse experiments differ. No bound here combines their policy classes by letting a buyer select a class after seeing the history. Section 12 compares specific results on costly sampling, recursive sequential tests, randomized stopping and simulation of a Bernoulli coin. The contribution is the separation at these prices under one hidden tuple and the retention constraints. We make no general priority claim about optimal stopping.

The numerical search used linear constraints on prefix reach mass and terminal probabilities at selected biases. Another search varied candidate adverse tables and mixture weights. Only the exported rational witnesses are inputs to the proofs. No solver, random seed, search convergence or grid assumption is needed for verification.

- An early search restricted to negative products and fixed predictors failed to certify a gain even at cap 30. A numerical attempt with variable fits at cap 12 also failed to return a usable solution. Neither proves impossibility. The two-sign rule and the refitting rule are separate constructions.
- Aggregating error atoms without a decomposition could give several rates to the same tuple. The proof uses complete laws with unique tuple rates. Mixtures average risks across those laws.
- Before certification, rounding the fixed rule at positive product, 12 replies and one positive reply gave the invalid triple (0, 1000002, −2). The saved row is (0, 1000000, 0). Restoring the invalid triple in a scratch copy fails the probability check in `fixed.py`.
- In an initial replay, omitting the immediate stop on positive products for the negative-only rule caused the terminal mass assertion to fail. The independent checker now encodes that branch explicitly. Neither correction changes the frozen protocol.

## Reproduce in this folder

Use Bash, CPython 3.12.3 with assertions enabled and the standard library. The first four programs suffice for numerical verification. For the figure and paper use Tectonic 0.17.0 with cached packages, Poppler and GNU coreutils. The manifest covers all files except itself. Build in a fresh temporary directory. Compare extracted text and URLs because PDF generation metadata can vary.

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
out=$(mktemp -d)
python3.12 -B bounds.py > "$out/upper.csv"
cmp upper.csv "$out/upper.csv"
python3.12 -B fixed.py > "$out/fixed.txt"
cmp fixed.txt "$out/fixed.txt"
python3.12 -B certify.py > "$out/certificate.txt"
cmp certificate.txt "$out/certificate.txt"
python3.12 -B check.py > "$out/verification.txt"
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

The study is self-contained for these runs. Links to previous results refer to the released tree at base `b4dadaab28d9b277d663129d884df8109a066fd1`. No original study files changed. No field measurements or prospective outcomes were used.
