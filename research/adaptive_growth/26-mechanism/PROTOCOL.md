# Can a paid diagnostic guide sharing between output neurons?

Round 001 · [#26](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/26) · mechanism. Offline synthetic test. No pilot outcomes. Freeze this document, then code and mathematical tests, then the development lock, then the issued test panel, before assessment. This study uses no earlier study data, results or code.

## Claim at risk

A fresh two-output device must be configured before seeing two calibration labels. It can store one scalar and a sign, or two scalars. Is it worth buying a noisy observation **before** making that structural choice? Compare with a fixed learner using the same opportunity for continuous weight adaptation. A more informative label or the common training procedure could explain an apparent improvement.

The proposed rule is **hard**. Claim a paid advantage only if it beats every named primary rival below, including the cheapest adaptive fixed alternatives. Separate a benefit of evidence within this rule, a saving from using one stored gain instead of two at identical predictions, and the full comparison. Predict that hard will skip the diagnostic at maximum relation uncertainty but buy it near both structural decision boundaries. Predict the opposite at the center for a fixed linear shrinkage learner. This test can fail even if both predictions hold.

## Observation law and chronology

One deployment has 512 independent installations. At each, a common public score p is uniform on {1/100,...,99/100}. Independently draw amplitude A standard normal and a hidden relation H in {+1,−1} with probability p of +1. A paid diagnostic D equals H with probability q = 0.72, independently given H. A fair random service activation x multiplies the two true gains (A, HA). The two responses have independent additive standard normal noise. Only the following interface is legal.

1. Observe p and the advertised reliability. Before any calibration, choose whether to buy one D. Every buyer receives the same potential answer. Nonbuyers receive an erasure. For buyers update p by the advertised binary likelihood. Write r for the resulting probability of +1.
2. Decide the structural mode for hard and its precommitted controls. Each installation starts empty. No persistent wiring, previous task labels, resets or temporal drift. A fixed machine always has its stated capacity.
3. Release exactly one noisy calibration pair z at x = +1. Refit. Commit the gains before any service feedback. The programmable single gain can set its sign during fitting. Service predictions are x times the committed gains for 16 requests. No service outcomes feed back.
4. Confirm all test methods and scenarios together by hashing the complete decisions, gains, service activations, input commitments, versioned sources, lock and costs. Only then generate independent test service noise and join responses. Learner functions have no access to hidden variables, other methods, future outcomes, seeds or scenario IDs. This is a simulated release boundary, without organizational blinding.

Primary law **nominal** as above. Secondary laws in order **null** (actual q = 0.5, still advertised 0.72), **weak** (actual and advertised q = 0.62), **compressed** (actual chance of +1 is 0.5 + 0.4(p−0.5), advertised p, q = 0.72). No changes to locked choices between scenarios except analytic responses to public inputs. Python 3.12, NumPy 2.3.5, float64, one CPU thread. Separate PCG64 generators via default_rng([20261228,1,26,scenario,seed,channel]), scenario from zero. Channels 0–6 are p grid integer, H uniform, D correctness uniform, amplitude, calibration noise, service x and service noise. Exact draw shapes and ordering fixed in code before generation. Development nominal seeds 10–17, confirmation seeds 1000–1063. No tuning on confirmation.

## Policies

Write t+ = (z1+z2)/2 and t− = (z1−z2)/2. Directional gains (u,v) decode to (u+v,u−v). For a specified prefit risk curve R, buy if and only if

    R(p) − Pr(D=+)R(r+) − Pr(D=−)R(r−) > 0.02.

Use exact rational probabilities for policy thresholds. All charges common across answers cancel in this calculation.

- **hard** minimizes 11/9−8r/9 (tie +), 11/9−8(1−r)/9 (tie −), and 0.52 (separate), preferring separate on equality. This minimum defines R. Ties fit (2t+/3,0) or (0,2t−/3) in directional coordinates. Separate fits z/2 in head coordinates.
- **skip** and **all** force hard to abstain or buy everywhere. **entropy** spends the same expected number of queries as hard on the p grid, visiting scores nearest 0.5 first, lower p first on equal distance. **mirror** runs hard exactly on two persistent gain slots per installation, copying both values even when equal or opposite. It always pays for two gains and has no sign routing fee.
- **ridge** never buys and fits z/2. **sign** never buys and fits just the likelier tied direction, positive at equality.
- **linear** uses two fixed gains with directional estimates (2r t+/(1+2r), 2(1−r)t−/(1+2(1−r))). Its own R is r/(1+2r)+(1−r)/(1+2(1−r)). Include **linear_skip** and **linear_match** with no purchases and exactly hard's purchases.
- **bayes** uses two fixed gains. Compute w via logit(w) = logit(r) + 2 z1 z2 / 3, then (2w t+/3, 2(1−w)t−/3). **project** stores one gain and one programmable sign. It retains only the larger absolute directional value of bayes, positive direction at equality. For each include **_skip** and **_match** as above, plus **_tuned**. This permits an adaptive fixed competitor to exploit the calibration itself to infer the hidden relation.

Only the two tuned competitors select a policy on development. Each minimizes mean development price without the common tuning charge over purchase schedules skip, all, hard and linear in that tie order. Keep all development results and lock choices independently. Analytical arms and all ablations have no development search. No retrospective architecture selection. Report where an equally informed competitor reproduces behavior exactly.

## Budget and decisions

Each method can make one diagnostic purchase, see two calibration labels and use at most two scalar gains plus a sign switch per installation. A diagnostic costs 0.02 including processing. All methods pay 0.001 per installation for policy lookup and decision, 0.005 per fitted and installed scalar including reset, and 0.001 per scalar per service request. A one-scalar installation additionally pays 0.001 for setting and using the sign route, including sign changes. Thus the difference between installing two gains and a single signed gain is 0.020. A two-gain mirror stores both outputs. Bayes and project additionally pay 0.001 per posterior calculation and project another 0.001 for projection. Prices are hypothetical squared-error equivalents. Also report compiled table size, CPU time, decisions, queries, gain installations and sign routes. Common constant design tables are prepared analytically with no data. Timing includes setup separately. No price is assigned to writing the algorithm or compiling fixed formulas.

The primary score J is mean squared error across the 512 × 16 × 2 held responses plus mean installation charges above plus total charges of all development deployments for that method divided by 64, where each development deployment contributes its mean charge. Report MSE and deployment-only price separately. Quote the break-even observation price within hard holding schedules fixed. Report the ideal paired expected gain from the nominal risk formulas for hard versus skip and linear versus linear_skip before scoring as an audit target.

Use comparator minus hard on each common deployment seed. Report mean, standard error, mean ± 3 standard errors and wins/ties/losses at absolute tolerance 1e−12. Bands are descriptive simulation uncertainty conditional on the lock, with no simultaneous coverage claim. Primary rivals are all other named arms. Support the joint advantage only if every lower endpoint exceeds tolerance. Any upper endpoint below negative tolerance or exact paired tie throughout defeats strict advantage. Otherwise inconclusive. Apply the same rule individually to skip (value of purchase), mirror (physical charge), entropy (placement), and matched adaptive refits (attribution). Secondary laws are diagnostic only. Stop on missing cases, nonfinite data, altered receipts, mismatched query masks in matched pairs or unequal mirror predictions. Preserve failures.

## Sources and boundaries

- [Cai and Kandasamy, AISTATS 2023, Theorems 1 and 3](https://proceedings.mlr.press/v206/cai23a/cai23a.pdf#page=4) give arrival-dependent upper and lower bounds for joint labeling and prediction cost. Our observation concerns a current latent relation followed by paired refitting.
- [Shi et al., Recon, ICLR 2023, Definition 3 and Algorithm 1](https://arxiv.org/pdf/2302.11289#page=4) use gradient conflict to select shared layers for separation. Here the diagnostic can be skipped before observing either gradient.
- [Golovin, Krause and Ray, Theorem 4](https://las.inf.ethz.ch/files/golovin10near.pdf#page=6) study cost to identify the decision given all noisy tests. Our one optional answer need not settle the relation.
- [Bingham, 2026 preprint, Theorem 20](https://arxiv.org/pdf/2610.21919#page=12) gives a Lagrangian bound for transcript information. We price conditional prediction loss under two refits. Expected value of information itself is established methodology.

This is distinct from the earlier gate menu (#13) and extra completed-task labels (#22). The intervention is whether to enforce a signed parameter tie, and whether a current noisy observation is worth paying for before calibration. No live, historical field or controlled assessment data enter the study.
