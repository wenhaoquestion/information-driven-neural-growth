# Source-bound mathematical interface for later formal intake

This is an explicit conditional proposition package, not a proof-kernel result or an addition to the canonical research registry. Source identifiers are the original E05v1 identities in `../INTAKE.json`; the expressions are in `derive_bounds.py` and the code-to-expression map is in `SOURCE_BINDINGS.md`.

## Domain

Let W be a successful, fresh-root execution of the frozen three-arm tiny synthetic engine, with generator/model seeds 91/17, dimensions n=g=v=2,d=5,c=6,batch128, full fitting horizon120, complete selected-unit immediate/recovered utilities, and no caller-injected payloads. Candidate/scratch width is bounded by20, screened by48. Operational admission and selection outcomes are arbitrary legal outcomes. Impose the finite metadata/config/counter/plan premises of `METADATA_AND_PREMISES.md`. Assume ordinary successful content-addressed object identity checks; no hash-collision behavior or corrupt/replaced evidence is treated as successful execution.

## Proposed lemmas

1. **State schema.** Each reachable complete state has18 typed arrays,25 tagged nodes, and raw bytes B(h)=400h+192. All state-width-dependent expressions are monotone for the stated integer ranges.
2. **Call-tree coverage.** The source control flow yields at most1579 calls and6 stages. Summing the recursive before/output trees gives at most12132 complete-state occurrences. Cloned aliases count once at each occurrence. Progress changes an intent, not a state snapshot.
3. **Typed scalar closure.** `rank_cached` may return a native float or a NumPy float64 tolerance. The latter has dtype `<f8`, empty shape,8 bytes, and tagged-reference node length130. It occurs at most once in each of24 ranking returns and once in each associated terminal event record. No assumption that different ranking tolerances have equal bytes is permitted. Numeric scalar casts elsewhere require the exact-source review recorded in `NUMERICAL_SCHEMA_REVIEW.md`.
4. **Reference bound.** Including those scalar occurrences gives auxiliary typed references <=764 and total references <=18*12132+764=219140. The maximum reachable single-snapshot reference count remains163; the screened fit terminal has at most43 references, of which25 are auxiliary.
5. **Distinct-content bound.** A training update can introduce at most16 changed group arrays; a grow/remove can introduce at most14 changed arrays. Source-exact clones of existing content introduce no object solely from allocation. Together with initial states, proposals, norms, rank baselines/tolerances, retained losses and the two possible permutations, distinct typed objects <=11579 and raw pack bytes <=9336208.
6. **Encoding and retained-file bound.** Apply the exact serializer recurrences to the source trees, then the ordinary-JSON allowances to the source record schemas. The resulting constants are in `BOUNDS_v2.json`. The ledger counts snapshots, pack, admission log and ordinary files once each. Pool object equality does not deduplicate reference metadata.
7. **Atomic peak.** If a current file of a bytes is replaced by b bytes while retained R includes the old target, transient bytes are R+b and final bytes R+b-a. For this successful monotone history, final retained bound plus maximum old rewritten target plus8192 covers atomic coexistence and conservative admission prechecks. This does not quantify RAM, allocation blocks, failed temporaries, or multiple attempts.

The call-tree/ref/object assertions concern a finite engineered validation fixture. They establish no training result, scaling law, real-data performance, scientific acceptance, or full coverage of the research pipeline. Formalization would need both these integer lemmas and a justified refinement from Python/NumPy source behavior to the abstract state machine. Proving only the arithmetic constants would leave the source-schema obligation open.

## Explicit non-theorems

- 8192 default objects are not proved sufficient. A conservative upper bound larger than8192 is not a lower bound on actual usage and does not prove exhaustion.
- 12288 objects and256MiB journal are sufficient **capacity targets under this interface**, not an execution/resource authorization. Future sources must satisfy the interface independently.
- No successful-root theorem bounds arbitrary exception text, failed evidence retention, repeated recovery roots, external supervision, or all I/O reads. A wrapper reserve is not a proved failure bound.
- The four-seed6313-call envelope is retained as a conditional call formula only; the one-seed byte/counter contract is not automatically a four-seed contract.

Both global acceptance gates remain not_met and the32 accepted original proofs are unchanged. No formal source, canonical registry or proof compiler was touched.
