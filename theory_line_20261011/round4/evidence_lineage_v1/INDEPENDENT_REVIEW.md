# Independent source and arithmetic review

Reviewer: existing child /root/orientation_opt_review. No project imports, tests, target execution, payload reads, numerical work or writes were performed by the reviewer. Source/inventory helpers were read-only. Each review checked active CONTROL and absence of live STOP. Three active intervals are charged in full, including reading and reasoning rather than only command wall time.

| Pass | UTC interval, 2026-10-18 | Charged seconds | Reported helper seconds | Outcome |
|---|---|---:|---:|---|
| Call/field lineage | 00:02:05–00:05:42 | 217 | 0.000024918 | Confirmed recurrences, initialization equality, typed tolerance, age[c] reuse and first-event deletion restriction; corrected minimum reference node to131 bytes |
| Metadata/object arithmetic | 00:08:58–00:10:45 | 107 | 0.061397042 | Manually checked helper source/output and metadata coverage; accepted conditional bounds and explicit remaining premises |
| Frozen E08 and final candidate formula | 00:14:03–00:14:24 | 21 | 0.000071623 | E08 relevant hashes unchanged in core; no full-cohort envelope change; confirmed aggregate4ΣA term |
| Total | Three bounded passes | 345 | 0.061493583 | Scoped source review passed |

Material corrections and their disposition:

- The minimum canonical state-reference node is131 bytes, not132: dtype strings have three characters. The final helper and proof use131. The default-reader lower bound remains above32 MiB.
- The first arithmetic attempt's maximum terminal output used the width20 state node instead of width48. Final helper adds8 bytes, yielding381978. Preserved attempt01 source/output are historical, superseded artifacts; no target rerun occurred.
- Root found a prose-only aggregate candidate auxiliary coefficient16ΣA in the first RESULT draft. It must be4ΣA because each admitted candidate event adds four auxiliary occurrences. CALL_LINEAGE.md and both arithmetic outputs already used the correct per-fit count. The first draft is retained as RESULT_draft01.md; final prose was corrected before freeze and independently confirmed. No final numerical result changed from this prose correction.

The reviewer specifically confirmed proposal singular values are a Python float list, ranking's base array and NumPy tolerance scalar are typed members, terminal events repeat the tolerance, and fallback internal deletion states are not successful Journal state outputs. It challenged treating aliases/clones as new physical objects and treating independent width/count maxima as jointly attained. The final package preserves those distinctions.

Review scope is not a kernel-checked theorem, exhaustive exception-path proof, full E08 execution review, process/RSS measurement or scientific acceptance. The failure raw/object reserve, arbitrary driver metadata and tree-node/depth reconciliation remain explicit prerequisites, not silently passed checks.
