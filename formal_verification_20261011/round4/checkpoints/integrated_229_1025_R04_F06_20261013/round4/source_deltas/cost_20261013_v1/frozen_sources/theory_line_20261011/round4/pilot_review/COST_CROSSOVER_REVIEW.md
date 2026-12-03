# R04-T02: cost crossovers in the locked Landsat pilot

Status: independent deterministic accounting review, 2026-10-13 UTC; pending parent/adversarial review. No novelty claim, training, evaluator invocation, raw training/test-data access, or per-example numerical audit. Active CONTROL, authorization, collaboration protocol, task prompt, dispatch log and absent STOP were checked. This review covers costs; the parent owns the full scientific interpretation.

**Useful conclusion.** Scratch's cheaper supplied-width fit does not make the prescribed discover-then-retrain procedure cheaper than delivering screened models. Under the frozen conservative accounting, its extra cost is exactly `all requested-width HPO + M × scratch fit`, positive for every nonnegative M. Amortizing HPO cannot remove a complete discovery fit that is charged again for each delivered fit. A favorable crossover requires a different assumption: architectures supplied or reused without paying a fresh complete discovery run each time. That assumption is a scenario, not a result established by this pilot.

## 1. Inputs and independent checks

Read `results/analysis/{summary,scenarios,seed_records}.json`, the frozen protocol and analyzer, locked stage completion receipts, both selection files, and the conditional-width/pilot-fixed freeze metadata. The check script uses only the Python standard library, exact rational arithmetic and saved metadata; it imports neither the learner nor the analyzer.

The stage receipts/selection/freeze files used here match the final evaluation lock. Their nine stage work totals sum to **527,967,990,994** declared pretest training/search units, matching the lock and summary. The analyzer and protocol hashes match the lock. For each method, eight saved seed records have the prescribed seeds and terminal epoch 120. Ratios below use **ratios of mean complete-run work**, not means of paired ratios. All checkpoint/post-selected-epoch work and the final development score remain charged.

The HPO coefficients were independently reconstructed from locked selections' `tuning_trial_work` values and the analyzer's explicit selection charges: 216 per width, 216 per dynamic arm, and 1,800 for the five-width grid selection. No training-result array was recomputed. The requested width pool is `[15,16,17,18,20]`; `[15,17,18,20]` require new width tuning and width 16 reuses fixed-grid evidence. Grid-best and grid-compact select the identical width-24 configuration and are aliases, not two independent fitted comparators. The saved analysis contains 46 evaluated checkpoint paths, 44 distinct returned complete states, and 56 method-labelled seed records. All 46 executed path costs remain charged; adding costs again for reused method aliases would double-count those paths.

## 2. Fixed coefficients and accounting definitions

Let M be a nonnegative delivered-fit count. Each expression below fixes the observed width pool and uses the eight-seed mean fitting costs. Decimal “B” means $10^9$ declared proxy units, not seconds, hardware FLOPs, or money. Exact integer/rational values are retained in `cost_crossover_calculations.json`.

| Symbol | Definition | Proxy units |
|---|---|---:|
| $D$ | Mean complete screened fit | 4,256,643,231.875 |
| $S$ | Mean complete same-width scratch fit | 1,873,742,995.5 |
| $G$ | Mean grid-compact/grid-best fit | 2,591,673,675 |
| $H_D$ | Screened HPO plus its selection charge | 45,441,759,357 |
| $H_S$ | HPO for all five requested scratch widths | 112,105,520,748 |
| $H_N$ | HPO for the four new widths | 91,215,999,936 |
| $H_B$ | Already reusable width-16 HPO | 20,889,520,812 |
| $H_G$ | Five-width grid HPO and selection | 119,763,439,236 |

In particular $H_S=H_N+H_B$. The frozen analyzer's scenarios are exactly

\[
 C_D(M)=H_D+MD,\qquad
 C_{\rm supplied}(M)=H_S+MS,\qquad
 C_G(M)=H_G+MG,
\]
\[
 C_{\rm conservative}(M)=H_D+H_S+M(D+S),
 \qquad C_{\rm incremental}(M)=H_N+MS.
\]

“Supplied” pays the observed pool's width-specific HPO but excludes architecture discovery. “Conservative” pays a full screened discovery run per delivered scratch fit. “Incremental” explicitly assumes screened tuning, the discovery models, and the reused width-16 tuning were already paid. These are different cost boundaries, not interchangeable estimates of one standalone procedure. The one-fit supplied scenario still pays for the full observed five-width pool; it is not a measured optimized one-fit deployment plan.

## 3. Primary cost barrier versus CE uncertainty

The verified mean work ratios are

\[
 S/D=0.4401926338267816,
 \qquad D/S=2.2717326987200472.
\]

Scratch therefore uses 55.9807% less conditional fitting work and passes its frozen cost condition $S/D\le0.85$. It does **not** pass the full primary condition: the saved scratch-minus-screened CE interval is `[-0.0083260678, 0.0110264446]`, whose upper endpoint exceeds `.005`. This is unresolved CE evidence, not equivalence or demonstrated acceptable loss.

The useful-dynamic classification requires both a lower CE endpoint strictly above `.005` and $D\le1.15S$. The latter already fails deterministically for the frozen cost records, independently of the CE interval. Holding the observed scratch reference fixed, a necessary cost change would be

\[
 D\le2,154,804,444.825,
 \qquad
 D-1.15S=2,101,838,787.05,
\]
\[
 \frac{D-1.15S}{D}=49.3778471099\%.
\]

Thus narrowing CE uncertainty alone cannot turn the current cost records into the prespecified useful-dynamic result. The 49.38% figure is a necessary reduction of this observed mean work at fixed scratch cost, not a prediction that such an optimization is available or would preserve quality.

Every one of the eight paired ratios also exceeds 1.15: the minimum is 1.932529 and the maximum 2.361494. Consequently any common nonnegative reweighting of these existing paired cost records, with positive total weight, still has $\sum_iw_iD_i>1.15\sum_iw_iS_i$. This algebraic robustness does not authorize reweighting the frozen analysis. It also does not extrapolate the observed costs to unseen seeds or datasets.

## 4. Supplied-width and grid crossovers

Since $D>S$, supplied scratch is cheaper than screened precisely when

\[
 H_S-H_D-M(D-S)<0,
 \qquad
 M>\frac{H_S-H_D}{D-S}
 =\frac{533310091128}{19063201891}
 \approx27.9758927266.
\]

Hence screened costs less for integer $1\le M\le27$, and supplied scratch costs less for $M\ge28$. At 27 the scratch-minus-screened difference is `2,325,455,008.875`; at 28 it is `-57,445,227.5`, confirming the inequality direction and strict integer boundary. This crossover says nothing about whether the CE condition holds, and it excludes discovery by definition.

The grid has higher HPO cost but cheaper fits than screened. Therefore grid minus screened is

\[
 C_G(M)-C_D(M)=H_G-H_D-M(D-G),
\]
\[
 M_{\rm tie}=\frac{H_G-H_D}{D-G}
 =\frac{594573439032}{13319756455}
 \approx44.6384617497.
\]

Screened costs less for integer $1\le M\le44$; the grid costs less for $M\ge45$. At 44 the grid-minus-screened difference is `1,063,019,376.5`; at 45 it is `-601,950,180.375`. Both grid labels have this same crossover because their selected fits coincide. The width-16 control has both smaller HPO cost and smaller mean fit cost than screened, so its cost ordering never crosses for $M\ge0$; this does not establish quality dominance.

| Frozen scenario total, B units | M=1 | M=10 | M=100 |
|---|---:|---:|---:|
| Screened | 49.698403 | 88.008192 | 471.106083 |
| Supplied-width scratch | 113.979264 | 130.842951 | 299.479820 |
| Fixed grid | 122.355113 | 145.680176 | 378.930807 |
| Conservative discovery then scratch | 163.677666 | 218.851142 | 770.585903 |
| Incremental scratch after specified shared costs are paid | 93.089743 | 109.953430 | 278.590299 |

All table values reproduce the saved scenario file exactly before rounding. Its M=1/10/100 rows were arithmetic scenarios, not extra executed training cohorts. The 28/45 boundaries use the same assumptions. They are not forecasts that future width frequencies, tuning pools, loss quality, or fitting costs will stay fixed.

## 5. Why conservative discovery never crosses, and incremental cost cannot replace it

Direct subtraction gives

\[
 C_{\rm conservative}(M)-C_D(M)=H_S+MS>0
 \qquad(M\ge0).
\]

The difference per delivered fit is $H_S/M+S$ for $M>0$, tending to the positive constant $S$. Even infinite HPO amortization does not remove the extra scratch fit when every delivered model first incurs a complete screened discovery fit.

The exact reconciliation of the incremental ledger is

\[
 C_{\rm incremental}(M)+\underbrace{H_D+MD+H_B}_{\text{declared already paid}}
 =C_{\rm conservative}(M).
\]

An apparent comparison of `incremental scratch` with `full screened` crosses at $M\approx19.2095$ (first cheaper integer 20), but its two sides charge different already-paid work. This is not an end-to-end advantage. In the literal incremental scenario, the paid screened discovery fits already exist; simply delivering those models needs no additional fitting, whereas replacing them adds $H_N+MS$.

For clarity about the missing premise, suppose a **different prospective reuse scenario** supplies the same reusable width pool without any new per-fit discovery and treats screened HPO as a common sunk cost. Then comparing $H_N+MS$ with $MD$ yields a crossover at $H_N/(D-S)\approx38.2794$, first integer 39. That is a valid conditional calculation, but architecture reuse and invariant future mean costs have not been established here. It cannot be substituted for the frozen conservative scenario or used as a new success criterion.

The sharp accounting conclusion is therefore not “scratch wins after enough repeats” without qualification. It is: **scratch amortization can win only after removing or sufficiently reducing repeated architecture-discovery work from its future marginal cost**. More generally, if an alternative scratch pipeline charged setup $H_A$ and mean discovery cost $A\ge0$ per delivery, its difference from screened would be $(H_A-H_D)+M(A+S-D)$. A large-M cost advantage requires $A+S<D$, or a favorable fixed offset in the exact equal-slope case. For the frozen conservative pipeline $A=D$, this necessary lower marginal cost is impossible because $S>0$.

## 6. Interpretation and limits

The crossover arithmetic concerns declared training/search proxy units. It excludes any unknown accumulated research/design overhead rather than asserting that overhead is zero; saved evaluation/audit/historical costs are separate. Scenario totals must not be added to the 527.968B actual pretest total, nor summed across methods as if shared tuning and aliased models were independent expenditures.

There is a narrow measured conditional cost result: same-width scratch fits are cheaper on all eight saved pairs, and screened has lower measured HPO cost than the exhaustive fixed grid. Neither fact alone satisfies a quality-size-total-cost success claim. CE remains unresolved for the primary comparison; the fixed-grid contrast is descriptive and has different final width. Optimization seeds are not independent datasets, and observed widths are not evidence that every retained unit is useful.

No additional exposed-test fits, post-outcome margin changes, or controller adoption are justified by this accounting. A concrete development prerequisite for any claimed amortized discover-then-scratch advantage is to establish a reusable architecture policy or a cheaper discovery procedure whose charged marginal cost satisfies $A<D-S\approx2.382900236375$B under a prospectively specified quality constraint. This is a necessary cost boundary for a future proposal, not authorization to launch one or evidence that such a policy exists. Existing local birth/orientation formulas do not prove that prerequisite.

## 7. Reproducibility and resource record

The calculation passed exact fraction comparisons and integer-boundary sign checks in **0.0093975 seconds**, one standard-library thread, zero training updates, zero model forwards and no raw-data access. It neither invokes the evaluator nor duplicates the full per-example audit. Timing covers the bounded script's reads/hash checks/arithmetic, not researcher reasoning or complete historical audit work. New artifacts are this note, `cost_crossover_check.py`, and `cost_crossover_calculations.json`, together below 2 MiB. Full hashes for all 19 input files are in the JSON.

| Input | SHA-256 |
|---|---|
| Final evaluation lock | `fc01843f455a6b345603c95d64b98f82f2a94446de244609a4f47945fc16e776` |
| Frozen protocol | `c8bd6b57cd241fe6acb2edbcd43bb23474452b0230dd2335e855bcd3bafb003f` |
| Frozen analyzer | `14c58b9f660f59446e82dc4b713ea91e151f2b0a7cd9e8d4be90c301b18f6a05` |
| Analysis summary | `4e03bb1e03cbf933129bed6ec0301bb5a89a36c944ddb1a664725fb5f1a4eff1` |
| Analysis scenarios | `596cc497f11f6885439d79f277c9075b81d6ed2e0fe533e20dc1c68b0690772e` |
| Analysis seed records | `5071c667410a18553c3f86ddceb610e23833f59be239177058e1424cf608870e` |
| Locked fixed selections | `7008cbd1c32b68f54048dec077d065dfe57c6610baaa4f2f6c0571a68664fb78` |
| Locked dynamic selections | `531693079904cd1abfef5437f468c3b3aa8e5fc1e230d5aee04621f3ce6af7fc` |
| Locked conditional-width freeze | `c2960a0b422b3e9a0335b372fce6990493951488045c0825cf58435c020f3fe4` |
| Check script | `26f623d43700ca1112666eeee0dbd85222fb84e29484db941718a5944a17fe61` |
| Calculation output | `61a7c7b40daebcb480c472af416e699bcb1c05f6163096b3cf1585ed7dda2dc7` |

The inequalities are elementary accounting identities conditional on the saved coefficients, not new optimization theorems or empirical population guarantees. Frozen prior files, peer files and formal files were not edited; no thread messages were sent.
