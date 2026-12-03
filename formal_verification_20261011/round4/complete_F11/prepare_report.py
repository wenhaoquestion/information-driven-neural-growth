"""Write the stable evidence summary after the single replay succeeds."""
import json
from pathlib import Path
W=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text())
r=read(W/'runs/fresh01/RECEIPT.json');assert r['success'] and r['identity_after_passed']
runtime=read(W/'RUNTIME_BINDINGS.json')
failures=[]
for p in sorted((W/'runs').glob('*/RECEIPT.json')):
 x=read(p)
 if not x['success']:failures.append(p.parent.name)
(W/'CLOSURE_REPORT.md').write_text(f'''# F11: complete original DG1 and bounded semantic intake

DG1 is completed under its unchanged original source statement. Canonical accounting is233 registered source records,35 complete originals,1 checked refutation and197 unfinished. Other232 originals and prior1165 authored theorem exports remain unchanged. The accepted composed union is72 mathematical modules/1235 authored theorem declarations. Both global acceptance gates remain not_met.

The full original group has79 theorems:70 new and9 accepted dependencies. The separate25 definitions/abbreviations and8 generated structure support rows receive no theorem credit. `review/FINAL_FIDELITY.json` binds the exact source statement,full clause map,actual types,source conventions and complete declaration group.

The exact-real finite d-by-h-by-six tanh/softmax mean-CE model includes every independent W,b,V,c parameter and corresponding Adam field. Outgoing class-common translation preserves all raw gradients,full gradient norm,and the exact source floor-clipping factor. Ordinary local-age Adam commutes with translation without assuming zero-sum Adam updates. Two trajectories are independently iterated from their own full initial states over every prescribed common nonempty batch sequence. Moment validity,positive bias corrections/epsilon,metadata and counters are included. Natural counters cover every finite horizon; the source int64 contract bounds initial clock plus horizon by2^63-1. Birth markers need not precede the optimizer clock. The least-index argmax tie convention is proved.

This is a mathematical exact-real interpretation of source equations,not a float64 refinement,aliasing/runtime-guard proof,reachable checkpoint claim,controller equivalence,scientific improvement,or completion of DG2-DG4.

All four new mathematical sources and the scoped wrapper passed strict compilation. Actual type/definition/axiom/direct-dependency exports were checked. Only propext,Classical.choice and Quot.sound occur. The single fresh VerifyGaugeTranslation replay passed in{r['elapsed_seconds_including_cleanup']:.9f}seconds. Its actual closure contains{runtime['serialized_project_modules']} project/wrapper modules within{runtime['serialized_imported_modules']} imported modules. Both full identity guards passed over{len(runtime['identities'])} files and{len(runtime['absent_paths'])} absence states. All owned processes were reaped. This uses the same pinned Lean kernel; there is no new full72-module VerifyAll replay or independent kernel.

Every failed development command remains retained: {', '.join(failures)}. The replay had exactly one attempt. Historical F06-F10 ledgers and immutable checkpoints remain unchanged. `FINAL_CLOSURE.json` records the final conservative resource and retained-storage census,including whole agent allocations,failed attempts,helpers,guards,full120-second finalization reserve,and full canonical overwrite sizes.

Semantic intake adds4 exact-byte groups/4 paths/304 manuscript lines,42 contiguous spans and36 numerical table cells. Supporting-code intake is257 lines. Together with172 root context lines conservatively charged,the whole-task intake is733/1000. The prior94/140/23604 records remain intact; totals are98/144/23908. Inventory earns no original-record,proof or replication credit. Empirical caveats are retained.42 frozen groups and809 initially unfrozen files remain unresolved; the global denominator is incomplete. CAND-F10-uniform-objective-transfer remains pending genuine global deduplication.

The next exact semantic boundary is phase2/manuscript/experiments.tex:1-355,SHA256 da3cede73ec0cea748342b90aa085c996f81fe470202e0c434e46fc41ef16f1f. A separately bounded DG2 deletion/recovery proof is the next original-claim candidate after coordinator intake.

The167-page research manuscript and PDF remain byte-unchanged. No paper rebuild,training,data/test read,model execution or dependency installation occurred. The compact immutable delta references accepted F10 rather than copying previous checkpoints. Coordinator independent intake remains required.
''')
print('Prepared closure report from successful replay evidence.')
