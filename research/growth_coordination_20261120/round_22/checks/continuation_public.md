# Chief Sealth Trail split continuations, 2017–20

**There were no split reviews on either public path under either release clock.** In all 48 issues per path, the four released history blocks contained no known northbound target. Each search ranked 11 root offsets and found zero eligible splits or strict improvements. Consequently there is no accepted or rejected nominee to carry forward, including one with a short or empty suffix. The public continuation study provides no estimate of the benefit of requiring a split to beat its refitted parent. [Frozen issue ledger](../evaluation/issues.jsonl.gz) · [Continuation protocol](continuation_protocol.md)

| Clock | Original path | Scored issues | Strict nominations | Split closures / terminal split closures | First services | Panel visits at leads 1 / 2 / 3 |
|---|---|---:|---:|---:|---:|---:|
| Two-month delay | Guarded | 48 | 0 | 0 / 0 | 0 | 0 / 0 / 0 |
| Two-month delay | Unguarded | 48 | 0 | 0 / 0 | 0 | 0 / 0 / 0 |
| One-month delay | Guarded | 48 | 0 | 0 / 0 | 0 | 0 / 0 / 0 |
| One-month delay | Unguarded | 48 | 0 | 0 / 0 | 0 | 0 / 0 / 0 |

**Matched decisions.** The counts of split installations, parent fallbacks, incumbent retentions and terminal censored splits are all zero. There are zero cases where the additional hurdle would switch the decision from split to parent or incumbent. The held-out losses of the guarded and unguarded action, their paired gain, and the split–parent, parent–incumbent and split–incumbent gains are all undefined for leads 1, 2, 3 and their fixed sum. That applies separately to busy and quiet north readings. The JSON uses null for these unavailable scores. There are zero intended continuation-hour visits, zero unique continuation hours, zero overlapping visits and zero north readings attached to a continuation. [Machine-readable counts and null scores](continuation_public.json)

The full public grid, shared by both clocks and paths, has 35,056 different intended hours. Of these, 8,615 fall on the 359 audit dates. No valid northbound outcome was available on the audit dates or elsewhere on this grid. Both the absence of nominees and the absence of valid assessment targets independently prevent a measured continuation comparison. The source gives no basis to classify a missing north reading as busy or quiet. [Source verification](../evaluation/source/source_verification.json) · [Public outcome readout](../evaluation/OUTCOME_READOUT.md)

**Checks and work.** The adapter verified the recorded file hashes before loading the ledgers. It reconstructed the original local-hour and day predicates, checked their binary hashes against all 96 scored clock–issue commitments, and checked the base and both native north probability vectors. It matched the timestamp grid to the verified north assessment. It inspected the review and first-service ledgers, including terminal releases. The first-service forecast check had zero applicable panels. A five-hour artificial fixture exercises routing, north log gains, the alternatives selected by both rules, missing labels and repeat-visit counting. [Adapter](continuation_public.py) · [Execution receipt](../evaluation/execution_receipt.json)

Per native arm and clock, commissioning ranked 11 candidates on 16,770 known north history rows, charging 184,470 candidate–row scores. Scored deployment performed another 48 rankings over 528 candidate entries in total, with zero known north fit rows or candidate–row scores. The continuation audit performed zero additional commissions, searches, frozen-function evaluations or target loss evaluations. File reading, hash checks and the small arithmetic fixture are separate costs. [Native work counters](../evaluation/work.json) · [Audit work](continuation_public.json)

Run `.venv/bin/python -B research/growth_coordination_20261120/round_22/checks/continuation_public.py` from the repository root to regenerate the numerical report from the frozen issue and assessment receipts.
