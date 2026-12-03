# R1 finite outcome-policy fault plan

Status: SOURCE ONLY; no runtime import, fixture execution, diagnostic worker, array creation, or scientific-data access. The first proposed batch contains finite lifecycle faults, not the earlier 32-call traces. A source freeze, independent source review, and a new coordinator execution admission remain required.

Policy: `policy/HB10_E05_OUTCOME_POLICY_v1_EN.md`, SHA256 `79200101ac9f35aa826e1978ed2245d3b9266ed5dcc739f4627904471e79cf45`. Its review is `policy/HB10_E05_POLICY_REVIEW.md`, SHA256 `7e5780c5cef4ab2fc2dfaffe422cca4b9869901d97d5104a7390aaa99c76f9fa`.

Every logical fixture has a distinct single-use attempt identity and retained directory. Expected faults may share the admitted engineering worker process; their successful assertions never certify the failed fixture as scientific data. A mocked process seam supplies engineering evidence only. No mocked `Popen` exit/reap stands in for an observed scientific child. The worker report must enumerate expected quarantined fixture identities and state that no fixture supplied metrics or learner results.

| ID | Injection or condition | Required observable outcome |
| --- | --- | --- |
| J01 | STOP after `begin_stage` obtains live ownership, before its final validation | Preserve primary STOP; clear live stage; poison live capability; no further call or ordinary load; no restarted execution. |
| J02 | Call closure replaced, then publication/exit error; emergency marker write also fails | Preserve primary cause, poison owner regardless of surviving closed files, no ordinary result access or certification. |
| J03 | Stage closure replaced, then publication/exit error; marker also fails | Same as J02; no later stage or completion. |
| J04 | Cohort completion replacement/publication error | Inner completion existence is insufficient; owner poisoned, outer attempt cannot succeed. |
| J05 | Lock entry, lock context exit, reentrant operation, argument precheck, or fresh-source prevalidation error | Whole public-operation wrapper poisons even before the old callback try; callback does not run where failure precedes it. Preserve original failure when cleanup also errors. |
| J06 | Constructor bad identity/config or failed initialization after capability use | No replacement Journal can obtain the consumed capability or restart the existing attempt. |
| J07 | Successful live internal load; then detached mutation | Sole original capability may read after strict guards; loaded values are detached; this is not external acceptance. |
| A01 | Supervisor preparation fails before or after durable identity reservation | Child not started; retained identity is never reused when preparation may have committed. |
| A02 | Start claim fails/duplicates; direct worker replays environment without inherited bound pipe | No execution capability. PID/environment/lease hash alone is insufficient. |
| A03 | Parent process outcome or reap is unknown, nonzero, or inconsistent with child poison | Audit only; no certificate/read grant; no second start. |
| A04 | Certificate write, replace, file sync, directory sync, or after-commit/before-return acknowledgment fails | Live publisher returns no acceptance; outcome unresolved; certificate existence does not establish past commitment. |
| A05 | Explicit independent reconciliation freshly validates evidence, but fresh certification fails or loses acknowledgment | Remains unresolved; no automatic retry loop and no learner resume. |
| A06 | Exit0/reaped but missing plan outputs, corrupt fresh bytes, invalid resource evidence, unresolved failure, or poisoned child | No certificate despite exit0. The full missing-plan/invalid-resource permutations are validator source obligations; the first finite suite does not inject every permutation. |
| A07 | Independently validated, successfully committed external certificate | Detached readonly result grant only; ordinary training restart still denied. Engineering certificate, if used in a fixture, is explicitly excluded from scientific acceptance. |
| A08 | Audit grant on incomplete/corrupt cohort | Audit may inspect retained evidence; ordinary `load`, mutations, continuation, and metrics use remain unavailable. |

All rows are prospective source obligations until an admitted execution receipt identifies the exact source and each observed result. Source-derived counterexamples in frozen E04/v3 are not represented as executed reproductions. No wall-time, storage feasibility, power-loss durability, hostile-writer protection, exact-once response, or full scientific pipeline completion follows from this matrix.

The frozen source inventory is `FAULT_FIXTURES.json`: 19 unittest methods, 12 unique Journal trial identities and 15 separately named mock-supervisor cases. It distinguishes incomplete/corrupt failures from poisoned but structurally valid closed artifacts. Both categories are quarantined. Mock certificates always contain an empty released-root list. Positive detached external result access and normal-audit-load rejection belong to the parent's actual exit0/reap/certification path, not a fake process assertion. The one worker replay test has no fixture trial. The certificate file-fsync case targets only the tracked certificate temporary's descriptor and inode; aggregate fsyncs remain real. The post-Popen hook case checks retained process ownership, same-supervisor certification denial, and permanent no-retry behavior. These counts are source/AST-derived only; executed tests remain zero.
