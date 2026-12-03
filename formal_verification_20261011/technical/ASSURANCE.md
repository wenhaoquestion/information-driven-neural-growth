# Assurance, provenance, and limits

This directory is a **partial formalization**, not a certificate that all mathematics in the research project has been verified. The live, source-level accounting is in `../audit/DASHBOARD.md`; the exact unfinished registered IDs are in `../audit/UNFINISHED_IDS.txt`. The inventory has not reached a complete semantic denominator. Counts of source records, candidate locations, paper mappings, and Lean declarations measure different objects and must not be divided into a purported project-wide completion percentage.

## Current composition: accepted F18 proof scope and F20 semantic normalization

The live registry contains242 source records:38 complete independent originals,1 checked refutation,4 closed nonindependent components, and199 other unresolved records. Legacy remainder203 includes all closed supporting components. F18 closes2 whole supporting components: F09-round4-CU4, F09-round4-CU3. It adds no source records or independent-original credit; all five IC supplier/example/cost records remain pending. Accepted F17 and the prior CU2 two-field metadata repair chain remain intact.

CU4 covers every finite nonempty class type, includingC=1; arbitrary nonnegative probability weights summing1; exponential/log range enclosure; actual CE deletion range and absolute bounds; range(u)<=sqrt(2)*EuclideanL2norm(u); exact signed-activation norm scaling and strict finite-tanh activation bounds. Physical/stable-ID deletion and complete state endpoints use the accepted CU1 bridge. The mean envelope is on any fixed nonempty evaluation set with arbitrary labels. These are magnitude bounds, not sign/order guarantees, recovery claims or efficient-estimator evidence.

CU3 also closes: an actual full observation interface agrees for the CU2 supplied states, including all-input predictions, common labels/evaluation quantities, full outgoing rows/norms, IDs/eligibility and optimizer/clock metadata. Incoming parameters and hidden activations are excluded. No deterministic mandatory strict pair-order rule can be correct on both label0 witness evaluations; ties/abstention do not recover either strict ordering. The same unique minimum-norm ID0 has opposite harm ordering againstID1; no global-argmin claim.

The composition has83 mathematical modules and1466 authored theorem declarations, adding28 theorems and8 definitions; definitions receive no theorem credit. Strict actual types/axioms/dependencies and independent source fidelity passed, followed by one scoped fresh VerifyCenteredUtilityEnvelope in395.9723539580009seconds with exit0/reaping/absent group. The same pinned kernel imported4815 modules;24019 bound file identities passed pre/post guards. No dependency rebuild or full-union VerifyAll replay occurred. F18 composition is coordinator-accepted; both global gates remain not_met.

F20 normalizes the coordinator-accepted full214-line coordinate_obstructions source from F19. Full semantic coverage is108 exact-byte groups/154 paths/24695 source lines; the previous live40-line partial entry is retired to explicit history and is not added twice. All107 previously full source objects remain unchanged.32 frozen groups and809 initial unfrozen files remain pending. Read completion is not a faithful proof, new original/component credit, or recursive/global dependency closure. Partition242=38+1+4+199,83 modules/1466 declarations and167-page paper remain unchanged; both global gates remain not_met. F20 performs metadata normalization only, with no additional source research or scientific execution. Raw arrays, numerical reproduction/precision, OP1-OP4 and global dedup remain unresolved.

All1438 previous exports,82 mathematical sources and the167-page manuscript/PDF remain unchanged. No binary64 refinement, trained reachability, optimizer recovery, controller adoption, empirical efficacy or external novelty is asserted. All F13–F17 immutable evidence and charges are preserved, including F13 unknown exit/reap and1769.512128876002seconds. The full new1800seconds is conservatively charged including900fresh and120finalization reservations; no old allowance or second fresh is reused.

## Evidence and reproducibility

The toolchain is the official Lean **4.34.1** macOS ARM64 release. Its binary reports commit `5045d0056413266e57c625dcd7c365b10e377c52`. Mathlib is pinned to `d13f23b723b8a846827a245b89c10fc7d3f11612`, the matching v4.34.1 release; all eight transitive packages are pinned in `../lean/lake-manifest.json`. `toolchain_provenance.json` records the actual checked-out commits and absence of tracked source modifications. This uses official prebuilt binaries and official mathlib cache artifacts; it is not a bootstrap from an independently verified compiler.

The archived Lean binary distribution has SHA256
`65f22a4f047738ec742667b3247e836a86ebf06eabc12655c3dee00637e37866`, matching the digest in the saved official release metadata. A hash match binds the bytes to the published metadata; it does not remove trust in GitHub, the release process, the compiler, the operating system or hardware.

Primary provenance:

- [Official Lean release](https://github.com/leanprover/lean4/releases/tag/v4.34.1)
- [Matching mathlib release](https://github.com/leanprover-community/mathlib4/releases/tag/v4.34.1)
- [Lean documentation on validating proofs](https://lean-lang.org/doc/reference/latest/ValidatingProofs/)
- [Lean documentation on axioms](https://lean-lang.org/doc/reference/latest/Axioms/)
- [Legacy lean4checker repository](https://github.com/leanprover/lean4checker), whose functionality is now shipped with Lean.

The release selection was checked against the official stable releases on 2026-10-11. The Lean security-advisory page reported no published advisories; the attempted mathlib advisory-page retrieval failed. This is not a vulnerability scan or a claim that either project is defect-free.

## What is checked

`../scripts/build_verify.py --module-manifest <frozen-scope.json>` uses the exact reviewed module and declaration set in that hash-bound manifest, rejecting source changes or missing project dependencies. Work-in-progress files elsewhere in `lean/Project` are excluded explicitly. The optional `--clean` removes only this project's generated build artifacts before rebuilding the selected scope; without it, the command receipts say `incremental`. Both modes retain the pinned dependency caches. The build uses `lake --wfail`, explicit imports and `autoImplicit=false` in every mathematical source file. The script schedules one project module build at a time and sets `LEAN_NUM_THREADS=2`, `OMP_NUM_THREADS=1` and `OPENBLAS_NUM_THREADS=1`; it does not claim an OS-enforced CPU quota. The command log records real exit codes; a file existing is not evidence of success.

For every named public `theorem` or `lemma`, the generated `AxiomAudit.lean` runs `#check` and `#print axioms`. `verified_declarations.json` records the actual elaborated type, source hash, source location, and transitive axiom list. Only `propext`, `Classical.choice` and `Quot.sound` are accepted. These are ordinary foundations of Lean's classical mathematics, not project-specific mathematical assumptions. No custom axiom, `sorryAx`, native-evaluation axiom, or unreported oracle is accepted. Definitions and private elaborator-generated lemmas are included transitively through the imported environment and public theorem axiom checks, rather than counted as extra completed source claims.

`lean_direct_dependencies.json` is extracted from the actual stored declaration types and proof terms. This is different from the source-claim dependency graph, which is a mathematical mapping maintained in the registry. Both are useful, but one cannot substitute for the other.

`../scripts/replay_kernel.py` historically invokes `lake env leanchecker --fresh VerifyAll`. Exact historical receipts remain in the referenced checkpoints; the current `kernel_replay.json` is the accepted composition described above, not a single execution receipt. A successful receipt means the target's entire imported constant environment was replayed into a fresh environment by the shipped Lean kernel. The tool's own source explicitly calls this an environment-hacking detector, not an external verifier. This checks more than merely loading a cached project `.olean`, but uses the **same kernel implementation**. No separately implemented proof checker has been run. Do not describe this as independent-kernel verification.

## Native evaluation is excluded from the deliverable

The isolated file `NativeTrustProbe.lean` demonstrates the difference on this exact Lean release. In `../logs/native_trust_probe.log`, `decide +native` introduces `nativeProbe._native.decide.ax_1_1`; `decide +kernel` introduces no axiom. The diagnostic is deliberately outside `lean/Project`, is not imported by `VerifyAll`, and contributes nothing to the mathematical deliverable. The partition counts use `decide +kernel`. The technical directory contains this intentionally disallowed probe solely to make the trust-boundary test inspectable.

## Statement fidelity and non-vacuity

Kernel acceptance proves the elaborated proposition; it does not prove that the proposition expresses the intended source theorem. `../proof_notes/root_mapping.json`, `../proof_notes/structural_mapping.json`, `../proof_notes/round4_mapping.json` and `../audit/declaration_fidelity_reviews.json` bind declarations to source claims, exact hashes, and scoped statements. The independent reviewer was a separate agent in the same system, not an external human certification authority. Its review is invalidated when a Lean source hash changes.

The review checks quantifiers, signs, strict endpoints, domains, total division and logarithm conventions, positive denominators, finite-type nonemptiness, model identification, and whether a desired conclusion was inserted as an assumption. Source-level results are promoted only when all parts and the source-to-model correspondence are covered. A scalar identity, a finite special case, or a theorem conditional on an unproved modeling bridge remains a component of its parent claim.

Examples of substantive boundaries:

- The scalar logarithmic moment lemma covers its full original domain, including the continuous zero convention. It does not prove the source-mass hierarchy theorem that uses it.
- Four-state partition encodings have completeness and uniqueness proofs and kernel-reduced counts. This does not prove the saved Python enumerator equivalent, nor certify the pilot risk calculation.
- Retained-moment reconstruction bounds and feasible witnesses do not supply finite LP strong duality, arbitrary-estimator minimax equivalence, or the general existence of a separating vector.
- The finite Adam recurrences and coordinate-radius bounds do not verify NumPy arithmetic or the original initialized-state 42-step nonlinear witness. Mathematical enclosure validity does not imply a useful interval width.
- The paired-secant bound requires a curvature bound over the entire stated interval. A measured prefix estimate need not satisfy that premise.
- Some full finite-hierarchy and rare-source results are now proved, but their nearby historical proof routes are distinct obligations. Stopped likelihood, adaptive concentration, probability-space conditional expectation, nonlinear-state reachability, and empirical program correspondence remain separately listed.
- Orthogonal newborn-block O2 covers the actual Hessian norm and Taylor remainder with fixed old logits and fixed output directions. B1 and B2 were accepted in F06; B3 is now accepted through the exact composition above. O3's complete initialized finite-step witness is now covered by F10's exact reviewed composition; DG1–DG3 are complete; DG4 is a closed non-independent algebraic component with zero additional original-completion credit.

## Corrections and empirical scope

The universal intermediate inequality `(2a+b)^2 <= 4a^2+2b^2` is false at `a=b=1`; `Project.Errata.external_square_bound_false` supplies a kernel-checkable counterexample. The corrected universal bound `6a^2+3b^2` is proved. This does **not** refute the theorem of the external paper containing that intermediate line. Historical bounded-loss amplitude versus fixed normalization, parameter allocation versus nonzero coefficients, and the stopped-KL statement variants are preserved in the source registry rather than silently rewritten.

The unified paper is a conventional mathematical research manuscript. Its full proofs and empirical results are not a claim of full machine verification. It contains no formalization-workflow exposition. Paper-source mappings belong in `../paper_support/mappings.json`, outside the manuscript. The original experimental records were read; no experiment was rerun, no tuning/test exposure was reset, and no new confirmatory sample was generated by this task. Historical statistical status remains historical.

All outputs and installed task-local dependencies are under `formal_verification_20261011/`. Concurrent research chats may create or change their own source files. Snapshot deltas record those observed input changes; they are not evidence that this task edited historical files. Results apply to the recorded hashes and do not automatically cover later revisions.

## Retained source bytes

`../audit/frozen_source_manifest.json` records byte copies of 179 relevant UTF-8 source files (2,376,252 bytes), taken from the union of source-claim occurrences and paper inputs. All current files match at least one previously recorded hash. One earlier version of the active Round 3 `FORMALIZATION_INTERFACE.md` could not be recovered as a full file; its old hash is retained with an explicit unavailable status. It is not replaced with the newer bytes. Preserved statement excerpts and the independently reviewed current version support only their stated claim scope, not verification of the entire unavailable old interface.

F20 metadata evidence: `round4/semantic_F20/`; separate600 commandsecond allowance charged conservatively, including120 closure. Historical F18 resource figures above remain historical. F13-F19 charges, failures and rejected F19 message are preserved. No old allowance is reused.
