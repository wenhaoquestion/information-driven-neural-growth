# R04-T02: a cost test for a continuation-event trigger

**Decision:** do not train a continuation-trigger extension as the sole cost remedy. A retrospective, free and perfect trigger already misses the frozen fitting-cost limit on this cohort. The useful next work is a source-level cost redesign with an explicit additional saving, before another development training experiment. This closes one restricted intervention; it does not rule out small-start growth/deletion in general.

## Scope and evidence

This review asks exactly one new mechanism question: **could a pre-event trigger that skips every ultimately unneeded structural contest meet the existing cost limit while keeping the observed adopted growth/deletion events and their contest implementation unchanged?** “Unneeded” here means only that the saved event selected continuation. It is a retrospective label, not an observable predictor or a causal statement about unit usefulness.

I read the active control, absence of STOP, dispatch, protocol, locked summary, actual kernel and relevant inherited controller code. The calculation uses only the eight locked final-cohort screened training/development JSON files and their eight matched-width scratch training/development JSON files. No model arrays, test files, test predictions, evaluator or learner were loaded. No test loss was recomputed. The full primary interpretation and all-in search/amortization comparison belong to the root review, not this calculation.

The primary quality finding remains unresolved; this exercise addresses only the observed fitting-cost restriction. The protocol requires screened fitting work at most `1.15 × scratch` for its useful dynamic-path condition. Scratch here is the conditional supplied-width comparator with its selected width-specific configuration; its architecture discovery and tuning are not free in an end-to-end comparison. The calculation does not remove those historical costs or reinterpret this necessary fitting-cost check as the whole acceptance gate.

## Exact saved-ledger partition

Kernel `fit_epoch` returns the charged training work between the pre/post calls to the inherited trainer. At every screened event, `screen.midpoint` retains the first-epoch cost of every alternative, while `candidates` retains both epochs for the two survivors. `selected_order` identifies the adopted branch. The partition is therefore:

`all branch training = adopted final branch + screened-out midpoint branches + unadopted final branch`.

The script verifies this per event and against the complete `branch_*` categories. It verifies the complete cost again as ordinary fitting plus all branch fitting plus all remaining charges, including outer development scoring. Each input training file matches its EVALUATION_LOCK hash. All 120 epochs remain charged even when the selected checkpoint is earlier; no hindsight checkpoint truncation is used.

Mean declared work over the eight seeds:

| Component | Work |
|---|---:|
| Complete screened fitting procedure | 4,256,643,231.875 |
| Matched-width scratch fitting procedure | 1,873,742,995.500 |
| Frozen screened ceiling, `1.15 × scratch` | 2,154,804,444.825 |
| Ordinary 72-epoch fitting | 1,042,927,965.000 |
| Adopted two-epoch branches across 24 events | 711,204,264.000 |
| Screened-out one-epoch branches | 1,089,124,606.500 |
| Unadopted final two-epoch branches | 732,071,001.000 |
| All non-fitting work, including gates and outer development | 681,315,395.375 |

The required saving is 2,101,838,787.050 work units, or 49.3778% of observed screened work. Proposal plus cached ablation ranking totals only 320,937,723.125 (about 7.54%); making both free cannot bridge the gap. Even making **every unadopted branch fit free**, while retaining other observed charges, leaves 2,435,447,624.375, or 1.29978 times scratch. That scenario still needs an additional 280,643,179.550 of non-fitting savings (41.19% of that category).

The adopted trace’s training component alone is 1,754,132,229, or 0.93616 times scratch. Thus the budget above that component is only 400,672,215.825 for all residual candidate training, structural selection and other charges. Conversely, even if all non-fitting work were free, at least 77.9995% of the unadopted branch-fitting work must disappear under this fixed-trace accounting. These are conditional bookkeeping bounds for this source implementation, not universal lower bounds for all training algorithms or hardware.

## The single trigger question fails its optimistic check

Across 192 recorded events, the selected actions were 157 continuations, 21 growths and 14 deletions. The stronger check supplies a free oracle telling the controller exactly which events will select continuation. At those 157 events, it removes all recorded:

- Growth/deletion branch training, leaving the two continuation epochs charged.
- Proposal, cached ablation, structure copies, candidate validation, midpoint screening, candidate loss reductions and candidate/screen selection work.

The event-specific amounts come from differences of the cumulative category ledgers. All adopted-edit contests, all ordinary fitting, epoch stream setup, initialization, checkpoint evaluation/copies/selection, selected restoration and outer development scoring remain charged. No partial branch cost is double-counted. This is deliberately favorable to the trigger: there is no trigger-evaluation cost or error, and even its event-internal continuation candidate gate queries/copy are waived.

This oracle removes 2,067,266,447.750 mean work, leaving **2,189,376,784.125**, or **1.16845095 times scratch**. It misses the frozen 1.15 ceiling by **34,572,339.300** work units per delivered fit on the observed cohort. Five individual seeds fall below their paired ceilings and three exceed them; the conclusion is about the prespecified cohort-mean fitting criterion, not a universal per-seed failure.

Consequently, learning a predictor of continuation opportunities cannot by itself rescue this same-path, unchanged-edit-contest implementation: even perfect free predictions are insufficient. A real detector’s computation or false positives would add cost; false negatives at adopted edits would change the path, and their quality/size consequences cannot be inferred from this oracle calculation. No oracle was implemented, no alternate trajectory was replayed, and the chosen-action flags must not be presented as available pre-event information.

## What would justify further development

The immediate next source action is to require a concrete budgeted implementation sketch before training: identify an additional eliminated cost at adopted-edit contests or elsewhere exceeding **34,572,339.300 plus the detector’s complete mean cost and other new charges**, with an explicit account of which source transitions and optimizer states it preserves. If the proposed saving relies on a changed path, its quality/size behavior needs separate development evidence; the saved ledger cannot supply it. This is a necessary accounting requirement, not sufficient evidence that the method will meet the unchanged quality criterion.

Only after that source budget passes should a separately authorized development experiment be considered. It would need a predeclared trigger and cost accounting, information available before decisions, retained old Adam moments/ages and clipping semantics, matched comparison schedules, and measured growth/deletion retention and recovery/ablation behavior. It must demonstrate an actual quality-size-cost tradeoff on development data before a new prospective test is proposed. This does not authorize more seeds on the completed Landsat test, outcome-driven event timing, or reuse of its exposed test as confirmation.

The Adam results explain why a raw SVD growth score is not an optimizer-aware multi-epoch decision oracle. The fixed-subspace rotation result isolates one fresh-block first-step effect while preserving old first updates under its stated conditions; the observed finite-step/gate reversals prevent upgrading it to a reliable event trigger. Neither result predicts whether continuation will beat refitted growth/deletion. The failed hard-screening bounds and orientation-adoption route remain closed.

Deletion remains in the question because all 14 adopted deletion events are preserved in the oracle scenario. Small final width does not prove their utility. In the actual source, `grow_only` disables deletion **and** uses the cached two-epoch evaluation of all candidates, whereas `screened` uses the one-survivor midpoint rule. Their comparison therefore does not isolate a causal deletion effect; the frozen comparator is retained with this interpretation limit.

## Reproduction and resource record

Run `python3 theory_line_20261011/round4/pilot_review/mechanism_ledger_audit.py` from this workspace. The script uses Python standard-library JSON, hashing and integer/float arithmetic only, checks active CONTROL/no STOP before every input/event, and enforces a 90-second computation guard. Two local ledger versions were executed while refining the same necessary-condition test: measured script wall times 0.599818 and 0.580112 seconds (1.179930 seconds total), CPU times 0.589384 and 0.566956 seconds (1.156340 seconds total), one thread. Source inspection and prose preparation are not modeled compute; no full hardware FLOP claim is made. Final supporting JSON is 94,077 bytes; the report/script/JSON together are below 0.12 MiB and the assigned 3 MiB cap.

The first run was the partition-only calculation; the second added the one sharper continuation-oracle test. The first draft full JSON (SHA-256 `83e872bc4e319e95c5e6ae27764bfb15166212e5ca88564e8240e37486d8a6ec`, 80,877 bytes) was replaced at the same draft path and is not retained byte-for-byte. `mechanism_ledger_first_run_receipt.json` preserves its tool-output amounts, resource use and disposition. Every shared scientific amount is unchanged in the final JSON. Both runs are charged above; there was no additional training, alternative detector, or omitted unsuccessful scientific trial.

Stable input/output hashes:

- EVALUATION_LOCK: `fc01843f455a6b345603c95d64b98f82f2a94446de244609a4f47945fc16e776`.
- Current protocol: `c8bd6b57cd241fe6acb2edbcd43bb23474452b0230dd2335e855bcd3bafb003f`.
- Kernel: `221ae546ba0f37c8de8aaf722ddf56479712d348d7cbd4c86f7a7c983969806b`.
- Inherited controller: `d84189630bfe0f88a9a330262f14d4ecb9bc04f3a54c91d06fb53dad14fe29fe`.
- Supporting script: `581553e0b3cb4bc9f7229b00b36e9a69ee234de89499231072931abd63016d70`.
- Supporting JSON: `277a9eac398a31d3cd4c0573eafa99388f54a43154fc16c724ad476add68d596`.

The JSON includes all 16 training/development input hashes, per-seed totals, per-event partitions and mean category costs. Runtime fields mean a later permitted replay changes the output hash without changing the deterministic scientific amounts.
