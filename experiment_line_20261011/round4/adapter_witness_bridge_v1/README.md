# E07 witness emitter and durable bridge

This version retains already computed raw checkpoint losses and Boolean
correctness, adds a strict v2 normalized interface, and implements read-only
actual Journal/Pool/outer-attempt byte parsers with a source-ordered fit/utility
bridge. No existing frozen source or outcome was modified.

Read SOURCE_DELTA.md for numerical/cost correspondence,
BRIDGE_SOURCE_AND_BOUNDARIES.md for the actual parser and external premises,
review/INITIAL_REVIEW.* and review/FINAL_REVIEW.* for independent findings,
and NEXT_BATCH_PLAN.* for the next proposed exact execution scope.
SOURCE_FREEZE.json binds executable source/runtime; MANIFEST.json binds this
source-only delivery. RESOURCE_LEDGER.json preserves prior budget charges.

Only stdlib source/AST/JSON/hash inspection was performed. No target module,
NumPy, validator, emitter, bridge or engine was imported/executed during E07;
no software tests, numerical forward/optimizer/fitting, real or held-out payload,
new lease, outcome certificate or scientific acceptance exists.

The prepared fake batch exercises real durable byte formats and all selected
units' recovery records. Full120-epoch fit integration and actual nonempty
attempt/trial lifecycle remain unexecuted; planned fragments do not substitute
for those checks. The engineering draft cannot become a scientific bundle by
copying audit flags. Both research acceptance gates remain not_met.
