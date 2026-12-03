# Round 3 theory interface — completed 2026-10-11

**Decision: no new rule adopted; stop this finite-step screening-theory branch.** Two substantive continuation-aware attempts are complete and negative. Experimental compact fixed-width/same-width-from-scratch controls can proceed independently; no experimental source or decision rule was changed.

## Actual paid interface and objective

Every candidate receives its original first epoch; full continuation is executed and observed. Complete candidate midpoint Adam state, the common future batches, continuation gradients and its final losses are available. Only the remaining candidate epoch is targeted. Actual endpoint eligibility is retained: deletion ΔCE≤.002; growth paired mean gain>.002+.5*empirical_SE (ddof1). Score=mean CE+.001*width, ties width then original order. Local regret is the selected eligible score minus the full-menu eligible minimum at the SAME checkpoint and stream. A missed winner identity, local regret and later training/test effect are different quantities.

Round2 scope correction: the old initialized-state pair has different final continuation losses, so an interface observing the paid continuation distinguishes it. It only obstructs the explicitly restricted instantaneous observations, not the present full screen interface. Actual-network training reachability remains unproved. Historical files stay unchanged.

## Completed mathematics

R3-C0: a naive common continuation-loss shift leaves midpoint ranking AND paired eligibility unchanged.

R3-C1/C2: map clipped continuation gradients by persistent neuron IDs, measure one candidate gradient defect at the first remaining batch, and replay the shared stream plus that fixed defect through the complete candidate Adam state. Conditional on true gradient residual envelopes, a first-moment convolution and sqrt(second-moment) reverse-triangle bound control candidate-minus-surrogate parameter error; nonlinear contrast bounds give CE intervals. No hidden features are frozen. The universal residual bound is valid but weak; future actual residuals are an oracle, not cheap observations.

R3-C3: paired-loss secant forecast has rigorous remainder K(K+h)C_i/2 under a simultaneous future discrete-curvature bound C_i. The measured two-prefix-secant estimate Chat is only a hypothesis.

R3-C4/C5: per-example intervals control the exact growth paired SE and deletion gate. With paid eligible continuation as incumbent, discard only soundly ineligible candidates or candidates with lower score>incumbent−epsilon; refit uncertain ones and apply actual gates. Valid intervals imply local regret≤epsilon, without summing epsilon over exclusions. The tested tolerances were0 and.001, fixed before new diagnostics.

## Verified real opportunities, results and costs

Frozen-source replay covers Optical q1 development seeds20111000/01 (24 unique events,92 structural candidates) and eight Pendigits q1 transfer shadow seeds20112200–07 (96 events,368 candidates). q2 Optical records duplicate q1 and are excluded. Menus mix growth/deletion. First/final update counts21/42 and41/82 respectively. No test file or test-metric artifact opened. Required historical aggregate conclusions were already exposed; no formula or threshold is tuned from them.

All start/midpoint/final parameter hashes, per-example losses, common stream hashes, selected paths and original ledgers match saved records. Final p/m/v/age arrays match saved states. Original records do not have per-event optimizer snapshots, so their complete midpoint states are reconstructed from exact replay and newly saved/hashes supplied. Local alternative decisions are not fed into subsequent original paths.

- Universal coupled bounds: all460 candidates refitted;0 excluded. Median mean CE interval widths4652/29938 (Optical/Pendigits).
- Even actual-future-residual bounds: all460 refitted; widths3.04/30.90. They require full candidate gradients anyway.
- Prefix Chat: endpoint interval fails on every one of460 candidate vectors;85304 per-example failures out of464692. Still all460 refitted. The hypothesis fails; the conditional theorem does not.
- Coupled point forecast: epsilon0 misses8/24 Optical and23/96 Pendigits winners; max local regret.108968/.126829.
- Secant point forecast: epsilon0 misses2/24 and8/96 winners; max local regret.000210/.004681. At epsilon.001 it still exceeds that tolerance at5 Pendigits events.
- Original q1 baseline remains0/24 and1/96 misses, transfer local regret.00150624. Its later test improvement cannot certify this local miss harmless.

Remaining full candidate fit/evaluation/copy baseline3.008B+6.620B declared units. Valid coupled screen adds1.558B+3.804B and saves no refits; curvature method adds.248B+.603B and saves none. Anchor work is extra because retained branches restart at midpoint; no reuse saving claimed. Work proxies are not hardware FLOPs. Final exhaustive research run17.36s,137.2MB RSS; first execution18.17s preserved, scientific counts unchanged after numerical-anchor/accounting correction. Full research/shadow cost is separate from deployment savings.

## Handoff

Focused note: `manuscript/paired_allocation.tex`, `output/pdf/paired_allocation.pdf`. Proof source: `research/COUPLED_PROOF.md`. Raw outputs: `results/diagnostic_summary.json`, `allocation_events.csv`, `candidate_diagnostics.csv`,120 event NPZs under `replayed_states/`, and concrete failures/cost in `failure_witnesses_and_cost.json`. Independent review and saved-array checks are under `review/`.

`FORMALIZATION_INTERFACE.md` publishes stable R3-C0–C5/C2a statements, exact hypotheses, dependencies, primary sources and completed source hashes for the separate formalizer. These results are paper-proved conditional claims, **not Lean-verified**. This line writes nothing under formal_verification_20261011/.

No further bound-refinement round or new hard-screen adoption is justified by these results. This is a bounded stop decision, not a universal impossibility for state-aware structural learning or a conclusion about the fixed-width comparison.
