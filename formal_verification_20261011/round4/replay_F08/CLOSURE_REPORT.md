# F08 bounded replay recovery — partial closure

The controller stopped before launching the first checker. Its full prelaunch file-identity guard passed, then the inherited nonempty `LD_LIBRARY_PATH` failed the explicit no-loader-overrides precondition. There are zero diagnostic checker invocations and zero fresh invocations. This is a conservative environment-admission failure, not evidence that a wrong library was loaded, not a kernel rejection, and not a successful replay.

The exact failure, environment value, guard result, traceback and driver accounting are retained in `LAUNCH_ENVIRONMENT_BLOCKER.json`, `guards/01_before.json`, `RUNNER_FAILURE_20261015T063116.json` and `DRIVER_20261015T063116.json`. The guard consumed 10.253703000023961 seconds; the driver consumed 10.401321832963731 seconds including that guard. Only its uncovered 0.14761883293977007 seconds is added separately. No retry was performed.

## Preserved provenance

`RUNTIME_BINDINGS.json` binds 25,175 files, 5,036 serialized imported modules and 92 absent optional paths. The actual Lean metadata inspector enumerated each of the five requested target sets as an exact singleton. The compact restart bundle contains 68 exact files: 23 project/wrapper sources and 45 object/trace artifacts, totaling 16,679,416 bytes. Dependencies are bound by path and hash rather than copied recursively. The independent source/bindings review and its later controller corrections remain distinct evidence; controller clearance did not grant proof acceptance.

One initial metadata Lean inspector failed on a reserved identifier and its original source/logs remain preserved; the explicit metadata-only repair is recorded. Two reviewer metadata failures are also retained in the reviewer ledger, including an unmeasured parser failure conservatively charged one second. No project proof source, dependency or object was rebuilt. The two old F07 fresh timeouts remain unchanged evidence in the referenced immutable F07 package.

## Acceptance boundary

Canonical status remains 229 source records, 32 fully proved original statements, one checked refutation and 196 unfinished records. Accepted technical scope remains 61 modules and 1,025 scoped declarations. The F07 strict 65-module/1,113-declaration union stays staged. B3 has not been promoted; there is no proposed integration from this run. The corpus denominator and both global acceptance gates remain unmet. No O3 work, new theorem, corpus expansion, paper edit or experiment was performed.

## Required next decision

A specific bounded environment/controller recovery is needed before another checker launch: either bind the relevant inherited dynamic-loader environment and actual native-library provenance, or explicitly sanitize it consistently for the metadata inspector and checker and re-establish the necessary admission evidence. The effect of this particular `LD_LIBRARY_PATH` value has not been established. Preserve this failed driver invocation and the unchanged F08 accounting; an environment change must not silently bypass the approved identity baseline or erase the prior-failure guard. No automatic rerun is authorized by this closure.

`DELTA/MANIFEST.json` freezes the compact evidence and references the old F06/F07 manifests by exact hash. The external `FINAL_CLOSURE.json` reconciles all post-freeze helper receipts, cumulative time and storage. It includes a 16 MiB storage reserve and distinguishes known logical/file-allocation sizes from unknown physical APFS sharing and filesystem metadata. Reasoning and orchestration time are unmeasured, not asserted zero.
