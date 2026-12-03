# Exact-real source interface

Task R04-T-CENTERED-UTILITY01. All source is read as text; none is imported or executed. SOURCE_PINS.json binds original paths and immutable local snapshots. `dg_*` files are the accepted deletion-gauge source and `e07_*` files are the later adapter_witness_bridge_v1 source. This is an interface theorem over real counterparts of the source arrays, not a validated executable float64 checkpoint.

| Obligation | Source snapshot and lines | Binding and limit |
|---|---|---|
| Complete state geometry, values, clocks, identities | dg_numerics.py and e07_numerics.py 76–110 | All four p/M/Q/age blocks have the required shapes; Q nonnegative, finite values, ages≤step, unique nonnegative IDs, next_id exceeds them. Real counterparts replace float64 dtype, not metadata values. |
| tanh hidden activation and affine logits | both numerics 282–287 | W=0 and b=atanh(a) give a for every finite real x. No fixed-seed initialization claim. |
| CE and probabilities | both numerics 290–320 | Softmax, stable CE, and mean CE have the real formulas in CU1. Stable float64 operations may round differently. |
| Physical unit removal | both numerics 242–272 | Slice W,b,V in every p/M/Q/age group and slice ids/born. Preserve output biases and their optimizer arrays, step and next_id. Width 8→7. |
| Eligibility and selector | dg_engine.py 189–224; e07_engine.py 199–234 | At event 8, born0 is older than probation2; h8>4. Norm selection is conditional on full admission. Frozen selector still uses raw squared row norms. This task does not modify it. |
| Instantaneous endpoint and sign | dg_engine.py 470–488; e07_engine.py 484–502 | Evaluate deleted selected state before refit; immediate_delta=deleted CE−selected CE. Recovery uses deleted refit minus full continuation, a different endpoint. |
| Frozen geometry and thresholds | e07_engine.py 16–19 | initial width8, min4, max48, probation2, deletion tolerance .002; no changes. |

`checks/SOURCE_FUNCTION_COMPARISON.json` records a stdlib AST comparison. validate_state, physical remove, _hidden_logits, _forward, _stable_ce, gate, norms, and candidate_event are AST-identical between the two snapshots (line offsets excluded). shared_metrics differs by explicitly returning the per-row correctness mask; the underlying CE expression is unchanged. E07 _utility_model adds journal request metadata for partition/row order; direct inspection confirms the same immediate and recovered subtraction semantics. The comparison makes no assertion about unexamined code, latest future repairs, the entire engine's equivalence, journal execution, or cached-CE floating tolerance.

CU2 supplies M=Q=age=0 for each of W,b,V,c, step0, IDs0…7, born0 and next_id8. These satisfy the listed state invariants. Event8 is the supplied eligibility clock, not evidence of a completed training schedule. In particular, an initialized-seed state has its own W/b/V convention; no atanh bias is asserted to arise there or be exactly representable in binary64.

All units have nonzero class-centered contributions, despite constant input dependence from W=0. This is the intended active-unit condition: it excludes zero-contribution padding, not constant features. Mathematical labels all0 define the counterexample; no experimental evaluation payload is opened. The conclusion applies to immediate physical deletion with surviving parameters fixed. No optimizer trajectory, recovered ranking, controller adoption, useful-unit count, numerical witness equivalence, or formal coverage credit follows.

## Claim handoff

CU1 is an exact CE identity; CU2 is a complete explicit two-state counterexample; CU3 is its deterministic-observation corollary; CU4 is an elementary deterministic envelope. These are related source claims, not four independent originality or canonical formal-coverage credits. Formalization is pending and outside this task. The coordinator owns any later source register or acceptance update.
