# Stage A: cached ablation is a verified implementation improvement

Date: 2026-10-11. The cached scorer reproduces all six archived full-controller trajectories, decisions, parameter checkpoints and final optimizer states exactly. It reduces the common work proxy by **29.46%** and measured mean whole-controller time by **17.75%** on this host. These are implementation-reproduction results, not new independent benchmark evidence or a new growth mechanism.

## Algebra and numerical policy

For `H=tanh(XW+b)` and `Z=HV+c`, removing unit j gives `Z_minus_j=Z-H[:,j]V[j,:]` in real arithmetic. This applies to the current one-hidden-layer architecture without normalization or residual coupling; it is not a general pruning identity for arbitrary architectures. CE is evaluated by stable maximum-shifted log-sum-exp. The normal path caches H and Z once, creates one deleted-logit matrix at a time, and never clones the model or optimizer. Actual selected deletion still slices parameters, moments, variances, coordinate ages, unit IDs and birth indices.

Floating-point subtraction is not bitwise identical to a shorter matrix product. The scorer therefore uses a float64 ambiguity envelope `max(1e-12,128*eps*(d+h+c+1)*max(1,max(abs(Z)),max(abs(H)@abs(V))))`. The absolute-contribution term protects against severe cancellation; its calculation is charged. If any neighboring rank scores are within twice this envelope, the scorer executes and returns the complete original rank path, preserving its index/ID tie-break. Both attempted cached work and fallback work are charged. This is a tested conservative engineering policy, not a universal floating-point error theorem. Non-float64 arrays follow the original path; numerical/work results here are restricted to the current float64 architecture.

## Executed numerical and state checks

The protocol was saved before execution, and source/configuration/training-file/split/protocol hashes were written in `raw/freeze.json`. No official test examples or test labels were accessed by this study. The fit/structure/development arrays are reconstructed only from the official training file and previously saved split IDs. The existing environment is unchanged.

- All **78 archived e0/e5/.../e60 parameter checkpoints** from the six locked full-controller seeds were checked, with unit birth/identity metadata reconstructed from selected historical events. These are endpoint checks, not substitutes for the original pre-decision states.
- Original locked runs were reproduced to capture all **72 actual pre-decision states**, saved separately as `raw/predecision_*.npz`. All loss vectors, scores, full ranks and deletion candidate prefixes agree under the policy. The largest ordinary per-example loss difference is **4.22e-15** and the largest mean-score difference is **1.39e-17**. None of these 150 ordinary checkpoints requires fallback.
- Six fixed synthetic examples cover ordinary random, identical units, nearly tied units, zero outgoing units, large logits, and severe outgoing cancellation. Identical/near-tied/zero/cancellation cases use the original fallback; all returned rankings and candidate sets match. The cancellation example exhibits **2.44e-4** raw loss drift, correctly within its scale-dependent envelope and handled by fallback. It demonstrates why an unconditional fixed `1e-12` assertion would be inappropriate for arbitrarily scaled logits.
- Original reruns match the archived complete final states and cost ledgers. Cached runs match every archived parameter checkpoint and every final parameter/moment/variance/age/ID/birth/step value **bitwise** for all six seeds. All selected structural actions and selected candidate hashes agree. The final widths remain `[23,20,24,24,22,18]`.
- A separate nonzero, nonuniform optimizer-state example verifies physical deletion slices every required tensor, preserves output bias/state, creates no array aliases, and matches the corresponding zero-contribution logits to floating tolerance. It reduces allocated parameters by the actual deleted dense width.

The raw edge/checkpoint files contain per-unit original/raw-cached scores, maximum per-example errors, returned rankings, ambiguity envelopes, costs and fallback status. Original inputs plus saved states and frozen code reproduce all individual loss vectors; duplicating large loss matrices was unnecessary. Endpoint snapshots never contained full historical optimizer state; those reconstructed states are used only to compare scoring and nominal shape-based work. Actual pre-decision and final-state regression uses full captured states.

## Common accounting basis

The original published ledger is preserved. The old ranking path calls `forward`, which computes a softmax, then `losses` independently recomputes maximum-shifted CE. The historical ranking proxy omitted that second CE, explicit output-bias additions, and score reduction/sort work. The common basis adds these operations to the original path. Other inherited categories remain unchanged approximate proxies; the revised ranking count does not claim a complete exact FLOP audit of training or validation.

For n examples, h hidden units, d inputs, c classes and e eligible units:

- `CE(n,c)=n(4c+3)` counts maximum, shift, exponentiation, reduction, log and scalar/index allowance.
- `S(n,e)=e(2n+1)+6e ceil(log2(max(2,e)))` counts score reduction and a conservative sorting-comparison proxy.
- The original ranking correction is `(e+1)*(CE(n,c)+nc)+S(n,e)`. All original deep-copy/slice charges remain.
- Cached baseline forward/CE costs `2n(dh+hc)+5nh+nc+CE(n,c)`; each deleted-logit/CE costs `2nc+CE(n,c)`; `S(n,e)` is charged once.
- The ambiguity envelope adds `nh+hc+2nhc+3nc+10+2 max(0,e-1)`. A fallback adds the complete original common ranking cost, including copy costs, to the already executed cache cost.

One transcendental/comparison operation counts as one declared proxy unit. These units are not calibrated wall time or exact hardware FLOPs. Source/destination state charges follow the historical conservative copy/allocation proxy. Typical cached arithmetic avoids the dominant repeated n-by-d-by-h products; the memory estimate also accounts for the current cancellation-bound product.

| Mean over six unchanged trajectories | Original historical | Original common | Cached common |
|---|---:|---:|---:|
| Ranking work | 2.271301 B | 2.307347 B | 0.163361 B |
| Total work | 7.241984 B | 7.278030 B | 5.134044 B |

The common ranking reduction is **92.92%**, and the common total reduction is **29.46%**. The common correction is only **0.036046 B** per original run; the observed gain is not produced by lowering a bookkeeping coefficient. Rejected candidate refits remain and dominate much of the residual cost. This step does not establish superiority over fixed32 or grow-only.

## Actual timing and memory

Both implementations were warmed. Three repetitions across each of six locked seeds produced **18 alternating paired whole-controller timings**, with all 36 final hashes checked against the regression results. Timing uses original executable legacy scoring versus cached scoring; the optional original common-ledger correction itself is not timed as useful learning. All arrays, event logging and checkpoint copies of the respective controllers remain enabled. Every repetition is retained.

| Measurement | Original mean | Cached mean | Ratio / reduction |
|---|---:|---:|---:|
| Complete controller, 18 pairs | 0.78084 s | 0.64228 s | 1.216× / 17.75% |
| Actual width-18 pre-decision rank, 20 pairs | 16.3567 ms | 4.9611 ms | 3.297× / 69.67% |

Cached is faster in **17/18** controller pairs and **20/20** microbenchmark pairs. One controller pair is 20.2 ms slower, which is retained. The host is shared, so these descriptive timing repetitions do not provide independent scientific seeds, task-level generalization, or a deployment-speed guarantee. No timing outliers were excluded.

The complete execution took **43.14 seconds** with process high-water RSS **58.10 MB**. The maximum conservative named-array working-memory estimate for a normal observed scoring call is **4.11 MB**, excluding caller-owned fit data/model state. Fallback estimates add original copied/sliced state and forward temporaries. These are analytical live-array bounds, not measured peak allocator traffic. One unit is processed per loop; there is no h-by-n-by-c cached deletion tensor. CPU/BLAS thread count is one. The current process reports 8 CPUs; the existing resource record identifies Apple M1 Pro / 16 GB. A new sysctl read was sandbox denied and no stronger system access was requested.

![Saved cost and timing comparisons](figures/stage_a_cost_timing.png)

## Scope and next use

The implementation is suitable as the cached-only control for Stage B. It changes no growth/deletion rule, final architecture, predictions or selected-path update stream in the tested locked runs. More scientific seeds have not been created by rerunning them. This is an exact-computation engineering improvement with a measured wall-time benefit, not a paper-level growth contribution. Stage B must still test whether cheaper candidate refit allocation reduces residual structural work while retaining task quality and compactness; fixed-network efficiency remains an unmet goal.

Independent review is conducted separately in `../checks/`; the reviewer did not author this implementation. Its pre-execution output-bias and fallback-memory findings were incorporated before the freeze. The reviewer independently confirmed final arrays and checkpoints against original archives, all 72 decisions, frozen hashes, the 78+72+6 numerical records, timing means, and its own synthetic edge/slicing checks, with no blocking Stage A finding. Reproduction and all saved evidence paths are in `README.md`.
