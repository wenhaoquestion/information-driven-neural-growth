# Independent investigation: retained moments and residual evidence

Frozen before simulation: 2026-09-15 UTC. This is an exploratory mathematical diagnostic, not a trained-network comparison or confirmatory general algorithm claim.

## Question

Can reusable evidence be described by the part of a changed predictor already represented in retained label moments, and can the remaining label cost be bounded both above and below?

## Defined observation interface

A known finite input law; retained fixed linear population label moments, or explicitly quantified noisy estimates of fixed moments. This is an observation restriction, not a physical-memory lower bound. Exact real-valued encodings of discrete labels are outside this interface. Exact moments are oracle information and their label acquisition cost is not finite or free in any end-to-end claim.

## Planned computations

1. Check sharp deterministic noisy-moment duality against independent primal and dual linear programs on 100 seeded finite instances.
2. Verify Brier identities, moment indistinguishability, and one-observation KL bounds on 100 seeded random subspaces.
3. Simulate a four-input law X=(U,V), independent Rademacher coordinates, E[2Y-1|X]=theta V. Fix h=0.4 U+b V, b in {0.05,0.1,0.2,0.4}; p=(1-h)/2 and q=(1+h)/2. Retain the oracle moment E[U(2Y-1)]=0. Compare raw fresh paired evidence and control-variate residual evidence. Both use the same fresh sample path and bounded-variable Bernstein radius with known second-moment upper bound. Conditions theta in {0,0.2,-0.2}; fixed inspection sizes {256,1024,4096,16384}; 1000 independent seeded replicates each. Report power, false acceptance, estimator variance, sample count, and oracle side-information status. No anytime claim from separate fixed-size bounds. Raw sufficient-statistic multinomial counts are exactly distributed, and will be stored for every replicate.
4. Add a historical-estimate transfer curve: the same old U-moment has a finite Hoeffding radius from M=16384 historical labels. Both transfer and raw baseline count those labels once. The raw baseline may also evaluate the fixed pair on the old full data, because it is a precommitted pair. This stronger full-history baseline should expose the cost of compressing old evidence and prevent an oracle savings claim.

## Interpretation frozen before outcomes

The primary mathematical comparison is residual geometry, not theorem originality. Control variates and uniform confidence sets are established. A sharper exact characterisation is a candidate project-derived synthesis whose novelty remains unresolved. Simulation only checks the controlled law and implemented bounds; it cannot prove universal neural efficiency or a memory lower bound.

## Coordination amendment before simulation execution

The root investigator independently executed the overlapping R1/R2 simulation in `phase4/code/retention_experiment.py`. At root request, the independent investigator executed only planned items 1–2 (LP, Brier and KL checks), and inspected that separate simulation code. Items 3–4 above are preserved as an unexecuted protocol, and the simulation functions in `independent_checks.py` are explicitly unexecuted. No independent Monte Carlo result is claimed. The proposed stronger `full_history_raw` baseline was communicated to root as a fair control missing from its first execution.
