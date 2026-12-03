# E07 initial independent source review

Decision: source-only review in progress; no execution clearance. Original findings are retained below even where later source fixes were observed. Exact current source hashes are in INITIAL_REVIEW.json.

The emitter delta keeps the existing numerical evaluation order and names the already computed Boolean correctness array. New checkpoint fields retain existing vectors. The normalized v2 schema explicitly rejects unsupported scalar summaries and malformed containers; this does not itself reconcile the original Journal summaries.

## E07-R01 — Journal canonicalization mismatch
Status: fixed_in_current_source. Severity: blocking.

Journal durability._json escapes non-ASCII; ObjectPool and attempts use UTF-8. Initial universal UTF-8 canonical hashes reject real Chinese source paths.

## E07-R02 — Actual float deadline rejected
Status: fixed_in_current_source. Severity: blocking.

Journal stores deadline_seconds as float; initial integer guard rejects ordinary 300.0.

## E07-R03 — One-use lifecycle initially absent
Status: partial_new_source_under_review. Severity: blocking.

Initial Journal/bridge only did not read claim/start/child/report/exit/trial bindings. attempt_reader.py now exists; semantic review remains in progress.

## E07-R04 — Growth outgoing rows disconnected from proposal
Status: fixed_in_current_source. Severity: high.

Initial bridge ignored proposal output, permitting growth rows unrelated to the retained proposal. Current source checks outgoing appended rows against proposal.

## E07-R05 — Screened rank projection discarded checkable facts
Status: fixed_in_current_source. Severity: high.

Initial int conversion discarded malformed score/index/physical-ID and metadata facts. Current source checks tuple types, order, ID correspondence, metadata and base-loss geometry. Numerical ranking truth remains external.

## E07-R06 — Initialization identity underchecked
Status: fixed_in_current_source. Severity: high.

Initial bridge checked width and step only. Current source additionally checks IDs, birth clocks, next_id, optimizer zero buffers and zero biases. Random draw truth remains external.

## E07-R07 — Actual scalar tag, I/O counters, and directory census
Status: fixed_in_current_source_parent_identified. Severity: high.

Parent identified: NumPy rank tolerance scalar tag must be decoded; elapsed counters are floats and metadata-cache deltas can be signed; empty orphan directories must reject. Current source explicitly handles these.

## E07-R08 — Malformed lifecycle/prior containers escape documented rejection
Status: open_parent_notified. Severity: high.

attempt_reader initial wrapper lacks AttributeError although spec.sources null can reach .get; prior_work lacks public wrapper and intent=null can reach .get/index errors.

## E07-R09 — Outer certificate/spec validation narrower than full lifecycle requirement
Status: open_or_explicit_external_boundary. Severity: high.

Current parser binds claim/start/process/trial/exit bytes but omits full frozen-spec resource/validator/evidence-file and certificate evidence schema/plan/root-subset validation. It correctly returns authority=false; complete verification must not be claimed.

## E07-R10 — Accepted-edit integration and next plan not yet reviewable
Status: pending_actual_sources. Severity: coverage.

At this snapshot only low-level fake_durable.Writer exists. Must inspect actual positive/adversarial generators and frozen next plan before final review, particularly accepted growth/deletion, born selected units, changing-width checkpoints, refusal, all-unit recovery, and engineering exclusion.

## Scope and resource record

No target import, NumPy import, test, model, data read, execution lease, grant or certificate was performed. Read/AST/hash/JSON helpers only. Conservative reviewer helper charge through this snapshot: 30 seconds of 120; zero test seconds. The final review must inspect the actual fixture generator and future execution plan and retain unresolved gaps. Both global gates remain unmet.
