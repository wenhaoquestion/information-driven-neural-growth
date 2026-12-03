# R04-T02 independent adversarial interpretation review

**Decision: the substantive interpretation and restricted cost argument pass at the versions below. One narrow denominator wording correction remains in the cost note.** This review does not certify a successful learner, equivalence, causal unit utility, or a universal lower bound. The warranted disposition is to close the completed pilot as unresolved under its primary rule and require a source-level cost contract before proposing more development training.

## Scope and version binding

Active CONTROL and absent STOP were checked before review batches. I inspected the frozen protocol, locked selections and width freezes, saved seed summaries, scalar calculation scripts/outputs, relevant kernel accounting, and the three prose reports below. The seventeen small source hashes in the interpretation calculation were checked, along with the locked selection identities. This is an interpretation/source-accounting review; the coordinator owns the separate full prediction audit. I did not run training, a model forward, an optimizer update, the evaluator, or the full metric audit, and did not read official test data or model arrays.

| Reviewed artifact | SHA-256 |
|---|---|
| `EVIDENCE_REVIEW_v1.md`, including final next-action section | `269e7ab383370bcf4e450248976954705ff98690f34611da357b7650b9236d7e` |
| `COST_CROSSOVER_REVIEW.md` | `c883129e9ff6dfb40fe87a9a326c4c02be5fefbdb7a6af2886092db747f03d94` |
| `MECHANISM_NEXT_QUESTION.md` | `d4bb7019455b51b70948f2fd388075a2f035f41f7d3a80454ccbcf71b90ed10f` |
| `INTERPRETATION_CALCULATIONS.json` | `60eb08ab6c3e9a73aa47f9186f95ae6872060c297096c1de62c55b662856a9ae` |
| `cost_crossover_calculations.json` | `61a7c7b40daebcb480c472af416e699bcb1c05f6163096b3cf1585ed7dda2dc7` |
| `mechanism_ledger_audit.py` | `581553e0b3cb4bc9f7229b00b36e9a69ee234de89499231072931abd63016d70` |
| `mechanism_ledger_audit.json` | `277a9eac398a31d3cd4c0573eafa99388f54a43154fc16c724ad476add68d596` |
| Frozen evaluation lock | `fc01843f455a6b345603c95d64b98f82f2a94446de244609a4f47945fc16e776` |
| Frozen protocol | `c8bd6b57cd241fe6acb2edbcd43bb23474452b0230dd2335e855bcd3bafb003f` |
| Numerical kernel | `221ae546ba0f37c8de8aaf722ddf56479712d348d7cbd4c86f7a7c983969806b` |

## Primary and secondary interpretation

The primary scratch-minus-screened CE mean is 0.0013501884 with t(7) interval [−0.0083260678, 0.0110264446]. It crosses zero and both ±0.005 boundaries. Consequently it establishes neither equivalence nor the frozen scratch noninferiority condition, and does not establish the screened quality advantage. Eight optimization seeds on one fixed split do not supply eight independent datasets; the interval also conditions on shared tuning and selection evidence.

The ratio of mean complete fitting costs, screened/scratch, is 2.2717327, independently failing the 1.15 dynamic gate. Its reciprocal 0.4401926 passes the scratch cost limb without passing the scratch quality limb. Accuracy cannot replace CE after outcomes are known. Width equality in the primary comparison is designed into the scratch comparator and is not evidence of a size advantage.

The screened/cached comparison meets the stated secondary reference descriptively: screened-minus-cached CE upper interval endpoint is about 0.001846 and fitting work falls 20.3511%. The reports correctly do not turn this into a confirmatory primary success or general ordering claim. Screened versus grow-only simultaneously changes deletion availability and midpoint screening, so it cannot isolate deletion's causal effect. Different gate-query counts further make these complete-procedure contrasts. Compactness, retained weights, and historical diagnostics are not operational utility evidence for these Landsat units.

## Cost boundaries and correction

The five requested widths are {15,16,17,18,20}; only width 16 reuses fixed-grid HPO. Supplied-width scratch excludes architecture discovery but includes the whole observed exact-width tuning pool. In particular its M=1 scenario is not a cheapest single-known-width workflow.

The equations in the cost report are consistent with the frozen coefficients. Conservative discover-then-scratch minus direct screened equals H_S + M S, strictly positive for M≥0. Incremental scratch omits already-paid H_D + M D + H_B, and restoring those terms gives the conservative scenario exactly. Supplied scratch crosses direct screened at the first integer M=28; grid crosses at M=45 under fixed observed coefficients. These are scenario arithmetic, not measured future deployments or new acceptance rules. Actual work and scenario totals must remain separate.

**Required wording correction:** the reviewed cost note §1 says “46 unique evaluated models.” The frozen identity report distinguishes 46 evaluated checkpoint paths, 56 method-labelled records, and 44 distinct complete states. Replace the first phrase with “46 evaluated checkpoint paths,” optionally stating the strict-content count. This review relies on the existing identity audit for the 44-state result; it did not reopen arrays. All actual fits remain charged, including content duplicates. No arithmetic, per-method result, or disposition changes.

## Restricted trigger accounting: no detected category double-counting

At each event, saved midpoint work contains the first epoch for every branch, while the final survivors contain their full two epochs. Therefore branch fitting splits into adopted final work, screened-out first-epoch work, and unadopted final work. The script reconstructs total branch work as midpoint first epochs plus final survivors' second-epoch increments, and verifies equality with branch categories. An unadopted survivor's first epoch is included once, not again in the screened-out sum.

Cumulative event-cost differences can include the preceding checkpoint because the event snapshot precedes checkpoint scoring. This does not contaminate the removal: the oracle removes only its explicit event-internal category whitelist. All `checkpoint_*`, epoch-stream setup, ordinary fitting, initialization, final restoration and outer development categories stay charged. At continuation winners, unadopted branch work equals growth-plus-deletion branch categories, disjoint from the non-branch whitelist. All 35 edit-winning contests remain fully charged. I found no subtraction overlap or accidental checkpoint truncation.

The exact mean complete cost is 4,256,643,231.875 and the scratch reference is 1,873,742,995.5. The frozen ceiling is 2,154,804,444.825. Mean ordinary plus adopted branch updates are 1,754,132,229; unadopted updates are 1,821,195,607.5; remaining work is 681,315,395.375. These sum to the full cost. Freeing every unadopted update alone leaves 2,435,447,624.375, above the ceiling.

The stronger oracle waives candidate fitting and the specified complete contest overhead at all 157 continuation-winning events, including continuation-candidate event gate/copy work, while keeping the original 120-epoch training/checkpoint trace and 35 edit contests. It removes 2,067,266,447.75 and leaves 2,189,376,784.125 = 1.1684509505 times scratch. A small independent rational calculation from the eight saved scalar rows confirmed this mean (17515014273/8), and the exact shortfall 34,572,339.3 = 345723393/10. The cohort mean fails even though five individual pairs pass; those are different denominators.

This result excludes a trigger as the sole cost repair only under the fixed trace, retained checkpoints and unchanged edit-contest charges. A cheaper edit implementation, checkpoint-result reuse, altered event schedule or trajectory, or a different width/reference cost changes the premises. The calculation does not demonstrate a deployable trigger or an accuracy-preserving causal intervention. Future winner labels are free hindsight information only for the optimistic scenario. The current prose states these limits adequately.

## Final next-action section

The reviewed next-action section passes. It asks for an implementable source-level accounting contract, charges the proposed trigger and all retained searches, and requires at least 34.572339 million additional mean savings beyond the idealized trigger scenario at the observed scratch reference. This is a necessary cost condition; a realistic trigger's charges raise the requirement, and a changed trajectory requires its own evidence. Quality and unit utility remain unestablished.

The section does not authorize another exposed-test cohort, margin relaxation, a larger post-outcome grid, or adoption of the unchanged controller. A future proposal would need development evidence, an independently reviewed protocol, and independent held-out evidence. The bound alone cannot supply these. There is no remaining substantive mathematical or interpretation blocker in the version-bound evidence report.

## Review resources and disposition

New computation was limited to small standard-library source/JSON reads, hashes, and scalar rational checks; it stayed well below the 60-second compute allowance, on one thread, with no learner invocation or model-data read. This review is the only new artifact and is below 2 MiB. File inspection and prose reasoning are not presented as a hardware-work measurement. I did not rerun the supplied ledger, crossover, interpretation, or prediction scripts. Their already recorded work remains separate. Previous frozen checkpoints and peer sources were not modified.

**Pass the scientific interpretation and restricted next-action decision; correct the stated 46-model identity denominator before final prose freeze.**
