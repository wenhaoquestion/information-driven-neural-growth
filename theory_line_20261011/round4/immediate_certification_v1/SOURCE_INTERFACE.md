# Source assumptions and semantic bindings

SOURCE_PINS.json binds copied text, original paths and hashes. All files were read/parsed as text, not imported. The implementation reference is the pinned `adapter_witness_bridge_v1` source; this does not assert equivalence of later repairs or grant an execution slot.

| Source entry | Relevant lines | Binding |
|---|---|---|
| numerics.validate_state / _data | 76–129 | Full p/M/Q/age/state geometry, metadata and finite row/label conditions. New theorem is the exact-real counterpart, not successful float64 validation. |
| numerics._hidden_logits | 282–287 | H=tanh(XW+b), Z=HV+c; extraction returns both only inside this call. |
| numerics._forward / _stable_ce / gate | 290–320 | Probability normalization; stable CE; mean. Gate currently computes both softmax and CE exponentials and exports only losses/ce. |
| numerics.remove | 242–272 | Physical deletion slices W,b,V and matching optimizer/ID arrays while preserving output bias and global clocks. |
| numerics._rank_original | 538–562 | Recompute baseline and physical deletion/gate per eligible ID; full copies/validation are real work. |
| numerics.rank_cached | 565–603 | One H,Z extraction; each eligible ID subtracts a contribution and calls stable CE; then sort, cancellation bound, tolerance, and conditional all-eligible physical fallback. Raw outgoing rows suffice for this exact-real CE difference. |
| engine.candidate_event | 199–251 | Event/born probation2, width legality, full reservation and separate source selector. No proposal here changes it. |
| engine._utility_model | 447–516 | All selected-state units; immediate deleted CE minus selected baseline, then separate two-epoch recovered comparison. H/Z/p are not its exported unit fields. |
| frozen_costs.evaluate / rank_cached / rank_fallback / utility | 134–147; 213–234; 283–292 | Declared matrix/scan/copy/CE proxies and full path charges; new interval kernel has no accepted entry. |

The cached rank path uses training-side N=`Costs.n` (frozen main shape3102); utility immediate endpoints use development N=`Costs.v` (671). A new comparison must explicitly use identical N, partition, row order and eligible scope across methods rather than comparing these different existing totals. There is no payload read here. Existing source rank ties use score, physical index, stable ID; the proposed diagnostic's stable-ID output order is a separate presentation convention.

Signed hidden activation, prediction vector, labels and outgoing rows are necessary for this interval supplier. At each row, probabilities refer to the full unchanged checkpoint, not the deleted model. Class centering is a gauge simplification; raw-row L and range formulas are equal only in the exact-real specification. The source's absolute-cancellation tolerance is not an interval-outward-rounding proof. Any implementation must separately cover matmul/tanh/softmax, finite precision reduction, subtraction cancellation, extrema and error propagation through means and comparisons.

Journal/cost reservations, source/object reads, serialization, cache integrity and normalized outputs remain separate implementation obligations. Existing scalar operation formulas do not prove runtime, RSS or export success for a new payload. This package contains no reader, cache emitter, target invocation, new selector or source patch. The formal registry is untouched; the coordinator owns any source-claim intake.
