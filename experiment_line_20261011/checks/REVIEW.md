# Independent implementation and design review

Status: completed for the benchmark implementation and all 127 saved smoke/development/pilot trajectories. No numerical or structural implementation blocker was found. This is an internal independent-agent audit, not external replication, a proof of historical completeness, or evidence of algorithmic superiority. The reviewer did not author or modify the scientific implementation.

## Scope and evidence

The reviewer read the experiment protocol and experiment/theory interface, the new synthetic mechanism protocol, the earlier empirical assessment, the old quadratic implementation, `code/adaptive.py`, and `code/run_benchmark.py`. The reviewer's authored outputs are confined to this `checks/` directory. The parent author remains responsible for scientific code and reports. The audited numerical implementation hash is `f39cc01147953a3ebe924dc01df6a07464ff8f6b410cd469c788c7a210e49849`; archived snapshots separately preserve the initial smoke source.

Executed data audit: `data_audit.py`, with complete saved output in `data_audit.json`. The archive contains the official 3,823 training and 1,797 testing rows, each with 64 finite integer features in [0,16] and one integer label in [0,9]. There are no exact feature-vector overlaps between official splits. No fitted model or predictive test metric was used by this check. The original names file describes disjoint training/test writer groups. Dataset format auditing is distinct from predictive test-set access and should be stated as an explicit exception to any literal claim that the test file had never been opened.

## Design assessment before execution

The primary protocol correctly calls the benchmark exploratory. Repeated structure-holdout use makes the empirical standard-error threshold a heuristic, not a calibrated test. Six optimization seeds on one fixed training/structure/development split provide neither six independent datasets nor a new task-population confidence guarantee. Post-training test feedback must not cause configuration, seed, method, or selection-rule revisions within this pilot.

Candidate continuation, growth, and deletion need identical refit minibatches and update counts. Every rejected branch and every proposal/ranking/validation operation must enter training-cost accounting. Matched selected-path epochs and matched total work answer different questions; the protocol distinguishes them. Dynamic final-width scratch results inherit an architecture-discovery dependency, so an end-to-end interpretation includes discovery cost.

The tanh change makes zero-incoming births differentiable and function preserving without an arbitrary ReLU derivative-at-zero convention. Physical tensor slicing, preserved old optimizer ages, zero new optimizer states, and actual branch reconstruction were independently checked below. A correct implementation is not evidence that the controller improves efficiency.

The separate quadratic mechanism protocol is appropriately bounded: H/D/L share fitting opportunities, D discards the computed informative direction, L is an implementation equality control, and efficient random R can use all its budget. Same-update causal interpretation and same-proxy algorithm interpretation remain separate. D/L equality is not an extra independent replicate.

## Findings and dispositions

1. The initial top-level protocol said the test file would first be loaded after model lock. The reviewer had already read it for a data-integrity audit without predictive evaluation. The author corrected the protocol to distinguish format auditing from predictive evaluation.
2. The initial cost proxy counted final copied state once, although growth/deletion first deep-copy source arrays and then resize/slice. Before development, the author introduced the conservative declared charge `4 * (source state words + destination state words)`. Smoke snapshots were preserved. This repairs the missing operation category; it does not make the work proxy exact hardware FLOPs or measured memory traffic.
3. The initial cost-capped fixed scratch arm omitted its final gate-monitor cost. Before development, the author reserved and charged final monitoring inside the same cap. The independent synthetic cap check and all six actual capped runs comply with their recorded caps.
4. Initial development selected the lower learning-rate grid boundary for five methods. The author retained those 42 runs and initial selection, documented a development-only extension, and ran both additional rates on all seven methods and both original development seeds. All 70 development trials remain saved; final selected rates are interior to the pooled five-rate grid. Independent reconstruction confirms selection uses mean development CE only and that pilot rates match the frozen choices. This is adaptive development, not confirmation or exhaustive tuning.
5. Probation is implemented as `event_index - born_event_index >= 2`. Initial units use birth index zero and can enter ranking at epoch 8, with a structural decision at epoch 10. The exact event-index convention should take precedence over a literal claim of two completed training periods before ranking.
6. The nominal 600-second stage guard is checked between main trajectories; it is not a preemptive hard timeout inside a trajectory, and the fixed-final loops have no corresponding check. Completed stages were comfortably within the bound. Describe this as a checked wall-time guard, or strengthen interruption behavior before materially longer runs.

## Executed independent checks

`audit_adaptive.py` uses synthetic inputs only. Its saved result is `adaptive_audit.json` and a sample full event trace is `synthetic_audit_trace.json`.

- Every parameter's central finite-difference gradient agrees with the analytical derivative; maximum absolute error is below `7.6e-10`.
- Birth changes logits by at most `1.11e-16`, while born incoming parameters have a nonzero task gradient. All old parameters, moments, variances, and ages are preserved; newborn state is zero. The first newborn Adam update was checked against the age-one formula after seven previous incumbent updates.
- Removing two units reduces actual dense parameter shapes and agrees with zeroing those units' outgoing contribution to `2.22e-16` in logits. Retained optimizer states and unit identities slice correctly.
- Instrumenting actual inputs passed to the gradient routine proves identical replay minibatch input/label sequences across continuation and both growth alternatives. This is stronger than merely comparing stored hashes. All rejected-branch training visits are included in the ledger.
- Deterministic repetition reproduces the final model hash and cost. Artificial audit-only thresholds exercised actual growth and actual deletion. These are correctness checks, not scientific experimental runs.

`audit_saved_runs.py` checks saved outputs without predictive evaluation. `saved_run_audit.json` records:

| Stage | Planned and completed trajectories | Reconstructed adaptive decisions | Recorded failures |
| --- | ---: | ---: | ---: |
| Smoke | 3 | 2 | 0 |
| Initial development | 42 | 216 | 0 |
| Additional development rates | 28 | 144 | 0 |
| Exploratory pilot | 54 | 216 | 0 |

The 2,672 fit / 571 structure / 580 development indices are disjoint and cover all 3,823 official training rows. Every planned seed/method/rate combination occurs exactly once. Frozen source snapshots and split hashes match. All 578 saved adaptive decisions were reconstructed from raw per-example candidate losses using an independent formula, including eligibility, score, and tie-breaking. Selected candidate hashes equal saved checkpoints. All final parameter shapes, finite values, unit identities, coordinate optimizer ages, and post-birth update counts verify. All selected and rejected branch fit-work sums equal their ledger entries. All six cost-capped models remain below their caps. All 54 pilot model hashes and recorded run hashes match the pre-evaluation lock.

The `run` API receives only fit and structure arrays. Static inspection of the stage runner shows official test arrays are parsed for predictive use only in the separate locked evaluator. Development metrics are computed outside the learner and determine only the saved development-stage rate selection. Local source/lock inspection and reproducible records support this implemented discipline; they are not external blinding or proof that no unrecorded process ever ran.

The independent reviewer read the existing locked test summary only after the final models and evaluation lock existed. No new predictive metric was generated by reviewer scripts, no configuration was revised in response, and no new scientific trajectory was launched by the reviewer.

## Scientific interpretation of the completed pilot

The controller actually makes learning-dependent decisions and changes dense shapes. Across six full-controller runs there were 13 selected growth events and 11 selected deletion events; final widths were 23, 20, 24, 24, 22, and 18. Two runs selected no deletion, which is consistent with an adaptive rule. Random-direction full control had 8 growth and 13 deletion events. These observations establish functioning adaptivity, not an efficiency advantage.

The saved locked test summary is unfavorable to the claimed usefulness of the growth trajectory. At the exact same discovered final width, fixed-from-scratch has mean CE 0.1400 versus 0.1492 for full adaptivity and mean accuracy 95.650% versus 95.279%. Its standalone fitting proxy is 1.744 billion versus 7.242 billion for full adaptivity (about 4.15 times less). The architecture-discovery cost must still be included when interpreting scratch as an end-to-end procedure. The result nevertheless fails to establish a beneficial growth trajectory over training the discovered width directly.

Full adaptivity reduces mean final width from 24.67 to 21.83 versus growth-only, about 11.5%, but increases mean training proxy by about 86.5%, without an observed mean quality gain. Cost-matched scratch reaches higher accuracy but worse CE; these endpoints should remain separate, and CE alone does not diagnose calibration. Random adaptive directions are narrower and have higher accuracy but worse CE than full SVD-directed adaptivity; differing development-selected learning rates make this an algorithm comparison, not a matched-direction mechanism intervention.

Remaining scientific limitations include a single small task/split, only six optimization randomizations, reused structure validation, heuristic thresholds, fixed candidate locations and opportunity periods, incomplete width-specific tuning for scratch, deliberate wasted SVD cost in the scheduled-random equal-proposal control, and an analytical cost proxy. The separate quadratic study includes an efficient full-budget random control but does not validate this benchmark controller. The benchmark supports continuing as a falsifiable engineering/research prototype, while rejecting any present claim of universal or demonstrated end-to-end training efficiency.

## Reproduction

From the project root, using the existing environment:

```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python experiment_line_20261011/checks/data_audit.py
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 .venv/bin/python experiment_line_20261011/checks/audit_adaptive.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python experiment_line_20261011/checks/audit_saved_runs.py smoke development development_low pilot
```

Audit totals are implementation-verification counts and must not be presented as additional independent scientific replicates.
