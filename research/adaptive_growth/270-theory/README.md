# One more batch can pay if the predictors change

[Paper](paper.pdf) · [LaTeX](paper.tex) · [Issue #270](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/270) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/270#issuecomment-8265207206) · [Protocol frozen before testing](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/62a0026f0fcd0d2de0a7cccf87149bc7ce491907/research/adaptive_growth/270-theory/PROTOCOL.md)

Offline round 021 · Sole writer `theory` · Independent checker `review` · Proof and finite checks

**One chance to extend is enough with refitting.** A buyer can start with at most three replies and then make a deterministic choice between stopping and buying exactly eleven more. The full schedule appears on page 8. With the original predictors fixed, even randomized choices of both lengths cannot guarantee a gain through 21 replies.

At a fee of 0.01 for the record and 0.01 for every purchased reply, the comparison is the same for total caps 16 and 21. Each entry compares maximum regret with the best nonbuyer for every positive protection allowance.

| Available purchases after delivery | Original fits | Free refitting |
| --- | --- | --- |
| One batch, [#264](../258-theory/README.md) | Tie | Tie |
| Two batches, this study | Tie | Strict gain |
| Decide after each reply, [#264](../258-theory/README.md) | Strict gain | Strict gain |

The original fits are the original single and dual predictors at the working mean in Section 3. The result leaves other preselected fits open. Keeping the original input choices and both reads on installation, refitting alone also ties by [#264, Section 7](../258-theory/paper.pdf). At zero allowance all paid classes tie.

The minimum number of batches for strict gain is two with refitting at either assigned cap. The smallest total cap for two batches with refitting lies in **[7, 13]**. Whether two batches attain the sequential optimum is open. The guarantee is small and an [intermediate population](verification.txt) loses. The protection requirement bounds the increase in the worst bill at each retention.

## Reading the evidence

1. [Endpoint test](tests.csv) · [Pricing code](price.py) · [Ceilings](prices.csv). Interpret each weight once per endpoint and index, split evenly with the simultaneous sign reversal of both pairs. The 400 rows use masses in units of 1/128 and give one error probability per tuple in each base law. The checker validates all 48 components and prices every first length, prefix count and feasible second length. Sections 4–6 justify using counts even against arbitrary order-dependent lotteries. Gross upper bounds with fixed fits reach at most 0.009926 before the 0.01 record fee. The rows labeled `free` allow refitting and still charge both fees. They show the limits of this particular test. The one-batch tie uses [the earlier common test](../258-theory/upper.csv).
2. [Lengths](buy.csv) · [Predictors](fits.csv). Section 7 gives the record and skip probabilities. Zero products never buy replies. Select cap, warning and nonzero product sign. In the length file the sum of weights over extra lengths is constant in the first count of ones for each first length. Normalize these sums to choose the first length, then normalize the corresponding row group to choose the second length. In the predictor file use total replies and total ones. The final three entries in billionths are the installation probability and two shifts of the fit parameter. Every paid history has an action. The warning, delivered votes and replies are observable. No true change status, error rate or population parameter is used.
3. [Rational verifier](prove.py) · [Certificate](certificate.txt). It checks the length distributions, every reachable terminal cell, the caps and all 48 conditional polynomial bounds across the full error intervals. Sections 9–10 give the population transfer including the warning-specific record charges. Each policy has a guaranteed reduction of at least (25/128) × min(ε, 0.01) times its floor below.

| Policy cap | Restriction on timing | Floor |
| --- | --- | --- |
| 16 | Every positive first length is three | 0.00002 |
| 14 | Buy zero or eleven more by a deterministic rule | 0.00002 |
| 13 | Both lengths can vary | 0.00001 |

4. [Independent calculation](check.py) · [Output](verification.txt). Direct sign-level losses and separate binomial sums reprice all twelve ceilings. Forward replay compares prepaid fees to terminal lengths and checks policies on every base law and a legal interior example. These floating point checks complement the rational proof. The separate bit example is enumerated over ordered words with exact fractions. [Figure code](plot.py) computes conditional mean purchases from the cap-14 schedule.

## Search, failures and scope

Section 12 compares the recursion and guarantee with Novikov, Jennison and Turnbull, and Xing and Fellouris. The new comparison is the change in the value of refitting when only one extension is available under the released model. The result makes no priority claim about sequential testing methods.

Exploratory linear programming searched over mixtures of complete laws and mixtures of deterministic schedules. Trial law weights led to best responses by backward pricing. Trial constraints at selected biases led to additional candidate schedules. The exported rational laws and policies suffice to prove the statements independently of any optimizer, convergence or grid.

- Early constant shifts in the two predictors failed to certify a gain. An initial search implementation used the single-input reference with an inconsistent sign, stalling at the no-audit rule. Rewriting the action as the installation saving over the original single and subtracting the same reference throughout corrected the search. The direct check uses raw losses.
- A relaxation that drops zero-product changes cannot prove protection. The final changed-record bounds cover zeros explicitly. Directly reusing numerical grid minima also missed small between-grid deficits. The verified lower lines include slack and are certified after rounding.
- A cap-13 search limited to at most three initial replies and an extension of ten was inconclusive. The cap-13 witness allows several lengths. The deterministic extension of eleven is a separate cap-14 result.

## Reproduce in this folder

Use Bash, CPython 3.12.3 with assertions and the standard library. The first three programs are sufficient for the numerical proof checks and independent replay. For the figure and paper use Tectonic 0.17.0 with cached packages, GNU coreutils and Poppler. Rebuild in a fresh directory and compare extracted text and URLs because PDF timestamps can differ.

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
out=$(mktemp -d)
python3.12 -B price.py > "$out/prices.csv"
cmp prices.csv "$out/prices.csv"
python3.12 -B prove.py > "$out/certificate.txt"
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

The commands use only this folder. [SHA256SUMS](SHA256SUMS) covers every other file. Prior inputs are linked at the released tree based on `5890461db6c913833a77faac57ba379d10296fca`. No original evidence changed. There were no held data, field outcomes or predictions.
