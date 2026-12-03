# P09-M14-LOG-DEPLETION — completed: specified subclass order closed

Local date: 2026-10-25. Plan CONTINUE28, resume authority RESUME10.
Only round14_log_depletion is written.

## Completed mathematical result

For exactly the specified subclass,

    tau2345 <= 64 T [1+L/log(e+L)]^(1/3).

The source must have the actual matching interval 2/3 witness,
C4(P3)<=2tU4, and rho23<=tU5 with x2<=1/2<=x3, where t=2T.
Both permitted two-cell parents are covered. Output may change every
layer and is allowed to be noncontiguous and at most capacity.

Combining this new upper theorem with the accepted M13 lower family
closes this subclass's worst order as Theta((L/log L)^(1/3)).
No universal upper bound for all six-state sources is asserted.

The new seed-beyond step is a simultaneous 4->5 relabeling:

    tau <= max{2t(1+z4/z5), rho45/U5}.

When rho45<=rtU5/2 but tau>rt, it forces z4/z5>r/2-1.
Together with expensive matching edges it completes the three-step
minority-mass cascade. An entropy comparison anchored at 56 gives
R3456/(tU5)>(r/2-2)^3 without requiring 45 itself to be expensive.
The verified 23 mass-entropy budget gives logarithmic depletion on the
right side. Consequently

    tau>rt and r>=16 imply L+1>=r^3 log r/2048.

Finite inversion yields the displayed constant 64. All three successful
chain alternatives have their four actual U_k ratios stated separately.

## Deliverables and checking

- THEORY.md: combined finite theorem, constructions, entropy proof,
  inversion, exact subclass scope and accepted lower-bound interface.
- RESULT_ZH.md: Chinese result.
- seed_check.md: bounded independent verification of the supplied seed.
- entropy_bridge.md, same_parent_bridge.md, crossed_parent_bridge.md:
  independent new-bridge derivations, both parent cases, exact/at-most
  constructions and all four ratios.
- FAILED_ROUTES.md and protocol.md: limitations, rejected implications
  and resource record.
- final_check.md: final bounded independent main-proof review, passed.

The new middle-ratio bridge was found independently in parallel and
cross-checked. The unified 56-anchor proof and the finite constant 64
passed the final bounded independent review without a mathematical
blocker.

Final controls at 2026-10-26T00:12:59Z (local date October 25):
all three live STOP paths absent; current plan CONTINUE28; RESUME10
current; M14 the sole active task. The initial transient empty task list
had resolved. All ten required main/check deliverables were nonempty,
all local Markdown links resolved, and no unexpected control characters
were found. Before this final update there were 13 files / 75,609 bytes
in the directory. These were filesystem/document checks, not numerical
research runs.

## Resources and preserved obligations

Numerical/training runs: 0. Numerical runtime: 0 seconds.
No scan or numerical diagnostic was launched; TRAINING.lock unnecessary.
No installation, payment, upload, new/contacted user chat, old-proof
rerun, M13-family retuning, other-line work or coordinator-control change.
All historical costs and accepted results remain unchanged.

Claims retain original masses and true Shannon TOTAL risk denominators.
No external originality or neural-network benefit is certified, and
older final mathematical and actual quality/scale/total-cost obligations
remain in force.

## One next question

Can the affordable-middle condition C4(P3)<=2tU4 be removed while
retaining the matching 2/3 witness and inexpensive cross-half pair 23?
The costly-middle case is the only proposed next task; none was started.
