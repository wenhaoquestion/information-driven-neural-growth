# R04-E03-COST-T01: independent cap and reservation review

**REVISE the reviewed snapshot before accepting its complete cost/reservation claim.** The revised fixed16 reference and fixed fractions are coherent as declared-proxy conventions, and the coarse twelve-fit/eight-model shape counts have a defensible conditional basis. Two actual call/ledger mismatches remain: candidate selection is charged at widths different from its reservation, and utility bookkeeping is reserved but never charged. Two documentation-to-call mismatches also need alignment. These findings do not reopen paired-selection R1, audit state/durability acceptance, or authorize fitting.

## Exact snapshot and scope

`SNAPSHOT.json` SHA-256: `b0ee2ef3fefc8bb97e5dd3e2655e6f28e011e84e7aa6d064c6376863b6235ce4`. All ten copied file hashes match. This review concerns these immutable bytes, not subsequent live edits.

| File under `snapshot/` | SHA-256 |
|---|---|
| `costs.py` | `5c6949a696ee4a3e938d5b85d5429d82f621ab6f7958e0797d042062bb09ece1` |
| `engine.py` | `26b8fb1e116539827f8b89aa760ff11754c10eb7a2b31c71c348f061cde686e7` |
| `RESOURCE_BOUNDS.md` | `9e413fe579a025ce9fc9a84b867f50f87cd3c04604633cf9ccf8dd17fa75cc03` |
| `OPERATION_MAP.md` | `6db9920fab3567d5da969bb142522780b86123e52d0ed2581fcf84ab4cd5e424` |
| `numerics.py`, inspected as text only | `6d50b72ab276f4c2ab47e01f6abeab26fb9568b31dacf41f4f810693e46aef11` |
| `synthetic.py`, inspected as text only | `074cea10cce356ed6e724b84421bd0955c214ec47bdfef005af5614ed013f962` |

References below are one-based snapshot source lines. Work was source/manual only. Root owns numerical and scalar execution; I did not import or execute Costs, engine, NumPy, a learner, tests or simulations, and did not open saved model/data/test arrays. No owner/snapshot file was changed.

## R1 — selector charge exceeds the amount admitted and recorded as extra

`engine.py:180` calculates `extra = contest_extra(h,hp,kind)`. In `costs.py:258–259`, that expression includes `selection_pair(h,hp)`. The event's full-tail admission at `engine.py:182–185` and its final `extra_used += extra` at line 219 therefore use actual parent/challenger widths.

The executed selector call at `engine.py:214` instead requests `selection_pair()` with both widths omitted. `costs.py:184–191` interprets those omissions as width48 for both states. This is a strictly larger journal charge for all reachable candidate widths. Under the main shape, the declared state allowance simplifies to `A(h)=528h+354`, and the explicit selector branch dominates the retained legacy minimum. The missing amount per admitted contest is consequently

`[A(48)+A(48)]−[A(h)+A(hp)] = 528(96−h−hp) > 0`.

This invalidates the equality between reserved/recorded extra work and actual charged event work. It also breaks the claimed conditional full-tail envelope. The later per-call cap guard at `engine.py:108–112` still prevents simply paying an over-cap call; however, that can turn an admitted trajectory into a later reservation failure. It does not restore the promised completion of the already reserved tail or enforce the extra cap against the true cumulative contest charges. This source finding does not establish that a default realized trajectory actually reaches the cap.

**Required correction:** charge the selector with the actual `h,hp` used in `contest_extra`, or consistently include the max-width selector charge in the event reservation and `extra_used`. The former is the minimal mapping repair. In the later targeted check, compare a successful admitted event's operation sum with the reservation decomposition, and include a budget boundary where the omitted amount would matter. Existing historical cost receipts cannot validate this changed mapping.

## R2 — utility bookkeeping is reserved but absent from reported paid work

`costs.py:278–288` includes `utility_bookkeeping(h)=16h+64` in each complete model reservation. `RESOURCE_BOUNDS.md:23` and `OPERATION_MAP.md:41` explicitly say endpoint subtraction/checks and reporting are paid.

In the actual engine, endpoint differences and records are constructed outside a charged call (`engine.py:394–399`); the terminal utility receipt at lines 404–405 is charged zero. There is no bookkeeping operation in the utility loop. On a complete successful path, the branch calls therefore omit this declared category from the reported `record['work']`, even though it is included in `reserved_upper`. A conservative reservation is not itself a completed payment.

**Required correction:** perform and charge the promised endpoint/summary operation under the model's ledger and reservation before recording final work, including the declared validity checks or an explicitly amended map. Keep this charge inside the separate diagnostics stage. No extra fit, recovery epoch or changed endpoint is needed. The numeric validity/state consequences are for the separate implementation review; this finding concerns the absent declared payment.

## R3 — align two prose claims with the actual call graph

1. `RESOURCE_BOUNDS.md:23` and `OPERATION_MAP.md:41` describe one initial selected-state clone **and** one common continuation clone. The utility engine binds `selected` directly from the loaded fit receipt (`engine.py:360`) and performs only the continuation clone (`372`), plus one physical deletion per unit (`387`). `Costs.utility` likewise includes just that continuation clone. Deserialization/filesystem activity is separately excluded from this arithmetic proxy; it cannot be described as a second charged `num.clone`. Remove the nonexistent initial numerical clone from the operation description, or, if it is required by the intended implementation, add its actual call and price to the reservation. The current one-clone formula matches the current numerical branch calls before R2's missing bookkeeping.
2. `costs.py:158` says the engine invokes all three `_data` checks after initialization. `engine.py:282–287` invokes only `require_synthetic` and `num.init`; `num.init` creates/validates state but does not check fit/gate/development inputs (`numerics.py:132–143`). `SyntheticData.validate` checks provenance/hash, not those `_data` predicates (`synthetic.py:29–36`). The common initialization price is conservatively retained, so this is not evidence of an under-reserved cost. Nevertheless, the claimed operation mapping is false at these bytes. Align the actual intended entry checks and the cost/map comment, with the state reviewer determining required validity semantics. Do not count a promised check as implemented merely because its allowance is reserved.

## Revised cap meaning and unchanged scientific question

`Costs.fixed(h)` includes common initialization, all120 epochs/streams, all25 checkpoints and selected output (`costs.py:236–238`). Candidate caps at `engine.py:94–95` are still `floor(1.15*fixed(16))` and `floor(.15*fixed(16))`. Raising common checked-operation coefficients changes their absolute numerical size; it does not change those fractions or make the cap a learned detector. Applicable calls across candidate, screened and scratch use the same Costs object/convention.

The operational denominator remains fixed16. The scientific fitting ratio still uses the complete candidate cost divided by actual same-width scratch at the **returned checkpoint width**. Selection of an earlier/smaller checkpoint cannot refund later epochs, rejected branches or gates. A larger operational cap or extra declared checks cannot establish the 1.15 scientific result. Preserving the target requires reporting both procedures under the same final version, with discovery/search and utility costs separate and disclosed.

The old64 hypothetical histories and their52/12 or892/708 cost outcomes belong to the frozen old cost formulas. They establish neither new absolute work nor new affordability/counts under checked-operation coefficients. Six binary opportunities still explain that combinatorial scenario family, but changed budgets can change which opportunities are admitted. Do not transfer old all-six-admitted statements, pass counts or ratios without separately bound evidence for the revised formulas. Nothing in this snapshot establishes a realized acceptance distribution or quality.

## Conditional twelve-fit and eight-model envelopes

The candidate starts at8 and has at most three grow4 slots, so every candidate parent, challenger and returned state is at most20. Physical deletion cannot increase that bound. Matching scratch is therefore also at most20. Screened remains capped at48. These justify the dimensions used in `cohort_bounds`; they depend on the frozen cadence, class cap, width policy and matching rule.

The screened per-block envelope (`costs.py:261–267`) contains ten epoch-equivalents: three ordinary, one first epoch for each of five possible branches, and one second epoch for each of two survivors. It covers five constructions, a maximum-size proposal, all cached ranking **plus full fallback**, four structural midpoint and two final gates, q=1 sorting and final selection. Both growth and deletion alternatives need not attain their maxima simultaneously; including them together makes this a conservative shape bound. `copy_bound(48)` explicitly covers edits, avoiding the erroneous assumption that a clone price alone bounds resized checked states. Adding 120 shared streams,25 checkpoints and selected output gives the stated fit envelope. The reference's fallback reservation is also present at its actual call site (`engine.py:241–248`), with actual cache and fallback both paid when executed.

The declared full-fit expression is four screened envelopes plus four candidate caps plus four `fixed(20)`. Its validity as a *completed* candidate-trajectory envelope depends on repairing R1 and the primitive operation mapping. This review does not supply newly executed numeric totals or independently claim the expression is below200B; root owns that bounded calculation.

For utility, one continuation branch and h removal branches each receive two epochs, with two streams shared across the model. Each removal receives immediate and recovered CE-only evaluation; continuation receives its post-refit CE-only evaluation. The baseline is the bound fit receipt, not an extra forward. Full cohorts contain four candidate plus four scratch models, each width<=20, yielding `8*utility(20)` under monotone checked costs after the clone/bookkeeping mapping is settled. It applies to complete failure-free cohorts regardless of feasibility result; it does not authorize dropping units/models or launching utility on failed fits.

`cohort_bounds` exposes requested-ceiling flags for200B fitting and20B diagnostics (`costs.py:290–307`); it is a shape request, not an observed cost or current cohort scheduler. The shown engine checks per-call/global funds and per-model utility funds, not a new separately approved real-data whole-stage launch. Before any future rollout, the exact twelve-fit membership and eight-model utility reservation must be wired to the approved stage request. The 300-second/fit,30-minute/batch and1-GiB limits are explicitly unproved by the proxy, and durable storage/IO/review work remains separate. This review does not duplicate that acceptance work.

## Tail, checkpoint and skip structure apart from R1

The event decision is charged before admission; future decisions are reserved at max width. The full expression uses parent-width continuation epochs, exact challenger extra, the larger possible immediate checkpoint, and a continuation-only tail at the larger branch width with the widest historical/reachable output. The outer run performs the end checkpoint after either outcome, so the immediate checkpoint is needed exactly once. Rejected or skipped contests still execute their two ordinary epochs; the outer loop continues all120 epochs and every scheduled checkpoint. Later admitted edits must obtain a fresh envelope. Those control-flow pieces agree with the intended monotonic reservation argument, conditional on consistent operation prices—precisely the condition violated by R1.

## Review resources and disposition

Active CONTROL and absent STOP were checked before source batches. This report is the only new file written by this subreview. Hashing/source reads and manual algebra were not exhaustively timed; no numerical/scalar script, import, test, simulation, array/model/data access or paid resource occurred. Root may combine this source report with its separately executed scalar evidence. Original R1 semantics and durability/state acceptance were not reopened.

**Required before a cost PASS:** repair the candidate selector reservation/charge mismatch; charge the utility bookkeeping already promised; and align the two call-map descriptions with the implementation. Rebind corrected sources and use one targeted independent accounting check owned by root. No new learner or development fit is needed to resolve these findings.
