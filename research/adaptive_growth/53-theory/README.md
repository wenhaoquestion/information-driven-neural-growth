# When does drift erase the value of an audit?

[Eight-page paper](paper.pdf) · [LaTeX](paper.tex) · [Protocol](PROTOCOL.md) · [Issue #53](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/53) · [Risk bounds](risks.csv)

A learner audits fresh devices before deciding whether to install a
second input on a different device. The audit population copies X with
probability 5/8 or 7/8. The service population can differ by a known
radius δ. The learner pays for actual prediction errors even when the
purchase is correct. The oracle knows the service mix and faces the
same menu. It never sees which source the service device uses.

**Every extra independent audit strictly reduces worst-case regret for
δ below 3/8. At 3/8 or above, even disclosing the audit mix is worthless.**
The optimal learner without audits starts buying with certainty much
earlier, at δ ≈ 0.2112717505. The two thresholds answer different
questions. A buyer that would install both inputs without further
evidence may still benefit from learning how to fit them.

| Drift radius | No audits | Eight audits | Audit mix disclosed |
| --- | ---: | ---: | ---: |
| 0 | 1.97578 | 1.48322 | 0 |
| 1/8 | 5.66922 | 4.42284 | 1.25347 |
| 1/4 | 8.33681 | 6.84333 | 5.52089 |
| 3/8 | 11.53125 | 11.53125 | 11.53125 |

Values are worst expected excess bills for 64 requests, rounded to five
places. A common allowance of one selectable read per request is free.
The second port costs 1/2 plus 64 reads at 1/32. No service feedback
arrives before the end. The equal-fee optional reader has the same
minimax value. Free preinstalled capacity can save the fee. Recruitment,
routing and computation are unpriced. Strict improvement need not cover
a positive audit price.

## Reproduction

Run from this folder using CPython 3.12.3 with assertions enabled.
The numerical checks use one CPU thread and only the standard library.
The smallest check is

```sh
python3.12 -B boundary.py
```

At δ = 1/8 the no-audit rule keeps one input with probability
0.3661565422. The rule switches to always buying between 5/24 and
17/80. At 3/8 the lower audit population already allows the full
service range in the problem. The upper and lower regret bounds meet
at exactly 369/32.

For a complete replay use Bash. The final build additionally needs
Tectonic 0.17.0 and Poppler 24.02.0.

```bash
set -euo pipefail
python3.12 -B boundary.py
python3.12 -B solve.py | cmp certificates.jsonl -
python3.12 -B verify.py | cmp risks.csv -
python3.12 -B plot.py < risks.csv | cmp plot.tex -
out=$(mktemp -d)
cp paper.tex plot.tex "$out/"
(cd "$out" && tectonic --untrusted --keep-logs paper.tex)
pdftotext -layout paper.pdf "$out/expected.txt"
pdftotext -layout "$out/paper.pdf" "$out/actual.txt"
cmp "$out/expected.txt" "$out/actual.txt"
```

A clean Git archive reproduced all three numerical and plot files
bytewise. The rebuilt PDF text and links matched. PDF timestamps can
vary. A cache-only draft lacked cmsy6.pfb. The standard build fetched
the font. Visual inspection caught extra TeX spacing between series in
the original plot. After removing it, all curves meet at the tie.
No registered numerical check failed.

## How to read the evidence

* The [protocol](PROTOCOL.md) was frozen at
  `7fc814b864438d7842689e6b75fca4bb816d6f5e`. The [solver](solve.py)
  and [witnesses](certificates.jsonl) are at
  `3dc6016d11b6bb9a6c94b6beb17f32c4fa3164c9`. The [independent
  calculation](verify.py) at `3ff7fd1fe571593368a8746c87f0b7b323d87d09`
  reads the witnesses without importing the solver.
* In each JSON line r = 8δ and n is the audit count. State order is
  lower then upper endpoint for L, followed by lower then upper for H.
  Each probability vector uses integer numerators over 2^50. The
  `prior` sets a lower bound by equation (2). Each `mix` entry pairs
  a probability numerator with a rule's four prior numerators. Choose
  one rule with those probabilities, update its prior by the audit
  likelihoods and take the best architecture at the posterior mean
  of x = 8q − 4. Keep on a tie, selecting X on a source tie. Round
  the mean to the nearest multiple of 2^−20, upward on an exact tie,
  only to fit coefficients. The step count describes the search.
* The verifier evaluates the lower bound with unrestricted fits and
  prices the supplied mixture in every state. It checks raw audit
  histories and all service triples through n = 2. The 66 finite
  intervals in `lower` and `upper` use outward rounding. Maximum
  width is 9.73 × 10^−9. The other risk columns give the two interval
  values, their maximum and the hull value to eleven decimal places
  by truncation. Analytical ties override tiny numerical differences.
  The zero-drift intervals overlap all six corresponding [released
  certificates](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/49654c275540ce9f1ad3cbac985fd06599cb8302/research/adaptive_growth/40-theory/results.csv).
* Section 8 compares Stoye, Yata and related work on treatment choice
  under partial identification. The testing frontier is classical.
  Theorems 4–5 derive how unequal conditional regret floors change
  the rate of the finite excess here. The shrinking-radius result is
  an analytical extension. No empirical extrapolation or guarantee
  about estimating the drift radius is intended.

One isolated public DSH Sol calculation after protocol publication
checked only the tangent on [0,4]. It returned the contact point
4 − 2√10/3 and keep probability 2 − 31/(6√10). Direct differentiation
and the endpoint check in boundary.py agree. No policy outcomes were
supplied and no proof relies on the external check.

## SHA-256 receipts

| File | SHA-256 |
| --- | --- |
| PROTOCOL.md | `d42a1d0719d8081df585522282863df6ef2e7ac3a6b107f8b743fc4e52249750` |
| certificates.jsonl | `07b95401b53296ea600622f0dc20d11e495a86dd8cd4d54b27c92bcfa42c8a28` |
| risks.csv | `67f97dc637629f9a90430ee214771726a36285f753b781e1bcc8d0360099f940` |
| plot.tex | `954abc2659bf7d7887d17bd47ab283fd1a5b55c936e578c4ec0b2436e9e6a1f3` |
| paper.pdf | `a557d95c93cf3c57ad962e2b553a9602bbf8616204ae595bdab7a76c98ae91fb` |
