# F08 ENV-RECOVERY03 — fresh replay passed; integration proposed

The four exact singleton default diagnostics and the single fresh `VerifyBirthWitness` replay all exited normally with code 0. Every checker child was reaped, its owned process group was absent, each attempt met its cleanup-inclusive cap, and every pre/post identity guard passed. This provides the previously missing fresh same-kernel replay evidence. It does not itself change canonical acceptance.

| Check | Seconds including cleanup | Cap |
|---|---:|---:|
| Project.BirthWitnessGeometry, default | 18.71583500003908 | 45 |
| Project.BirthWitnessSpectral, default | 19.64095054101199 | 45 |
| Project.BirthWitnessModel, default | 15.417025750037283 | 45 |
| Project.BirthWitnessBounds, default | 17.449392416980118 | 45 |
| VerifyBirthWitness, fresh | 435.5016290830099 | 1,200 |

The diagnostics total 71.22320370806847 seconds, below the aggregate 180-second cap. The fresh command was the pinned absolute `leanchecker -v --fresh VerifyBirthWitness`; stdout was `replaying VerifyBirthWitness with --fresh`, stderr was empty, and its return code was 0. Final owned-process usage was 381.358533 user CPU seconds, 16.774181 system CPU seconds and 2,963,259,392 bytes maximum RSS on macOS. The verbose label is not a declaration-level progress report. Only the final receipt and subsequent identity guard establish completion here.

The requested nine-field Popen environment remains identical to ENV02. The corrected Python binding helper verified every requested field exactly, rejected missing or changed fields and all other extras, and separately recorded its sole extra `__CF_USER_TEXT_ENCODING=0x1F5:0x0:0x0`. Both requested and Python-observed maps exclude every `DYLD_*` and `LD_*` key. Static git/otool subprocesses and all checker launches received the explicit requested map; the Python-observed map was never forwarded. No shell or system environment was changed. No origin or general harmlessness claim is made for the Python-role field.

The successful ENV02 Lean inspector was reused by exact source, output, receipt, command, executable, map and cwd bindings; it was not run again. The ENV03 binding helper completed in 10.44403312500799 seconds. It verified 25,175 current file identities, 92 absence paths, the 5,036-module import closure, all singleton target sets and pinned clean dependency revisions. It also recorded static Mach-O linkage information for eight pinned executable/library files. Those static records do not enumerate every runtime-loaded image or certify all system/shared-cache resolution.

An independent source/binding review bound the final launch clearance to 16 exact files and the reused references before checker execution. Ten subsequent identity guards passed. The old initial pre-Popen environment failure and the later ENV02 Python comparison failure remain intact and charged; only those exact known failures were explicitly acknowledged by the new admission. No new ENV03 helper or checker failure occurred, and no automatic repeat was used.

The compact `DELTA/MANIFEST.json` references earlier immutable packages, successful inspector output and restart bytes by hash. It does not recursively copy old DELTAs or dependency caches. The external `FINAL_CLOSURE.json` gives the final cumulative command charge from the accepted 247.31902724929387-second baseline, including new helper/checker/guard/review/driver/finalization work and the conservative miscellaneous allowance. Logical and allocated-file bytes include all retained F08 versions; the 16 MiB reserve remains explicit. APFS physical sharing and filesystem metadata are not certified, and unmeasured reasoning/orchestration is not asserted zero.

`PROPOSED_INTEGRATION.json` retains the complete original B3 statement, source/proof file hashes and all 97 declarations in its fidelity-reviewed group. The staged strict 65-module/1,113-declaration union and accepted F06 evidence remain the composition basis. The proposed original-proof count is 33 only if the coordinator independently accepts the integration. The actual canonical registry remains 229 records, 32 complete originals, one checked refutation and 196 unfinished records, with 61 accepted modules/1,025 declarations. No registry, accepted technical export or manuscript was changed.

The B3 source concerns the specified finite positive-epsilon, full ordinary Adam counterexample with the strict CE gap greater than 0.000384. Its complete source conjunction and model bridge remain governed by the existing fidelity review. This replay adds no claim about stored training runs, generalization, numerical implementation equivalence or an independent kernel implementation. Both overall acceptance gates and the corpus denominator remain unmet. The only next action from this closure is independent coordinator intake of the successful replay and proposed B3 integration.
