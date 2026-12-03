# Fixed-amplitude additive-risk pilot · 2026-10-07

Read `PILOT_RESULT_ZH.md` or `output/pdf/additive_pilot_result_zh.pdf` first. This is a bounded new research record, not a modification of earlier phases or approval to implement a neural network.

## Result and scope

Ten frozen existing witnesses were analyzed under outcome-wise loss oscillation exactly one on the full report domain. Three interior cases have certified additive conflict above 0.001; all seven endpoint cases have certified upper bounds below 0.001. Only preselected interior n=2048 received labels.

For that candidate, with known state masses and the public special loss, the procedure has size at most 5% over every posterior in [0,1]^4. Analytic pointwise power at the construction is at least 80% for one million labels. The one fixed-seed realization returned a 95% interval (decimal approximation) [0.0024967632816669787, 0.004042417685311304], rejecting the frozen null Δ≤0.0005. One realization is not a power estimate.

## Evidence map

| File/directory | Purpose |
|---|---|
| `PROTOCOL.json`, `qa/protocol_freeze.json` | Frozen candidates, budgets, decision rule, disclosed timing |
| `CORRECTIONS_FOR_PARENT_ZH.md` | Exact scale erratum and historical provenance correction |
| `theory/FIRST_PASS_THEORY.md`, `rational_certificates.json` | Strict finite population bounds |
| `theory/ideal_check/` | Independent ideal and local-oracle reviews |
| `theory/LOCAL_GRADIENT_SUPPORT.md` | Public full-domain loss enclosure and local widths |
| `computation/` | Independent 10-candidate quadrature and complete 15/39 enumerations; numerical diagnostics only |
| `statistics/DERIVATION.md` | Honest all-posterior confidence construction and pointwise power proof |
| `statistics/INTERIOR_2048_POWER_CERTIFICATE.json` | Exact power certificate and source bindings |
| `statistics/confirmation/` | Fixed public counts, inference, lock, runtime and completion receipt |
| `review/` | Independent mathematical, execution and report reviews |
| `historical_snapshot/`, `qa/HISTORICAL_INPUTS.json` | Byte-identical selected prior sources, never executed |
| `qa/FINAL_INTEGRITY.json` | Hash comparison of existing project and staging files |
| `qa/RELEASE_MANIFEST.json` | Release payload inventory with SHA-256 |

## Environment and execution status

Already installed Python 3.12.14, NumPy 2.3.5 and SciPy were used for numerical computations; exact routines use Python Fraction. Versions for each actual run are in their runtime JSON. No dependency was installed. The existing project virtualenv was used without changing it. Numerical thread environment variables were set to 1. No old scientific script was imported or run, no neural network trained, and no commit/push or external submission occurred.

Actual operations were: one ten-candidate 64-point quadrature pass with a single 128-point local precision recheck; deterministic rational certification/implementation checks; and one preselected aggregate-label confirmation. An independent computational repeat was not run. Root performed the only RNG execution after the independent gate. Every listed finite implementation check supplements rather than replaces the corresponding proof.

The numerical segment lasted approximately 0.6082 seconds at 68,894,720 peak bytes. The confirmation segment was 0.13644 seconds at 41,451,520 peak bytes; its clock excludes imports, prechecks and lock creation. These times are not total research labor, proof-review time or neural-network training cost.

## Safe deterministic replay from saved counts

Keep the entire `additive_pilot_work` directory structure. From its parent, an authorized reviewer can use an existing Python environment and choose a fresh output filename:

```sh
python3 -B additive_pilot_work/statistics/infer_confirmation.py \
  --counts additive_pilot_work/statistics/confirmation/COUNTS_PUBLIC.json \
  --output /tmp/additive_pilot_replay_UNIQUE.json
```

Compare only scientific fields (exact rational interval, decision, bounds); timestamps and runtime necessarily differ. This command was supplied for future replay and was not executed a second time during delivery. It has no RNG and reads no reference posterior. The selected loss implementation remains public and fixed. The inference program's output path overwrites a path if it exists, so use a new path.

**Do not delete the one-shot lock or rerun `confirm_once.py`.** The release includes the completed attempt. Repeated labels or seeds require a separate, explicitly authorized study. `computation/reproduce_once.py` is likewise a future optional replay entry, not an executed second experiment.

Exact proof scripts that write outputs should also be run only in a fresh copy by a reviewer; do not overwrite the frozen evidence. A clean source ZIP places the seven historical snapshots at the sibling locations used by the original comparison scripts, in addition to their provenance copies within this record.

## Remaining limits

Known masses, four observable states, high-degree custom losses and enumerable two-level partitions are essential to the current statement. There is no claim of uniform 80% power over all alternatives, unknown-mass coverage, standard-loss performance, successful training, generalization improvement, memory benefit, or novelty priority. The two other positive population candidates have no label confirmation here.

Main agents were requested as GPT-6-astra with ultra effort. Accepted configuration requests are not independent attestations of the underlying serving model; root's model cannot be independently verified from local artifacts.
