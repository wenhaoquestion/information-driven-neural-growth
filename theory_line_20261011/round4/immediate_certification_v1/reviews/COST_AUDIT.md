# Independent cost, source and bounded local comparison

Task R04-T-CU-CERTIFIED-DIAGNOSTIC01; reviewer `/root/failure_audit`. Source-only review under RESUME07. Initial CONTROL was active for this task and live STOP absent at 2026-10-23 03:24:20 UTC. This reviewer imports or executes no numerical source, model, NumPy, data payload, scalar helper, or Lean code.

Final disposition: **PASS within this source/cost/local-comparison scope**. The actual final contracts support a **conditional exp/log-saving opportunity**, and a **negative incremental-cost result for the specified all-ID direct-formula export contract**. No measured saving, universal benefit, or universal no-benefit claim follows. This is not scientific acceptance, floating certification, or execution authority.

## Source facts that determine the fair baseline

Paths abbreviated E07 are under `experiment_line_20261011/round4/adapter_witness_bridge_v1/`; durability is under `adapter_trace_v1/`. Hashes were recomputed:

| Actual source | SHA256 |
|---|---|
| E07/numerics.py | c8096d048862fac69581df9cd793810e40660a1dd5a45c8dd5a4b23fe47cb3eb |
| E07/frozen_costs.py | 9d9937ad65040445759157437625d884444642223420253ca3df269ecae342b3 |
| E07/engine.py | c880bce11e3f9b099ffa296d164648990ccaaef524d2c25b54c2b48409724e75 |
| adapter_trace_v1/durability.py | d5e5d14139e53dc32de7fafd16eb3746add6957dcc8fd9f3d0e9b4168f9d8fb6 |

1. `_hidden_logits` computes H=tanh(XW+b) and Z=HV+c, numerics.py:282–287. `_forward` additionally computes probabilities, lines 290–299. `_stable_ce` independently computes stable CE from logits with a max, shifted exponentials, reduction and log, lines 302–310. `gate` calls both `_forward` and `_stable_ce`, lines 313–320; this literal path therefore computes two class-exponential arrays, even though it returns only losses and their mean.
2. **Exact cached ablation already exists.** `rank_cached`, lines 565–603, computes H,Z and baseline CE once, lines 574–575. For each eligible unit it forms H[:,j]V[j,:], subtracts this from cached logits, evaluates stable CE, and averages the loss difference, lines 577–584. This is O(NC) per candidate after the common extraction. It does not perform a fresh hidden-layer forward per candidate.
3. The cached path also pays sorting and the absolute-value cancellation bound, lines 585–599, including `abs(H) @ abs(V)`. A close-gap result triggers `_rank_original` for **all eligible units**, lines 600–602. That fallback recomputes the full baseline, physically removes each unit and calls gate, lines 538–554. A proposed q-unit fallback is a different diagnostic contract; it must not be attributed to current source behavior.
4. `rank_cached` returns scores/base/metadata, not H,Z,P. `gate` returns losses/CE, not H,Z,P. Those arrays are transient locals. Checkpoint output is not a free hidden/probability cache. Reuse requires an explicitly retained, correctly keyed cache or a paid new extraction. A cache from training rows does not supply development activations.
5. E07/engine.py:269–278 calls ranking on `data.x,data.y`, reserves cached plus complete fallback, and charges fallback if it actually ran. Utility uses `data.dev_x,data.dev_y`, lines 481–502. frozen_costs.py defaults are training n=3102 versus development v=671, lines 31–35. Comparisons must use the same N, selected state, rows, labels and ID scope; subtracting raw ranking and utility totals with different partitions is invalid.
6. The frozen all-unit utility does physical deletion, immediate evaluation, two epochs of recovery, and recovered evaluation for each original unit, engine.py:483–493. Immediate sign is deleted minus selected CE; recovered sign is recovered-deleted minus the common continued full CE, lines 497–502. The physical copy and recovery are still needed for the unchanged recovered endpoint even if a separate immediate diagnostic uses cached algebra. They cannot be credited as savings from this interval.

## What the existing cost proxies do and do not establish

frozen_costs.py explicitly calls its numbers arithmetic/scan/copy proxies rather than hardware FLOPs or wall limits, lines 1–6. Relevant actual definitions are:

- `F(h,N)=N[2(dh+hC)+5h+5C]` and `ce(N)=N(4C+3)`, lines 61–66.
- `evaluate` adds F, CE, mean reduction and state/data/finite checks, lines 134–143. It covers the literal gate/metric path, not a new interval implementation.
- `rank_cached` separately includes shared hidden/logit work, per-unit contribution and stable-CE work, sorting, cancellation matrix product and checks, lines 213–225.
- `rank_fallback` charges full baseline evaluation and each copy+physical deleted evaluation+delta/scans/sort, lines 227–234.
- `utility` charges streams, the full continuation copy/refit/evaluation, and h times the deleted copy, two recovery epochs and two evaluations, lines 283–288.

These definitions prevent hiding source checks, but do not supply a measured weight for one exp versus one multiply, cache bandwidth, allocation, Python overhead or Journal I/O. The prospective interval/CU1 path needs its own actual implementation/counter contract before numerical work is called a saving.

## Incremental work after a matched common extraction

Let N be evaluation rows, C classes, h full width, and m the fixed requested unit count. All statements below are shape counts and real-arithmetic algebra, not measurements. Compare the same output requirement and source-validation obligation in every column.

| Method | Candidate-specific work | Transcendentals after shared data are available | Extra candidate workspace |
|---|---|---|---|
| Physical deletion plus source gate | Copy/slice all optimizer/parameter/identity state; validate; recompute hidden forward at h−1; output matmul; probabilities and stable CE; average difference | N(h−1) tanh, 2NC exp, N log per literal gate | Full copied state and hidden/logit/probability/CE temporaries |
| Exact cached deleted logits / CU1 | Form NC contributions and subtract from logits or log-probabilities; max/shift/sum/log; labeled subtraction and mean; finite scans | NC exp and N log per unit | O(NC), or a declared row block; optional N per-row effects |
| Interval | Center rows/ranges once; compute signed probability dot products, labeled term and squared activation-range width; means, checks and comparisons | No per-unit exp/log **after probabilities are legitimately available** | O(N) or a declared row block using factored form; optional per-row intervals |

The interval can exploit the factorization

`L_ij = a_ij [vbar_j,y_i - sum_c p_ic vbar_jc]`,

`width_ij = a_ij^2 range(vbar_j)^2 / 8`.

Thus range and its square can be prepared once per row j in O(mC), rather than taking a class range independently on every example. Each probability dot product still costs C multiplies and C−1 additions per example/unit, with scalar activation products, reductions and checks. The sign of a is retained in L; the width uses a squared and is valid for either sign. O(NmC) arithmetic remains. This factorization is an implementation option, not a claim it has been installed.

The exact path does not intrinsically need P: cached Z and baseline CE suffice, as current rank_cached proves. The interval does need probabilities. Charge their extraction/normalization and retention unless already paid under the identical cache key. A fused implementation can reuse the baseline CE's shifted exponentials and denominator to form P, so it would be wrong to insist on an unavoidable second full exp pass; conversely calling source `_forward` plus `_stable_ce` literally incurs both. Deriving stable logP from logits avoids taking logs of rounded/underflowed P. The chosen implementation, not a favorable unstated fusion, determines the actual cost.

Define F as genuinely common extraction/checking cost, E_j as one exact cached candidate evaluation, I_j as one interval evaluation, P_extra as extra probability/preparation work, and X as incremental comparison/cache/validation/export/re-extraction work relative to the exact baseline. For exact-fallback subset Q,

`T_exact = F + sum_all E_j + J_exact`,

`T_hybrid = F + P_extra + sum_all I_j + sum_Q E_j + J_exact + X`.

Savings require `sum_(j notin Q) E_j > P_extra + sum_all I_j + X`. For equal-shape per-unit E,I and q distinct fallback IDs, this is `(m-q)E > P_extra + mI + X`. X must include the actual net difference in output and comparison work; no sign or magnitude is assumed without an implementation. If q=m and nonnegative added work is retained, the hybrid adds the interval stage without avoiding exact evaluations. This supports a negative conclusion for that contract, not a theorem that every hybrid on every implementation loses.

## Fallback, output semantics, storage and readback

For a fixed queried pair set, q counts **distinct unit IDs** whose exact scores are computed, not unresolved pairs. If the policy evaluates both endpoints of every unresolved pair, Q is the union of those endpoints. A sparse Q can reduce candidate exp/log calls only in an output contract that permits interval-only records for other IDs. Valid disjoint intervals may certify strict order; touching or overlapping intervals do not. A display's stable-ID sorting does not turn a tie/unknown into a certified harm order.

The owner's EXACT_SCORE_EXPORT contract explicitly mandates direct exact-formula evaluation for all m requested IDs, including interval-separated units; q=m for that contract. This is not a lower bound on every exact-value exporter: proved singleton intervals or algebraic zero-effect shortcuts may determine exact values without the general transcendental kernel. Any such shortcut must also be offered to the exact-only comparator. If all per-row effects are required, their complete generation and output must be accounted for under the chosen algorithm. A graph of all pair outcomes has O(m²) comparisons/output if materialized; an implicit sorted representation may be smaller but is a different declared export format. Full all-unit and eligibility-restricted scope must not be interchanged after results are seen.

Raw cache sizes at float64 are 8Nh bytes for H and 8NC for each separately retained Z, P or logP. Source int64 labels add 8N bytes, inputs add 8Nd, and the four same-shape state groups plus IDs/born contain 32Pstate+16h raw bytes, with Pstate=dh+h+hC+C. Scalar metadata, typed references, Python/container overhead and allocator copies are additional. Exact per-row output for all units costs at least 8Nm raw bytes for one numeric field; two per-row interval endpoints cost 16Nm if retained. Aggregating only means may reduce output to O(m), but cannot then claim that full per-row evidence was exported. These are raw components, not a peak-RSS bound.

One row-block working buffer does not make a two-stage sparse-fallback algorithm free of full-cache/recompute costs. After all intervals identify Q, exact fallback needs the corresponding old H and logits/logP. Either retain/read a validated cache, or re-extract/re-read those values. A new streaming forward cannot be omitted from accounting. Retaining H/Z in memory and writing them for replay have different time/space costs; both need explicit ceilings, identity/row-order hashes and stale-cache rejection.

Journal costs are real additional costs. durability.py:997–1007 validates prior evidence at call entry; lines 1031–1057 encode/save the before snapshot; 1085–1104 encode/save output, validate pool references, write receipts and close/revalidate. `_snapshot` includes pool encoding/JSON quota work, lines 568–579. `_validate` reads sources/cohort and obtains a strict pool view, lines 618–647; `load` invokes global validation before decoded readback, lines 1116–1125. Returned arrays and context are serialized; arbitrary local H/Z/P buffers are not automatically saved. If added, their raw encoding/hash, object admission, reference growth, copies, retained bytes and sealed readback become part of the new cost/storage vector. Fewer arithmetic operations do not imply cheaper end-to-end evidence production.

## Bounded local overlap and differences

No external novelty search or priority claim was made. The inspected scope is the prior immutable centered_utility_v1 PROOF_NOTE/NEXT_DIAGNOSTIC, round3 CLAIMS, and R3-C2/C4/C5 in FORMALIZATION_INTERFACE, plus the actual E07 sources above.

- CU1 already gives the exact centered immediate-CE identity; CU4 already gives a range/norm envelope. Their source hashes are retained. The new candidate tightens a signed first-order-centered interval; it does not create the exact cached diagnostic or the elementary fact that intervals can certify order.
- The previous NEXT_DIAGNOSTIC.md:5–11 already proposed stable log-space exact CU1 versus physical deletion, complete unit accounting, predeclared floating tolerance, dependency-aware pair summaries and charged extraction/rows/Journal output. These are inherited requirements, not new contribution credits.
- R3-C2, FORMALIZATION_INTERFACE.md:75–111, encloses endpoint CE using assumed coordinate parameter-error bounds, including hidden motion. The current immediate interval uses actual current probabilities/activations and one fixed deletion; it needs no future-gradient/error premise but says nothing about a recovered endpoint.
- R3-C4, lines 136–153, already proves sound decisions/abstention from valid simultaneous intervals for the original refitted controller eligibility statistics. The current immediate interval does not discharge its refitted-loss premise or justify changing its .002 decisions.
- R3-C5, lines 155–165, already supplies generic conditional discard plus exact fallback/local regret with explicit ties. Strict interval separation and exact fallback here reuse that generic logic in a different immediate diagnostic. No new broad allocation theorem is established.
- Round3 CLAIMS records negative operational results and warns that valid paper bounds did not save refits. That motivates honest cost accounting; it neither disproves this immediate interval nor supplies a positive benefit for it.

The new candidate applies an elementary finite-support exponential-tilt range bound to the already established immediate identity. This audit checks its cost/source context, not a new originality claim. The independent proof reviewer handles complete constants and equality assumptions. Floating outward rounding/error coverage, actual runtime, exp/log counts of a concrete implementation, cache/replay cost, q distribution and usefulness remain unverified.

## Actual final document review

Read the complete final COST_CONTRACT.md and ALGORITHM_CONTRACT.md, current PROOF_NOTE.md, SOURCE_INTERFACE.md, DEDUP.md, MEASUREMENT_PROTOCOL.md, RESULT.md, and SOURCE_PINS.json. Final hashes are bound in the companion JSON. All eight copied source hashes match SOURCE_PINS; the original E07 sources, durability, CU proof, and R3 files were also independently hashed as listed above/in the companion. Hashing the copied CU_SOURCE_INTERFACE verifies its pin, not an independent substantive reread of that prior interface.

- COST_CONTRACT:21's C+3 multiplies and C+3 additions/subtractions per unit-row are correct for its declared direct-U accumulation core: C dot multiplies plus signed-a product, a² and width product; C−1 dot adds plus residual subtraction, L+width and two accumulations. Its exclusions prevent treating this as total cost.
- COST_CONTRACT:27 now expressly charges literal rank_cached sorting, cancellation matmul, tolerance and full physical fallback, while distinguishing the optimized cached comparator. The earlier requested wrapper clarification is resolved.
- COST_CONTRACT:31–37 uses a signed differential D and subtracts genuinely common pair/output costs. Its q=k negative conclusion is confined to the mandated direct-formula contract and gives singleton/zero-effect shortcuts symmetrically to both methods. This is a conditional comparison, not measured break-even.
- COST_CONTRACT:41–49 and ALGORITHM_CONTRACT:42–46 charge cache, source-state, row, Journal and export lifetimes. RETAIN versus BLOCKED correctly exposes the second extraction/read when q>0. No raw-byte component is promoted to a complete RSS or durable-storage bound.
- ALGORITHM_CONTRACT:34 now makes an empty certified-refinement intersection INVALID/inconsistent evidence; nominal floats remain uncertified. The earlier requested inconsistency clarification is resolved. Pairwise abstention, all-ID coverage, stable-ID display and event eligibility remain distinct from the frozen utility cohort/controller.
- SOURCE_INTERFACE and DEDUP faithfully distinguish the inherited CU1/CU4 and R3 decision machinery from the current immediate interval supplier. MEASUREMENT_PROTOCOL preserves a same-output exact cached comparator, full accounting and separate future authorization. RESULT keeps the negative/conditional assessment and does not claim an empirical benefit.

The parent's reported scalar run is not independently executed or certified by this reviewer. No remaining blocking cost/source issue was found in these final documents. A future measured implementation must still establish floating error policy, concrete memory/I/O limits and complete same-output timing before claiming usefulness.

## Resource record

Only source text, plans and prior prose were read; no array/data payload or imported target was used. Commands include timestamp/control/STOP/task/intake reads; parallel prior-claim/source reads; targeted untruncated cost/claim/Journal reads; hash checks; and bounded artifact discovery. Some aggregate output was truncated, so decisive sections were reread directly. One final gate lookup used nonexistent CONTROL.md paths and returned status 2; a bounded filename lookup then located the correct live CONTROL.json. It was active for this task, and research/continuous_20261012/STOP.json was absent at 2026-10-23 03:40:19 UTC. The full assigned **150 local-command seconds is charged conservatively**, including final checks; this is the original reviewer allocation, not additional allowance. Reasoning and wait wall time are excluded. The companion records the command inventory and final reviewed hashes; no target or scalar run occurred.
