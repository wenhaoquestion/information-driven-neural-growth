# Archive audit for architecture-matched scratch comparisons

Date: 2026-10-11. This audit reads saved run metadata, cost records, model tensors, protocols, and manifests. It performs **no training or new predictions** and does not parse test metric files or use test outcomes to choose settings. Manifest verification necessarily hashes all listed artifacts, including test-result files, without interpreting their contents. All writes are confined to this directory.

The complete extraction is in [ARCHIVE_AUDIT.json](ARCHIVE_AUDIT.json), with [reproducible audit code](audit_archive.py). The code directly verifies model hashes, dense tensor shapes, allocated counts, and nonzero counts for all 188 extracted run records. It also re-sums every extracted learner ledger and checks final-development scoring costs against the common operation formula.

## Integrity of previous evidence

| Manifest | Listed files | Matching | Missing | Mismatched |
|---|---:|---:|---:|---:|
| First milestone `SHA256SUMS.json` | 558 | 558 | 0 | 0 |
| Round 2 `SHA256SUMS.json` | 739 | 739 | 0 | 0 |

Manifest hashes are respectively `791ae0d9076c053499a887eb43cc9cef2ac58d805cd76564c67138f99fc56917` and `67f4140d508714e52792d469cb4e34fe73d986b1887075c590efde402066aa90`. Previous records were not edited. In particular, the original report's allocated/nonzero-count error remains accompanied by its round-2 erratum rather than a silent revision.

## Pendigits: saved pilot architecture and cost

All three requested arms used frozen lr .01 and 60 selected-path epochs, on the same training-side split. `Work` below is saved learner work in billions under the round-2 Stage B accounting basis. Full integer counts, structural work, development-scoring work, time, model hashes, and source paths are in [pendigits_pilot_width_costs.csv](pendigits_pilot_width_costs.csv).

| Seed | Cached width | Cached work G | Screened width | Screened work G | Grow-only width | Grow-only work G |
|---|---:|---:|---:|---:|---:|---:|
| 20112200 | 15 | 2.797754 | 15 | 2.269916 | 16 | 2.098661 |
| 20112201 | 16 | 3.088495 | 17 | 2.549509 | 20 | 2.392883 |
| 20112202 | 16 | 2.867399 | 16 | 2.331224 | 16 | 2.098661 |
| 20112203 | 13 | 2.686269 | 13 | 2.164819 | 16 | 2.098661 |
| 20112204 | 14 | 2.686397 | 14 | 2.163954 | 16 | 2.098661 |
| 20112205 | 15 | 2.728236 | 15 | 2.213704 | 16 | 2.098661 |
| 20112206 | 15 | 2.742139 | 15 | 2.190176 | 16 | 2.098661 |
| 20112207 | 14 | 2.714204 | 14 | 2.187432 | 16 | 2.098661 |

Distinct widths are cached `{13,14,15,16}`, screened `{13,14,15,16,17}`, and grow-only `{16,20}`; the union is **{13,14,15,16,17,20}**. Twenty-four dynamic seed/arm comparisons map to **16 unique (seed,width) scratch runs**, if the same scratch optimizer setting and randomization are shared whenever both seed and width match. The JSON lists every dependency. Reuse is computationally valid but produces shared controls and dependent contrasts, not additional independent replicates.

## Pendigits: all 56 development trials

The frozen grid contains seven arms, two seeds `{20112100,20112101}`, and four rates `{.001,.003,.01,.03}`: exactly eight trials per arm. The first 42 trials and symmetric 14-trial extension are all included. All recorded selected rates are .01. Selection metrics themselves are deliberately not exported by this audit.

| Arm | Trials | Learner work G | Development scoring G | Combined selection work G | Learner seconds |
|---|---:|---:|---:|---:|---:|
| Original | 8 | 40.221185 | 0.021943 | 40.243128 | 9.006450 |
| Cached | 8 | 28.734552 | 0.021943 | 28.756494 | 7.440740 |
| Screened | 8 | 22.286829 | 0.022330 | 22.309159 | 6.256600 |
| Grow-only | 8 | 22.490160 | 0.028137 | 22.518297 | 4.922068 |
| Fixed 8 | 8 | 4.085927 | 0.009554 | 4.095481 | 2.147591 |
| Fixed 32 | 8 | 15.113557 | 0.034331 | 15.147889 | 2.800459 |
| Scheduled GradMax | 8 | 15.435178 | 0.050849 | 15.486027 | 2.898800 |

Total declared selection work is **148,556,475,173**. This includes training and every saved final-development scoring call, but excludes separate Optical screen selection, smoke/reproduction runs, and observer shadows; these are additional research/discovery expenditures when claiming a complete research procedure. Recorded scoring wall times are separate in [pendigits_tuning_costs.csv](pendigits_tuning_costs.csv) and [pendigits_tuning_totals.csv](pendigits_tuning_totals.csv). Wall times from these short historical runs are descriptive and can reflect host contention.

Equal numbers of rates and seeds give equal trial opportunities, not equal work. The dynamic methods fit structural branches and reuse a structure holdout internally. Fixed methods are considerably cheaper per trial. A method-wide work-matched search should declare a total tuning cap and charge unsuccessful trials and scoring under that cap. It should not claim equal compute merely because each candidate width receives the same number of rates.

An architecture-specific scratch diagnostic can instead deliberately give each discovered width the same four-rate/two-seed grid, while clearly reporting its larger aggregate search. The six widths would require **48 trials**, compared with eight for a single dynamic arm. With the unchanged round-2 fixed runner, 60 epochs, 5,242 fit rows, 1,120 structure rows, 1,132 development rows, and batch 128, its declared cost is analytically

`learner_work(h) = 57,435,576*h + 51,256,240`

`development_scoring_work(h) = 129,048*h + 161,876`.

These formulas agree with every archived fixed8/fixed32 development trial. The hypothetical six-width grids cost **46,217,183,808**, about 2.07 times screened's historical tuning expenditure. The 16 unique final scratch fits at 60 epochs would cost **15,271,410,480**, including their development scoring. These are resource projections only; no scratch run was executed and no new setting was selected here. Architecture-discovery costs remain a separate dependency even if scratch fitting itself is cheap.

## Optical Digits: what can be compared from the archive

The first milestone's six pilot seeds are 10112000--10112005. Its full-controller widths are `[23,20,24,24,22,18]`; grow-only widths are `[24,24,24,24,24,28]`. Both used lr .003. The union of their widths is `{18,20,22,23,24,28}`.

The existing `fixed_final` and `fixed_final_cost` runs match the full controller's width for each seed. They inherit fixed32's selected lr .003 rather than having width-specific tuning. Thus they already answer a limited architecture-matched scratch question; they are not thoroughly tuned scratch baselines. For grow-only, these existing scratch runs also match width at seeds 10112002 and 10112003. The four other grow-only seed/width pairs have no corresponding archived `fixed_final` run. The cost-capped versions use the old full controller's legacy learner budget and cannot be relabeled as a cached/screened work cap.

| Seed | Full width | Full learner G, legacy | Grow-only width | Grow-only learner G, legacy | Existing scratch width |
|---|---:|---:|---:|---:|---:|
| 10112000 | 23 | 7.383709 | 24 | 3.808390 | 23 |
| 10112001 | 20 | 7.014063 | 24 | 3.808390 | 20 |
| 10112002 | 24 | 7.458860 | 24 | 3.808390 | 24 |
| 10112003 | 24 | 7.458860 | 24 | 3.808390 | 24 |
| 10112004 | 22 | 6.937791 | 24 | 3.808390 | 22 |
| 10112005 | 18 | 7.198622 | 28 | 4.261906 | 18 |

The Optical tuning archive contains all **70 trials**, ten per arm: two seeds `{10111000,10111001}` and five rates `{.0003,.001,.003,.01,.03}`. Saved learner totals are 86,824,860,362 for adaptive-full, 40,268,785,824 for adaptive-grow, 25,440,150,360 for fixed32, 6,553,610,040 for fixed8, 88,517,177,558 for adaptive-random, and 26,086,862,040 each for scheduled GradMax/random. Full details are in [optical_tuning_totals.csv](optical_tuning_totals.csv).

These old totals use the **round-1 legacy basis**. The audit separately reconstructs final-development metric work from recorded final shapes; old per-call metric timing is unknown. Across 70 trials, legacy learner work plus those reconstructed scoring costs is 300,179,361,984. Adding this missing evaluation component does not retrospectively fix every difference between the old and current learner proxies. Do not directly interpret a legacy-versus-common-basis subtraction as an implementation saving.

Round-2 Stage A replayed the same six full-controller pilot seeds with old and cached ranking. All twelve replayed final hashes match the corresponding archived first-milestone model hashes. Their saved costs use Stage A's shared ablation corrections, but lack Stage B's additional candidate-validation/monitor CE corrections. They are implementation reproductions, not new independent runs or an Optical screen pilot. The machine-readable extraction preserves their costs and accounting label separately.

Round-2 Optical screening development contains only two new development seeds `{20111000,20111001}`, lr .003, with original/cached/q1/q2 arms. Their widths are 17 and 23 for every arm. Its shadows and controlled timing runs repeat those same paths. They cannot be pooled with the six earlier pilot seeds as eight clean pilot replicates: they have a development-selection role and a different algorithm comparison. The saved Optical fit/structure/development row IDs are exactly identical between milestones.

## Fairness and dependence caveats for new scratch work

1. **Separate the questions.** Same-width/same-epoch scratch asks whether the discovered architecture needs the growth trajectory. Same-width/work-capped scratch asks how another learner uses a specified budget. Equal trial count versus equal total tuning work are distinct search policies. State the intended policy before evaluating new outcomes.
2. **Expose architecture dependence.** A scratch model at a width supplied by a dynamic run has an architecture-selection dependency. Report scratch-only cost and full discovery-plus-scratch cost. Reusing one discovered width across future runs requires a declared amortization regime; it does not make the original search free.
3. **State seed coupling.** Existing initialization uses `SeedSequence([seed,1,width])`, so equal numeric seeds at unequal widths do not imply equal initial parameters. Minibatch permutations use `SeedSequence([seed,2,epoch])`, giving the same epoch stream when fit data, batch size, and seed are shared. A selected width is itself a function of the dynamic seed. A scratch run with that seed is a paired conditional comparison, not an independent architecture sample. An independent scratch seed asks a different conditional question and should be fixed prospectively.
4. **Count independent units correctly.** The eight Pendigits seeds and six Optical pilot seeds are conditional optimization replicates on fixed datasets/splits. Widths, arms, candidate events, repeated timing, and reused scratch controls are not additional independent problems. Keep paired seed-level contrasts and disclose shared controls across arms.
5. **Preserve the evidence boundary.** Both tasks now have exposed research histories. Additional scratch baselines are valuable retrospective diagnostics, but a new optimizer seed or repartition of already used data cannot recreate an untouched confirmatory benchmark. This audit uses architecture and cost metadata only; it does not set quality margins or learning rates using prior test outcomes.

No archival mismatch, missing planned development trial, or invalid width/count record was found in this scoped audit. The main unresolved comparison issue is fair scratch tuning and common accounting, not evidence corruption.
