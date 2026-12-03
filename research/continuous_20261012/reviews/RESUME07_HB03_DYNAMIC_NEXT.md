# Minimal admitted dynamic engineering follow-up (static planning only)

The smallest informative next target preserves E11's exact synthetic fixture (d=2,c=6,n=4,g=2,v=2, generator seed91, model seed17) and candidate arm. Omit the synthetic `test_extra_cap=0` fault injection and allow the unchanged default extra budget. No science CONFIG, threshold, loss, optimizer, seed or fixture change is needed. This is one prospective new bounded attempt, not reuse of the consumed E11 slot. This report executes no target and grants no execution.

## Independent integer admission check

I read the E11 frozen engine and matching Bridge fit grammar. E11 resolves Costs from adapter_witness_bridge_v1/frozen_costs.py; that file is byte-identical to the inspected revision2 cost source. I transcribed the relevant integer formulas into an inline stdlib-only calculation, without importing any project module, NumPy, model or data.

For width8: P=78, full state raw bytes=2640, epoch=12052, stream=85, checkpoint=6042, init=2123, decision=560. decision48=800. fixed8=1615653 and fixed16=2933061. The frozen default candidate total cap=floor(1.15*fixed16)=3373020, and default extra cap=floor(.15*fixed16)=439959. The exact contest_extra(8,7,delete)=38923; the corresponding width7→6 and6→5 extras are34735 and30547.

At the first legal deletion ending epoch40, current width must still be8, because the earlier growth is geometrically illegal at d2. The predecision-spent value including the opportunity charge is:

`init8 + 38*(epoch8+stream) + 8*checkpoint8 + 2*decision8 = 512785`.

Its full reservation is:

`2*(epoch8+stream) + extra(8,7) + checkpoint8 + tail(8,40,8) = 1146111`.

Thus total=1658896<=3373020. Extra plus remaining decisions is `2*560+38923+4*800=43243<=439959`. Admission is unconditional on the observed loss values, provided numerical execution/guards succeed.

A stronger conservative bound covers all three deletion opportunities irrespective of which earlier challenger is selected. Width remains5..8; all surviving units retain born=0 and are eligible; every component of these deletion cost formulas is nondecreasing over the widths5..8. Therefore total fit work is at most `fixed8+3*38923+6*800=1737222`, below total cap. Total extra/future-decision reservation is at most `3*38923+6*800=121569`, below extra cap. Consequently epoch40,80,120 should all admit, while growth at20,60,100 still correctly refuses k4>min(d2,c6). This is a shape/budget proof, not evidence that execution has happened.

## Predicted grammar and acceptance

A refused event has5 calls (decision,2 streams,2 ordinary epochs); an admitted candidate event has13 (decision,norm,delete-copy,continue-copy,2 streams,4 branch epochs,2 final gates,pair selector). Relative to E11274 calls, three admitted deletes add24: exact298 calls and596 before/output snapshots,120 distinct streams,126 actual training epoch calls,25 gate checkpoints and6 final branch gate evaluations. There are3 actual deletion challenger constructions even if every final selected action is continue. There are3 decisions between paired endpoints; final selected structural edit count may be0..3 and must not be forced. Output widths and selected checkpoint are unknown. Maximum parameter-update items126*78=9828; exact count depends on chosen widths and must be reconstructed. Each endpoint follows the prescribed shared epoch stream, and complete optimizer/identity state must be compared, not weights alone.

The scientific total cap remains3373020. A journal arithmetic envelope1737222 is sufficient by this static bound; alternatively keeping the actual candidate cap in Journal avoids two meanings of cap. The distinction must be declared in advance. The computed exact proxy after execution may be smaller, depending on selected widths. Do not require the E11 proxy1619013 or exact9360 update count. Do not enforce sequential global epoch equality on branch calls: the current E11 fit_audit is intentionally refusal-only and tracks current, whereas admitted training mutates alternatives0 (challenger) and1 (continuation). An owner-written new audit must validate both paths using real before/after state and actual streams, full deletion slicing of p/m/v/age/ids/born, unchanged next_id, the norm argmin with stable-ID tie rule, both gates, paired mean/SE/eligibility/score and selection, all25 checkpoints, final state restoration, and returned result consistency. Bridge already has an admitted candidate grammar, but a source-faithful independent numerical audit still needs freezing/review. Preserve actual negative scientific gates.

## Resource proposal and remaining unknowns

Keep the established one-attempt external topology, exact environment and cleanup. A reasonable proposed enforcement envelope is E11's300s outer/285s inner/255s child/240s Journal plus15s external overhead; the total task budget can remain1800s including preparation, independent audit and120s closure. E11 observed57.562440458s and6.209065MB worker storage; the prospective grammar adds8.8% calls and5% epoch calls. These percentages are not a runtime/storage guarantee because extra state references, repeated raw reads and independent audit work differ.

Start the freeze at the same32MiB worker,16MiB attempt,12MiB Journal,1MiB inner observer,64KiB outer observer, max300 calls and4 stages; expected actual298 calls leave2 calls of headroom. These are hard stop limits, not certified sufficiency. Owner must inspect worst-case two-branch serialization and terminal payload sizes before admission; a safe explicit local storage revision may be reviewed in the new plan, but no silent overrun or retry. No future call needs width>8; retained raw state byte bound2640 helps but does not bound JSON references, object headers or manifests. Actual RSS, complete path runtime/bytes, numerical tolerances, final choices and exact proxy remain unknown. E11 audit uses fixed width8/no alternative contexts and cannot simply be renamed. New run must preserve STOP guards, independent runtime/source freeze, admission receipt, all failure costs, and owned-process reap evidence.

## Priority relative to immediate-utility diagnostic

Prioritize this admitted deletion candidate target on the experiment main line: it fills a concrete previously unexecuted engine branch with no fixture tuning or scientific-constant change. Enlarging d to4 is unnecessary for this minimum; defer actual growth/SVD/QR to a distinct later task. This follow-up gives no growth coverage, screened/scratch/cohort coverage or benchmark claim.

A cached-exact-versus-physical immediate-loss diagnostic remains valuable and can reuse one predesignated exposed E11 checkpoint/partition, without fitting. It should be a distinct, explicitly frozen measurement task with all8 IDs, complete shared extraction/copy/I-O/transcendental/RSS/cleanup accounting and predeclared numeric agreement. It does not need to precede this already feasible engine branch. Do not use the interval result to promise saving: current all-ID output requires all exact evaluations, cached extraction already exists, and tiny n4 timings are likely dominated by overhead. Theory can remain checkpointed until that separate measurement is authorized; no new counterexample or generic derivation is needed. No checkpoint arrays were read in this planning task.

## Boundaries

CONTROL was active and no live STOP.json existed before reading and writing. Only this report and its JSON companion are written. No project imports, target execution, training, source mutation, peer chat dispatch, checkpoint payload read or experimental seed search occurred. Exact source hashes are in the companion. This planning task's300s command budget is conservatively charged in full; it has1 thread and files below1MiB. It does not change prior owner costs or attempt consumption.
