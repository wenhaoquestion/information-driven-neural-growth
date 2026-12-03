# P09-M11-POLYNOMIAL-SEPARATION — completed

Date: 2026-10-25. Dispatch scope:
CONTINUE25_POLYNOMIAL_SEPARATION_ZH.md, RESUME10. Initial live STOP checks
passed, the current plan matched, and M11 was active. Only this
round11_polynomial_separation directory was written.

## Completed result

For the general fixed-six-state M9 total-risk model,

    G6(gamma) >= c [log(1/gamma)]^(1/4)

for every sufficiently small gamma and a fixed c>0. The initial family
L=2b^4, w=e^-L succeeded without parameter modification. It has actual
minimum mass gamma=w, six distinct interior posteriors, and

    tau23 = tau45 = 1,
    1 <= T <= 2+o(1),
    tau2345 = Theta(b),
    b = [log(1/gamma)/2]^(1/4).

The new true flat benchmarks are U2~2wb³, U3~4wb, U4~wb,
U5~(2+2log2)w. Their unique optimal partitions for large b are,
respectively, 12|3456, 12|34|56, 1|23|45|6, and 1|23|4|5|6.
The retained-23 three-cell risk is now V3(23)~wb², minimized by
1|234|56. The lower bound covers all noncontiguous at-most full chains.
The explicit full upper chain has actual ratios
1,1,2+o(1),(1+o(1))b/(2+2log2).

A convenient nonoptimized uniform bound is tau2345>=b/16; since
T<=3 eventually, one may take c=1/(48*2^(1/4)). No leading constant
optimization or exact full-price coefficient is claimed.

This is a family-specific matching order and a global lower bound. The
worst G6 exponent remains between 1/4 and the accepted M8 upper exponent
1/2. No shared-optimal-ancestor condition from M10 is imposed or claimed.

## Deliverables and checking

- THEORY.md: complete main proof, including all new pair/cell scales,
  unrestricted flat denominators, adjacent witnesses, full-chain lower
  and matching-order upper, and the fixed-gamma mapping.
- RESULT_ZH.md: Chinese result and its precise limits.
- pair_upper.md: independent source/pair/fine-flat and upper-chain check.
- flat_coarse.md: independent noncontiguous U2/U3 proofs.
- chain_lower.md: independent retained-23 seven-bipartition and uniform
  unrestricted full-chain lower proof.
- final_check.md: bounded final review of the main theorem and quantifiers.
- FAILED_ROUTES.md: invalid old-scale carryovers and nonclaims.
- protocol.md: frozen scope, candidate, and resource rules.

The three independent analytical subtasks found no structural blocker.
The root checked the new 16 coefficient, the full fifteen-pair table,
four coarse membership cases, seven retained-pair cases, and the four
actual ratios of the proposed complete chain. Old certificates were not
rerun as new evidence.

Final bounded review passed with no mathematical blocker. A missing
LaTeX backslash in equation (12) was corrected and checked in the saved
main proof. At 2026-10-25T22:56:12Z the three live STOP files were absent,
THREADS.current_plan was CONTINUE25_POLYNOMIAL_SEPARATION_ZH.md, RESUME10
remained the current resume authority, and M11 was the sole active task.
All nine required deliverables were present and nonempty; local Markdown
links resolved and no unexpected control characters were found. Before
this final status addition the directory contained 11 files / 72,310
bytes, comfortably below the artifact cap. These were filesystem and
document checks, not numerical research runs.

## Resource and scope accounting

Numerical/training runs: 0. Numerical runtime: 0 seconds.
No numerical scan or process was launched and no TRAINING.lock was
needed. No installation, payment, upload, new/contacted user chat,
coordinator-control modification, or other-line work. M1--M10 and
their historical costs remain unchanged. The unused fallback was not run.

All statements retain six original atoms, original masses, distinct
interior binary means, Shannon TOTAL risk including H0, actual flat
denominators, and arbitrary noncontiguous deterministic at-most full
hierarchies. Absolute risks tend to zero. Internal checks do not certify
external originality, neural-network training/compute advantages, or
completion of older project-wide final mathematical and actual
quality/scale/total-cost obligations.

## Exactly one follow-up question

Does G6(gamma) admit a universal O([log(1/gamma)]^(1/4)) upper bound,
or can another structure yield a larger exponent? This keeps the same
model and addresses the remaining rate gap. No later batch was started.
