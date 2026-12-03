# Round 22 clean reproduction

The five controlled case archives match the clean worker’s files byte for byte. An independent pass through the originals checked the SHA-256 digest, shape and dtype of all 5,880 array payloads. The 120 seed-by-law event records cover 240 seed-by-law-by-clock paths and 2,880 native policy trajectories. Removing the eight specified elapsed-time fields for each trajectory gave the clean replay’s canonical event digest for each law. This excludes 23,040 timing measurements. Issued forecasts, actions and deterministic work remain in the comparison. The delivery checker also verified 80 delivered files and 185 distinct pinned paths. [Controlled replay](../prototype/reproduction.json) · [Delivery manifest](../prototype/delivery.json)

All 36 public files identified by the clean replay matched the retained originals, including its 12 deterministic issuance outputs. Original, clean and independent verification receipts agreed on both clock-specific forecast fingerprints. Elapsed time and traced allocation vary across runs. [Public reproduction receipt](../evaluation/reproduction.json)

The sealed theory verifier checked 36 pinned files and all six output fingerprints. The same six checks also passed from a temporary directory with copied code, a fresh process for each command and access to the retained data. The new reconciliation records the digest of one additional runtime input, `checks/primary_controlled.json`, which the prediction checker reads and the original theory file map omits. All comparisons use completed historical runs. [Original theory receipt](verification.json) · [Independent reconciliation](clean_reproduction.json)

Run the comparison from the project root.

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_22/theory/reconcile_clean.py
~~~
