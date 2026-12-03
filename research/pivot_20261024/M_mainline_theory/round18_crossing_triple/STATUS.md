# P09-M18-CROSSING-TRIPLE — completed: crossing-triple cubic upper bound

Local date 2026-10-25. Authority RESUME10; current plan
CONTINUE32_CROSSING_TRIPLE_ZH.md. Only this round is written.

## Mathematical result

For the actual witnesses P2=12|3456, P3=12|34|56,
S3=1|234|56, S4=1|234|5|6, and cheap cross-half 23,
each at the prescribed same-source threshold t=2T,

    tau2345/T <= 32 [1+log(1/gamma)]^(1/3).

The proof uses original masses and true unrestricted Shannon
TOTAL-risk Uk, allowing arbitrary noncontiguous deterministic
at-most output chains. It assumes neither exact flat optimality,
an affordable matching fourth layer, nor rho34/rho56<=tU5.
Finite cheap cross-half witnesses imply U5>0; ties, endpoints,
and zero tail-label masses are handled explicitly.

The supplied group coarse inequality retains its actual denominator:

    L+1>(log 2)(r-1) U2/U4.

When lambda=U4/U5<r, the two failed matching repairs force
U3>2(r-1)U4. This pays the third-layer cost in a new complete
triple345 repair; failure then forces an entropy comparison yielding

    U2/U4 > r(r-1)t lambda/8.

When lambda>=r and t<=r/2, two true flat-four competitors with
cheap23 force 45 and 56. Whether 34 is affordable or expensive,
the resulting anchors again force quadratic U2/U4. Large t uses
only the accepted M8 whole-chain statement. Uniformly for r>=16,

    tau>rt => L+1>r^3/256.

Finite inversion gives the displayed constant 32. This is an upper
bound for this exact subclass only; there is no matching-lower-bound
or Theta-order claim, and no M15 source membership is assumed.

## Deliverables and checking

- THEORY.md: full finite theorem, all actual candidate-chain prices,
  new triple repair, all lambda/fine-price/t cases, endpoint treatment,
  inversion and scope.
- RESULT_ZH.md: Chinese result.
- middle_branch.md: complete small-lambda proof.
- fine_branch.md: complete large-lambda proof and old large-t input.
- independent_route.md: auxiliary internal-34 risk bound and cut
  restriction, not needed by the main theorem.
- FAILED_ROUTES.md, protocol.md: route history, scope and costs.
- final_check.md: bounded independent branch/key proof check and
  main-draft consistency review, passed.
- validation.json: final local document/control validation.

The independent reviewer checked both new branch proofs once and
then checked the main manuscript for integration consistency. No
blocking mathematical or presentation correction was needed. The
review covered the exact C345 third risk, proof of its affordability,
retention of the U4 coarse denominator, all lambda/t/fine-price
alternatives, zero-label denominators, the accepted M8 statement and
its boundary extension, the finite constant 32, and the limited scope.

## Resources and preserved obligations

Numerical/training runs: 0. Numerical runtime: 0 seconds.
No parameter scan, numerical diagnostic or source enumeration was
needed. TRAINING.lock was unnecessary. Local document/control
checks are not numerical research runs. No installation, payment,
upload, new/contacted user chat, old-round write, coordinator-control
edit, old-proof rerun, or later task start. Historical results,
failures and costs remain unchanged.

No external originality or neural-network quality/scale/total-cost
benefit is certified. Older final mathematical and actual
quality/scale/total-cost obligations remain in force.

## One next question

With the same matching P2/P3 and cheap23, does the cubic upper
rate hold with actual S3=1|2345|6, S4=1|234|5|6? This different
third-layer interface is proposed only; no new batch has started.

## Final control observation

At 2026-10-26T01:46:47.025942+00:00, all three live STOP paths were absent.
THREADS selected CONTINUE32_CROSSING_TRIPLE_ZH.md, RESUME10, and
active P09-M18-CROSSING-TRIPLE. No coordinator control was edited.
The final document/link validation is saved in validation.json.
