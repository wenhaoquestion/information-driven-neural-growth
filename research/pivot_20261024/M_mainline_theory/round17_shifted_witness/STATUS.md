# P09-M17-SHIFTED-WITNESS — completed: central cubic upper bound

Local date 2026-10-25. Authority RESUME10; plan
CONTINUE31_SHIFTED_WITNESS_ZH.md. Only this round is written.

## Mathematical result

For the exact central actual-witness configuration

    P2=12|3456, P3=12|34|56,
    S3=1|2345|6, S4=1|23|45|6,
    rho23<=tU5, x2<=1/2<=x3, t=2T,

with each given layer meeting its actual tUk budget,

    tau2345/T <= 32 [1+log(1/gamma)]^(1/3).

The proof uses true unrestricted Shannon TOTAL denominators and
permits every noncontiguous deterministic at-most output chain.
It assumes neither exact flatness nor affordable matching middle,
and it does not charge 45 or 56 to a U5 budget without proof.
Finite cheap-cross witnesses force U5>0; endpoint posteriors,
ties and zero right-side label masses are handled directly.

The new changed-third-layer chain yields

    tau>rt => L+1>(log 2)(r-2) U3/U5.

The new cross-half entropy-error control yields

    tau>rt and rho345>rtU4 => U3/U5>r^2(U4/U5)/2.

Combining it with the large-U4/U5 and alternative-fine-34 branches
proves, uniformly in the actual t and for r>=16,

    tau>rt => L+1>r^3/128.

Finite inversion gives the displayed constant 32. The main proof
does not need transfer to M16, its old U2-scale obstruction,
an old product theorem, or a general large-t bound.

This is an upper theorem for the central class only. No matching
lower bound is claimed; no M15 lower-family membership is assumed.
The broader configurations and general six-state upper question
remain open.

## Deliverables and review

- THEORY.md: full finite theorem, candidate chains and four prices,
  new coarse and cross-half lemmas, all branches, boundaries and scope.
- RESULT_ZH.md: Chinese result and limits.
- central_entropy.md: complete independent central proof.
- independent_central.md: independently derived central anchor and
  changed-third-layer coarse comparison.
- transfer_bridge.md: direct amplification derivation plus the
  explicitly conditional fixed-threshold transfer interface.
- FAILED_ROUTES.md and protocol.md: rejected implications and resources.
- final_check.md: bounded independent key proof check and main-draft
  integration consistency review, passed.
- validation.json: final local document/control validation.

The independent review found no blocking mathematical or presentation
issue. It checked the new compatible third layer, the U3-scale entropy
obstruction, cross-half logarithmic-error control, every middle/fine
case, the actual four-layer budgets, endpoint divisions, finite
constant 32 and absence of a matching-lower-bound claim. Several
parallel derivations independently reached the same central anchor;
the final review did not restart or broaden the investigation.

## Resources and obligations

Numerical/training runs: 0. Numerical runtime: 0 seconds.
No source scan or diagnostic was needed; TRAINING.lock was unnecessary.
Local document and control checks are not numerical research runs.
No installation, payment, upload, new/contacted user chat, old-round
write, coordinator-control edit, old-proof rerun or later task start.
All historical costs and failures are preserved.

No external originality or neural-network benefit is certified.
Older final mathematical and actual quality/scale/total-cost
obligations remain in force.

## One next question

With the same matching parent/witness and cheap cross-half 23,
does the cubic upper rate hold for actual S3=1|234|56,
S4=1|234|5|6? This is proposed only; no new batch has started.

## Final control observation

At 2026-10-26T01:28:36.074724+00:00, all three live STOP paths were absent.
THREADS selected CONTINUE31_SHIFTED_WITNESS_ZH.md, RESUME10, and
active P09-M17-SHIFTED-WITNESS. No coordinator control was edited.
The final document/link validation is saved in validation.json.
