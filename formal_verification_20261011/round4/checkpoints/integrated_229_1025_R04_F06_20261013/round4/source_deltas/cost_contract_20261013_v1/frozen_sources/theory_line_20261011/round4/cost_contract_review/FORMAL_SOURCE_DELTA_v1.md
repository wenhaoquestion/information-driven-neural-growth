# R04-E02 review: deterministic source-obligation delta

This inventory supports the existing full-source assurance mandate. It records the arithmetic/reservation derivations inspected in `COST_REVIEW.md`, including one derived selected-width inequality. All entries are **paper/scalar reviewed, kernel pending**. The formal owner should reuse prior R04-T02-A1/A4/A5 where faithful and preserve new hypotheses. It is not necessary to prove future empirical quality, but source mathematical statements must not disappear from the inventory because the design needs revision.

## R04-E02-THEORY-C1 — cost-polynomial expansion and finite path partition

At the stated integer dimensions, batch count and declared scan/copy conventions, the primitive definitions in frozen `contract.py` expand to the polynomials listed in `COST_REVIEW.md` §2. In particular S(h)=I(h)+120(E(h)+U)+25Q(h)+O(h)=106920911h+48708577; Pg(h,k)=282650h+1521196+24k²+72k; and X counts two challenger epochs in addition to the mandatory continuation epochs. The path formula uses pre-contest width for those two continuation epochs and accepted width only afterward. Proof obligations are algebraic substitution and disjoint finite-sum partition under that declared operation map. They are not a claim about exact hardware FLOPs, absent numerical wrappers, finite-check implementation or empirical same-width quality. The preserved failed checker expansion was a reviewer arithmetic error, corrected without modifying the experiment source.

## R04-E02-THEORY-C2 — conditional reservation invariant

Assume all stated scalar charges are nonnegative and cover every charged operation, width-dependent charges are monotone on valid widths, the current ledger is correctly accounted, and future events execute only after successful new reservations. For an event ending at q, current/challenger widths h,h′, let w=max(h,h′) and H=max(w, all prior checkpoint widths). The reservation in CONTRACT_v1 §5 covers the present contest and checkpoint, a continuation-only tail at w, all future detector checks, and final restoration/development at H. Either branch and every checkpoint on that continuation tail are bounded termwise. Paying mandatory terms preserves the invariant; skipping leaves a covered continuation tail; admitting a later edit requires replacing the remaining tail by a fresh admissible reservation. The initialization check supplies the base case. The separate extra ledger includes the current detector exactly once plus X and future checks.

This is a conditional scalar/proxy proof. It does not prove an as-yet-unimplemented durable adapter, a crash recovery protocol, termination within wall-clock time, future edit admissibility, identical numerical failure traces, or W/S(selected width)≤1.15. At q=120 the retained output reserve O(H) is still required, including when an earlier larger checkpoint may be selected.

## R04-E02-THEORY-C3 — integer selected-width condition

Let T denote integer completed work before selected output; O(h)=62805h+61412 and S(h)=106920911h+48708577. For integer h in the permitted selected-width set, S(h)>0 and

`(T+O(h))/S(h) ≤ 115/100`

iff

`h ≥ ceil((100(T+61412)−115·48708577)/(115·106920911−100·62805))`.

The denominator is positive. Proof: multiply by positive100S(h), collect h terms, divide by the positive coefficient, then use the integer ceiling characterization, including a possibly negative numerator. This applies to one fixed scalar path. It does not replace the protocol's ratio of cohort means or permit selecting a larger checkpoint to pass. The source derivation and exhaustive finite scenario check are in COST_REVIEW §5 and independent_attempt_002.json.

## R1 numerical-fidelity disposition

`PAIRED_SELECTION_PROBE.json` is an executed two-scalar finite-arithmetic counterexample to treating mean(c−q) and mean(c)−mean(q) as interchangeable for strict decisions. It is not a real-arithmetic refutation, a 662-row dataset reproduction, a statistical claim, or a Lean proof. Preserve it as a source-interface correction record. Corrected versions must keep the paired gain/SE and individual score means separate. The original formulas are equal over exact reals; that fact alone does not establish the claimed floating implementation fidelity.

Source hashes and exact reviewed versions are bound by this review's manifest and the original 30-file package manifest. These obligations and their unresolved status belong outside the conventional manuscript's verification-free presentation. No source record is declared formally closed by this handoff.
