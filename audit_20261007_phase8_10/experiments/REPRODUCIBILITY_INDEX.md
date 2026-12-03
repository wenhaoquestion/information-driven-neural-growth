# Reproducibility and evidence index: Phases 8 v1/v2, 9, 10

Prepared 2026-10-07 for C12, with C10/C11 scope checks. The archived scientific scripts were read but **not rerun**. A saved `status: pass`, a source hash, and an execution log are execution evidence; none by itself establishes independent replication. This audit ran only the new scripts in this directory, which leave every prior-phase artifact unchanged.

Path abbreviations below are workspace-relative:

- `E8 = phase8_research_work/research/experiments/`
- `A8 = phase8_research_work/research/audit/`
- `E9 = phase9_research_work/research/experiments/`
- `P9 = phase9_research_work/research/prior_art/`
- `E10 = phase10_research_work/research/experiments/`

## Audit-time executed checks

| Script → output | Actual operation | Result and boundary |
|---|---|---|
| `evidence_receipt_audit.py` → `evidence_receipt_audit.json` | Standard-library hashes, JSON/log comparison, independent partition-label enumeration and arithmetic from saved cell costs | 36/36 Phase 8 manifest entries, four execution maps × five source hashes, seven Phase 9/10 result-to-script hashes and logs reconcile. 108 saved cost arrays reproduce deterministic and convex-hull minima. Phase 10 counts reconcile. Does **not** rerun integrations or old science. |
| `risk_boundary_checks.py` → `risk_boundary_checks.json` | New exact rational boundary checks, with no imports from historical scripts | 127 at-most-budget four-capacity schedules × three sources; 15 non-optimal-report identities; copied-birth, unrestricted-one-unit, signed-input and gradient counterexamples; 441 full-report normalization pairs. Bounded algebra checks, not training or an enumeration proof of universal claims. |

Reproduce these new checks from the workspace root with existing Python:

```sh
python3 cross_stage_audit_work/experiments/evidence_receipt_audit.py
python3 cross_stage_audit_work/experiments/risk_boundary_checks.py
```

The receipt script initially treated one log's integer row count as its JSON row list; the audit-only comparison was corrected to reconcile lengths. This was not an archived science failure. No additional science rerun followed.

## Phase 8: imported v1 and v2 finite computations

The imported v1 source package contains proof/build files and manifests, but no standalone `.py` scientific experiment or raw numerical dataset was found there. The v2 work includes both checks of v1 constructions and new weighted-endpoint calculations. Do not attribute all v2 scans to the fixed v1 asymptotic sequence.

| Script / exact invocation argument | Input | Output and saved execution evidence | Arithmetic / recorded result | Claimed scope and limits |
|---|---|---|---|---|
| `E8/code/run_experiments.py correctness` (imports `hierarchy_core.py`) | Hinge `ε=1/32`; interior n=4,16,64 at `ε=1/16`; 30 channels at n=64, seed 2026100708 | `raw/correctness.json`; `logs/correctness.stdout.log`; `logs/environment_correctness.json` | All 7 coarse, 6 fine, 18 nested choices; float64 kernel quadrature vs 150-digit monomial antiderivatives; observed largest cell discrepancy ≈3.66e−15 | Checks reference formulas, a low-degree integration comparison and feasible-channel inequalities. No stochastic global optimum or interval certificate. |
| `E8/code/run_experiments.py weighted` | `δ∈{.2,.1,.03,.01,.003,.001}`, inner mass `δ^power`, power 1,2,3, four quadratic scales .0625,.25,1,4 | `raw/weighted_endpoint_hinge.json`; `results/weighted_endpoint_hinge.csv`; `logs/weighted.stdout.log`; environment file | 72 float64 hinge/quadratic cases with all 18 hierarchies | Exploratory finite hinge family, not polynomial-degree asymptotics or fixed-weight envelope. |
| `E8/code/run_experiments.py polynomial` | n=16,32,…,8192; `ε=1/16` and retained factors `{1/8,1/4,1/2,1}×16log(n)/n≤1/16`; 24 source-spacing/weight screens at n=1024 | `raw/finite_degree.json`, `raw/quadrature_crosscheck.json`; `results/finite_degree.csv`, `results/spacing_weight_screen.csv`; polynomial log/environment | 28 degree/width rows; 24 screens; Gauss order `2n+2`; comparison order `3n+3` at n=256,2048,8192. Maximum latter discrepancy ≈4.28e−12 | Only three rows, n=2048,4096,8192, belong to the stated v1 width sequence. Fixed width and fractional widths are distinct exploratory families. Exact combinatorics uses numerical costs. |
| `E8/code/run_experiments.py endpoint` | n=128,256,512,1024,2048,4096,8192; `d=(4log n/n)²`; points `(0,2d,1−2d,1)` and weights `(.5−d²,d²,d²,.5−d²)`; 12 channels each at n=128,1024, seed 2026100709 | `raw/endpoint_polynomial.json`; `results/endpoint_polynomial.csv`; endpoint log/environment | Seven rows, orders n+2 and 2n+3, normalizer panels `[0,d/4],[d/4,d],[d,1]`; max observed discrepancy ≈2.03e−11 | Computes the stated finite endpoint family. At r=16384: deterministic ≈12984.7 and stochastic numerical bracket ≈[12586.6,12984.7]. This is a bracket, not a stochastic optimum or a limiting constant. Sampled n do not satisfy every crude sufficient inequality in the asymptotic proof. |
| `E8/code/check_endpoint_mp.py` (imports `run_experiments.py` / `hierarchy_core.py`) | n=128, same rounded decimal d, locations and weights as production | `raw/endpoint_mpmath_crosscheck.json`; `logs/endpoint_mp.stdout.log` | 350-digit polynomial recurrence and antiderivatives; all 11 nonsingleton cells; max relative discrepancy 1.3200247978652275e−14 | Independent integral representation inside the archive, not independent audit-time execution. Decimal inputs represent the float construction; no interval enclosure. |
| `A8/audit_checks.py` | Four rational hinge widths 1/16,1/20,1/100,1/10000; 19 curvatures × five equal-weight quartets; 13 b positions × four ε × three arc points | `A8/audit_checks.json`; script/result hashes in `A8/AUDIT_ARTIFACT_SHA256.json`; imported-source hashes in result | Exact Fraction hinge and 95 polynomial cases (one conflict, max 7/6); 156 floating-point arc-point checks; n threshold 1938, r=7752, log K≈1963.986364 | Old auxiliary finite algebra/geometry check, not a proof of all inequalities or an audit-time rerun. No dedicated stdout log identified here. Its hashes of review files are provenance entries, not scientific evidence of correctness. |

Production quadrature uses nonnegative Jensen kernels, segmented at source locations and means; it does not subtract nearby high-degree generator values. Gauss polynomial exactness applies only in exact arithmetic. The saved arbitrary-precision and changed-order checks are observed agreement, not rigorous floating-point error bounds.

`hierarchy_core.py` enumerates all noncontiguous and contiguous 2/3 partitions. Its stochastic lower construction minimizes the largest coordinate over the deterministic ratio-vector convex hull. Its upper construction evaluates a specified feasible channel or takes the deterministic price, whichever is smaller. Mixture weights in the convex hull are **not** identified with an admissible public-seed-free channel.

`run_experiments.py` hardcodes the input grids; `configs/run_config.json` mirrors them as an execution specification and is not read as a runtime driver. Source/script and configuration changes therefore both require consistency checks. The configuration is explicitly not preregistration. The endpoint evaluator is limited to `[0,1]`; numerical absolute costs normalized there cannot be reused for the full-report interior affine lift.

Retained failures: `logs/endpoint_initial_quadrature_failure.stdout.log` has discrepancy `3.649946259582774e−06` at n=8192 before interval splitting; `logs/polynomial_initial_serialization_failure.stdout.log` records the NumPy-bool JSON serialization error. Final data and all final hashes reconcile. Failure logs document failure and repair history, not extra successful runs.

`render_figures.py` only renders the stored CSV data; `summarize.py` extracts results and creates the summary/manifest. They add no independent science. `logs/reproduce_final.stdout.log` records matching row counts and **31.54739520899966 seconds** summed over correctness, weighted, polynomial, endpoint and endpoint_mp stages, excluding startup/figures. This is a saved execution-duration sum, not a benchmark or this audit's wall time.

Execution environment saved in all four environment files: Python 3.12.14, NumPy 2.3.5, SciPy 1.18.1, mpmath 1.3.0, macOS arm64; thread caps one. These are recorded historical versions, not claims about currently installed dependencies. The final 36-entry `E8/logs/SHA256SUMS.json` and all four five-entry source maps match the current files.

## Phase 9

| Script | Input | Output / execution evidence | Arithmetic / result | Scope and limits |
|---|---|---|---|---|
| `E9/code/check_weighted_reduction.py` | Nine squared-polynomial-plus-1/1000 curvatures, seven rational location grids, six positive weight patterns; separate selected-triple kernel grid | `results/weighted_reduction_exact.json`; `logs/weighted_reduction.stdout.log` | Fraction arithmetic; 378 instances, 7/6/18 combinatorial choices; 12,993 kernel checks; max `100923125182291/35848067202225≈2.815301718` | Finite flat-contiguity, conflict, candidate and mass-directed kernel checks. Does not verify the degree-uniform upper bound or optimize stochastic channels. Full grid encoded in script; result retains summaries and 12 conflict examples. |
| `E9/code/check_coordinate_obstruction.py` | m=4,8,16,32,64,128,256,512; specified `G_m`; points `(0,1/2,1)`, weights proportional to `(1,η,η²)`, `η=10^−3/m⁴` | `results/coordinate_obstruction.json/.csv`; `logs/coordinate_obstruction.stdout.log`; environment in result | Float64 Gauss orders 96/192 per trigonometric/dyadic panel; max discrepancy ≈2.89e−15 | Same-source comparison product `D(P_L)/V(P_L) × V(P_R)/D(P_R)`. Actual three-state hierarchy price is analytically one. Finite choice of η is not a proof of its sufficiency for all m. |
| `E9/code/independent_coordinate_check.py` | m=4,16 and stored production interval values | `results/coordinate_independent_mp.json`; `logs/coordinate_independent_mp.stdout.log` | 100 digits; expanded polynomial antiderivatives for B, adaptive integration for √G; max discrepancy ≈2.25e−15 | Checks four basic interval quantities only. Does **not** independently recompute tiny weighted pair costs, partitions, or the whole m grid. No interval arithmetic. |
| `E9/code/check_indicator_bridge.py` | Three curvatures × three four-state posterior vectors (including all-equal) × three probability vectors; one fixed nested split path | `results/indicator_bridge_exact.json`; `logs/indicator_bridge.stdout.log` | Fraction arithmetic; 27 populations, 108 states, 81 copied-birth/refit transitions, 27 unrestricted one-unit fits; squared birth risk 1/16; gradient risk 2→8 | Exact known-population oracle evaluations. Does not enumerate all growth paths, test report fitting from samples, run a neural optimizer, or prove generalization. Non-oracle risk term and delayed schedules receive additional bounded checks only in the new audit script. |
| `P9/check_exact_asymmetry.py` | Explicit even/odd polynomial moment extremizers at every degree 0–33 | `P9/exact_asymmetry_check.json`; script/theorem hashes in result; no dedicated stdout log located | SciPy roots and Gauss quadrature, 34 checks; largest relative error ≈5.44e−14 | Classical-extremizer consistency; not hierarchy optimization or an interval certificate. Receipt hashes `P9/exact_polynomial_asymmetry.tex`, which differs from final appendix in explanatory/citation text, not displayed mathematics. |

`E9/code/render_coordinate_figure.py` renders saved CSV values and introduces no independent result; figure stdout/stderr and a retained font-cache warning are rendering evidence only. The reproduction shell runs weighted, coordinate, independent coordinate, bridge, and figure scripts in dependency order. It **does not include** the separate P9 asymmetry script; run that separately on an isolated copy when later reexecution is wanted.

All four E9 result-to-script hashes and stdout summaries match. The coordinate result records historical Python/NumPy/SciPy/platform/thread details; the independent mpmath script records precision but not the mpmath library version itself. This is a reproducibility limitation, not evidence of an incorrect result.

## Phase 10

| Script | Input | Output / execution evidence | Arithmetic / result | Scope and limits |
|---|---|---|---|---|
| `E10/code/check_top_capacity_reduction.py` | N=4–8 × five positive squared-polynomial curvatures (degrees 0,2,4,6,8) × three location grids × four weight vectors | `results/top_capacity_reduction_exact.json`; `logs/top_capacity_reduction.stdout.log` | Fraction arithmetic; 300 rows, 807 selected cheapest-pair/coarse-optimum combinations, 49 prices >1; max 20000/10001; 67,860 compatible candidates covered | Exact optimization includes noncontiguous choices. Coarse shapes are one triple or two disjoint pairs; fine pair minimized inside each shape. Full independent set-partition generator checks the coarse-shape set only at N=4,5,6. Universal deficit classification is an analytic premise for larger N. Not stochastic optimization, degree asymptotics or anchor simulation. |
| `E10/code/find_strict_quartet_relief.py` | Reads preceding 300-row result, restricts constant-curvature candidates N>4; stops after candidate 32 | `results/strict_quartet_relief_exact.json`; `logs/strict_quartet_relief.stdout.log` | Independent exact weighted pairwise-variance formula for `φ=x²/2`; N=7 global `10314341331/10144631900≈1.016729`, restricted quartet `2073082097481/2018982631900≈1.026795` | One exact counterexample to **sourcewise equality**, supporting the claimed domination direction. Adaptive targeted search, not exhaustive classification. Reads old candidate definitions but recomputes variance costs. |
| `E10/code/check_tiny_mass_padding.py` | `φ=x²`; core locations `(0,2,3,5)` with equal unnormalized masses; add location −1 with ε=1/10000,1/100,1/10,1/2,99/100 | `results/tiny_mass_padding_exact.json`; `logs/tiny_mass_padding.stdout.log` | Fraction weighted pairwise variance; core price 7/6, each padded price one; exact formulas for flat costs and competitor gap | Five finite values check the wrong padding shortcut. General `0<ε<1` belongs to the analytic proof. Affine coordinate changes and common weight normalization preserve ratios. Does not evaluate far-anchor lower witnesses. |

All three script hashes and log/result summaries match. Counts reconcile directly from the 300 saved rows and `60Σ_{N=4}^8[3C(N,3)+6C(N,4)]=67,860`. The JSON key `all_hierarchy_pairs_evaluated` is broader than the literal implemented operation count; manuscript and report correctly use “covered,” since the fine-pair inner minimum avoids separately computing every maximum. Recorded durations ≈0.5273, 0.03167, 0.001982 seconds are execution receipts, not performance comparisons. No direct stochastic optimization or numerical far-anchor experiment is present.

## Source hashes and replay dependencies

Full Phase 8 hashes are in `E8/logs/SHA256SUMS.json`; the current-file matches were verified without changing it. Main reusable science sources:

| Script | SHA-256 |
|---|---|
| E8 `hierarchy_core.py` | `f30116362fa5ca522295403a74d76c42fbe9c5ecfe2c3f2760c0b6aa507fc582` |
| E8 `run_experiments.py` | `9956efabfa69ee726a91e4c901003bc33dcd1c9c209162ca1a77fbceb8b8de11` |
| E8 `check_endpoint_mp.py` | `3d88bf0da84cde41459dc77c55142710f9bd9ac7cf7a89d35ce2029b05cf1807` |
| A8 `audit_checks.py` | `32301799e82e19c86c3ae03fff269b47d94f11a1d78b3c1275f2e799e5ba5f54` |
| E9 `check_weighted_reduction.py` | `af8c50d588fcfaf9066810df97586a35781874691cd62d97c232a056584a7c1f` |
| E9 `check_coordinate_obstruction.py` | `ce0294748c70d222fa5f33789fba9c3cc2817528095a56f1b46f514cff7c9911` |
| E9 `independent_coordinate_check.py` | `fc778c23a5fe521cf089b388dc30e3103dddedf976d912445b91f540b11a6905` |
| E9 `check_indicator_bridge.py` | `5f776e5d41427ef936052ebd3f4376ae36e98d96373936b42ec7ad5de450b086` |
| P9 `check_exact_asymmetry.py` | `bc6fdcd7f9280bf6cb59b77432d7c69dc52c705561cab2a321bdd31418f2849c` |
| E10 `check_top_capacity_reduction.py` | `324c549af8c568e20d1d0724c82eca736ce5d53c8443f896831f0c2bc33909c9` |
| E10 `find_strict_quartet_relief.py` | `8f23a315b58a6fa7dd19ad66055ca8cbf71d699c0c07d6067a11080be604a9d0` |
| E10 `check_tiny_mass_padding.py` | `9970001decdda6dc4b593692eff03027619a128dc830acacd118013655af5a8b` |

E8 and E9 reproduction shells default to a project-specific absolute Desktop `.venv/bin/python`; portability requires choosing an already installed suitable interpreter via `PHASE8_PYTHON` or `PHASE9_PYTHON`. E8 needs NumPy/SciPy/mpmath/Matplotlib; E9's rational checks use the standard library while its coordinate/asymmetry/figure checks require those numerical/plotting dependencies. E10 scripts use only the standard library and should run in the listed dependency order; the strict-relief script consumes the first script's result.

The original scripts derive output paths from their own locations and overwrite their own JSON/log/figure results. Any future independent rerun should use an isolated copy and retain separate outputs, environment/version records and command logs; this audit did not execute them in place. A8 additionally expects its imported-v1 source path to remain in the copied tree. Build logs, PDFs, review verdicts, ZIP existence and cloud-delivery receipts are separate artifact evidence and do not substitute for scientific execution. This index does not certify external archival/delivery claims.
