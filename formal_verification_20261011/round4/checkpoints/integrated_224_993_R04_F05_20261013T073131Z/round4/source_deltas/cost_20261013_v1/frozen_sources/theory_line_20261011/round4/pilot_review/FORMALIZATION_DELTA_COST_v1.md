# R04-T02 deterministic accounting source inventory

These five entries expose the elementary derivations introduced by this review for the existing full-source verification mandate. They are not new learning theorems. Paper/arithmetic review does not mean Lean verification; each entry is **kernel pending** until the formal owner records a faithful mapping or proof. Reuse existing algebraic lemmas where available. Keep this inventory outside the conventional research manuscript.

## R04-T02-A1: affine cost comparison and crossover

For real coefficients, define C_A(M)=H_A+M c_A and C_B(M)=H_B+M c_B. Then C_A−C_B=(H_A−H_B)+M(c_A−c_B). If c_B>c_A, C_A<C_B iff M>(H_A−H_B)/(c_B−c_A). For natural M, the first strictly cheaper admissible M is the first integer strictly above that ratio, respecting any separately imposed M≥0 or M≥1 domain. If c_A=c_B, comparison depends only on H_A−H_B; if c_A>c_B, A cannot remain cheaper for arbitrarily large M. With nonnegative M, H_A<H_B and c_A≤c_B imply C_A<C_B.

Proof: subtract definitions; divide by the positive denominator in the second statement; compare the constant or increasing affine difference in the remaining cases. Saved rational substitutions give supplied-scratch boundary 28 and grid boundary 45. The auxiliary conditional incremental boundaries 20 and 39 in COST_CROSSOVER_REVIEW.md are arithmetic under their expressly unequal/sunk cost assumptions, not accepted standalone advantages. Fixed observed coefficients and their future applicability are premises, not conclusions.

## R04-T02-A2: conservative and incremental reconciliation

Let M≥0, S≥0 and H_S>0. Define C_D=H_D+MD, C_C=H_D+H_S+M(D+S), C_I=H_N+MS, with H_S=H_N+H_B. Then C_C−C_D=H_S+MS>0 and C_I+(H_D+MD+H_B)=C_C. For M>0 the first difference divided by M equals H_S/M+S; its limit as M→∞ is S. The strictly positive limiting claim additionally requires S>0.

Proof: ring expansion/subtraction, nonnegative product, and the constant-over-M limit. The first identity requires paying a complete dynamic discovery fit for each delivered scratch fit. It is not an impossibility result for different architecture reuse policies.

## R04-T02-A3: observed paired ratio robustness

For a nonempty finite index set, suppose S_i>0, D_i>ρ S_i, w_i≥0, and ∑w_i>0. Then ∑w_iD_i>ρ∑w_iS_i, and its denominator ∑w_iS_i is positive. Thus the ratio of weighted sums exceeds ρ.

Proof: some weight is strictly positive; all w_i(D_i−ρ S_i)≥0 and that term is strictly positive, so their sum is positive. This is finite algebra for the eight existing pairs. It neither changes the frozen equal weights nor implies any unseen-seed property.

## R04-T02-A4: ledger partition and required savings

For real nonnegative ledger components B,U,O and reference S>0, define D=B+U+O and T=ρS with ρ>0. A revision retaining B, removing r_U from U and r_O from O, and adding nonnegative new charges N has cost C=B+(U−r_U)+(O−r_O)+N, under 0≤r_U≤U and 0≤r_O≤O. Then C≤T iff r_U+r_O−N≥D−T. With r_U=U and r_O=N=0, C=B+O; it fails if B+O>T. If all O is removed, N=0 and U>0, passing requires r_U/U≥(D−T−O)/U. A negative lower bound is vacuous. If all U is removed, further nonfit saving must be at least B+O−T+N. The remaining search/overhead allowance above B is T−B.

Proof: substitute and rearrange; divide only by explicitly positive denominators. The measured partition B=1,754,132,229, U=1,821,195,607.5, O=681,315,395.375 comes from source-ledger extraction, not a theorem about all controllers. “Unadopted” refers to the saved final branch choice and includes midpoint rejects only for their actually executed first epoch. No duplicate charge is removed twice.

## R04-T02-A5: restricted free-trigger accounting obstruction

For a fixed finite recorded event trace with nonnegative, disjoint cost entries, let K be exactly the entries waived at recorded continuation-winning contests, and R the sum of every retained entry. Thus D=K+R. Restrict the candidate family to preserving those retained entries and all edit-winning contest implementations, removing at most K, and adding nonnegative new costs N. Every family member has C≥R+N≥R. If R>ρS, none meets C≤ρS. Any broader proposed revision that achieves the ceiling must remove at least R−ρS+N additional retained cost, even when all K is waived.

Proof: sum entrywise nonnegative retained/remaining waived costs, then rearrange the target inequality. The observed substitution R=2,189,376,784.125, ρS=2,154,804,444.825 gives gap 34,572,339.300. The oracle knows future recorded winners for free; no implementation or accuracy/trajectory preservation has been demonstrated. Changed traces, cheaper edit contests, omitted mandatory charges or new negative costs violate the stated family assumptions. Five seeds individually pass the cost ceiling and three fail; only the aggregate mean substitution supports this reported obstruction.

## Evidence boundary

Source derivations: COST_CROSSOVER_REVIEW.md §§3–5 and MECHANISM_NEXT_QUESTION.md; exact arithmetic and input hashes: cost_crossover_calculations.json and mechanism_ledger_audit.json. Root synthesis: EVIDENCE_REVIEW_v1.md. Finite-seed CE/accuracy intervals, confidence coverage, empirical model quality, source-to-ledger fidelity, and every-neuron utility are separate evidence/assumption questions, not proved by these identities. Source fidelity and arithmetic were reviewed; the current paper has no new global convergence, causal deletion, statistical coverage or optimal-discovery theorem.
