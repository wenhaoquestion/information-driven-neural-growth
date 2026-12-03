# Checked-operation source inventory delta

Status: **independently source/scalar reviewed, kernel pending**. These entries bind the cost functions and repaired call map in the local snapshot/delta manifests. They do not certify numerical runtime behavior, hardware work, scientific success, wall time, retention or failure recovery. The original R04-E02-THEORY-C1/C2/C3 and R1 refinements remain preserved at their original versions.

## R04-E03-COST-T01-C1 — checked common and structural expressions

At d36/c6/N3102/G662/V671, batch128, constant schedule, 120 epochs and period5, assume the stated arithmetic/scan/copy/metadata proxies cover the mapped operations. Summing the 24 full batches and one 30-row batch with one entry preamble gives E(h)=963036h+800192. The common fixed fit is

`S(h)=I(h)+120(E(h)+15575)+25Q(h)+O(h)=117230393h+102138551`,

with I(h)=872h+346412, Q(h)=64014h+149926, O(h)=64851h+151949. Structural proposal is `289030h+1885520+26k²+84k`; one-unit removal cost is `2450h−264`. Proof obligations are substitution and finite-sum partition under the actual scan/call map, not replacement of floating reductions or a proof of the macro conventions themselves. The independent scalar checker verifies the stated widths and relevant k values.

The earlier conditional tail invariant may be instantiated with the new monotone functions only when reservation, successful charge and extra-ledger increment use the same widths. The initial snapshot did not meet that premise; the bound engine delta repairs it. This is a reuse condition for the prior invariant, not a new unconditional safety theorem.

## R04-E03-COST-T01-C2 — complete cohort envelopes

Assume the exact frozen schedules and branch limits, q=1 screening, widths at most48, candidate initial8 and at most three grow4 events, successful per-call charges bounded by the checked functions, complete mandatory epochs/checkpoints/output, full cache-plus-fallback reservation, no retries/extra fits, and conservative handling of incomplete calls. Candidate and matched scratch widths are then at most20. A screened block is bounded by

`10E(48)+5copy_bound(48)+Pg(48,5)+Rc(48,48)+Rf(48,48)+6L(48)+Fs([48,48])+Ss(4)+T(48)`.

This is 1,242,166,913, and I(8)+120U+24 blocks+25Q(48)+O(48) is 29,898,058,047. With the prospective candidate cap floor(115 S(16)/100)=2,274,498,564 and scratch S(20)=2,446,746,411, four of each are bounded by 138,477,212,088.

For h>=2, one shared continuation and all h deletions, two common streams, the fixed immediate/recovered CE endpoints and bookkeeping give

`Utility(h)=2054384h²+1832495h+1778845`.

All coefficients are positive, so for h<=20, Utility(h)<=860,182,345; eight models are bounded by 6,881,458,760. This counts one continuation clone; the journal-loaded selected state is not another numerical clone. An implementation adding one must change the hypothesis and count. Proof obligations are branch cardinalities, polynomial expansion and monotonicity; they do not show any unit is useful or any empirical cohort passes.

## Versioned reuse of the selected-width condition

The prior selected-width inequality can be reinstantiated using the new S and O. For integer completed pre-output work T and permitted positive integer h, S(h)>0 and

`(T+O(h))/S(h)<=115/100`

iff

`h >= ceil((100T−11730738465)/13475010095)`.

This is coefficient substitution into R04-E02-THEORY-C3, not a fresh scientific theorem. It is per fixed scalar path, not a replacement for the declared cohort ratio-of-means protocol or checkpoint-selection policy. Keeping 1.15 times S(16) as an operational cap does not imply the inequality at returned h<16. The regenerated hypothetical examples preserve that negative conclusion; supplied acceptance flags and 1,600 checkpoint options imply no frequencies or quality statement.

Do not mark any inventory entry formally complete on the basis of this review. Freeze any final source revision before formal intake; full-project semantic coverage remains open.
