# Reproducing the controlled study

Use the original project layout. Issuance needs NumPy and the frozen R26 transformer. The separate fixture reference solver uses SciPy. Python and NumPy versions are in the model lock. The independent fixture receipt records the SciPy version.

```sh
ROUND=research/growth_coordination_20261120/round_27/prototype
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
.venv/bin/python -B "$ROUND/release.py" verify
```

The delivery verifier checks the shared model, complete registration, numerical receipts and full output manifest. To regenerate the deterministic study outputs into a fresh destination, run the issuer first and the assessor second. Both resolve the original R25 and R26 archives in place. The assessor opens the full four-stratum issue seal before joining generating probabilities, audit membership or measured labels.

```sh
OUTDIR=$(mktemp -d)
.venv/bin/python -B "$ROUND/study.py" issue 4 --output-dir "$OUTDIR"
.venv/bin/python -B "$ROUND/assess.py" 4 --output-dir "$OUTDIR"
```

The packaged clean replay does the same work from an isolated temporary project tree. It compares original source and archive hashes, all deterministic issue and oracle archives, both staged manifests, schedules, paired contrasts and registered score tables. Prior numerical arrays remain at the original paths and are linked in the temporary layout. Use a disposable checkout, or a copy of the small R27 directory with the pinned R25/R26 siblings available, for the command below. It writes a fresh timed receipt under that copy.

```sh
.venv/bin/python -B "$ROUND/replay.py" --workers 4
```

Every output archive can be recreated from the immutable registration and its historical input references. Numerical commitments are comparable byte for byte across worker counts. Timings and process memory belong to each execution. [Clean replay receipt](reproduction.json) · [Numerical package](shared_model.zip) · [Scope and axes](STUDY_API.md)

The three deterministic stress panels exercise nearly uniform and concentrated marginal benefits, including a case where the growth model points away from the true conditional rate. The fixture verifier compares against an independent convex solver and an outward global error bound. The independently measured `solver_cost.py` sample applies both cheap and forced-general paths to six predefined issues from each original stream. [Stress report](stress.md) · [Independent numerical acceptance](TEST_SCOPE.md) · [Costs and branch timings](costs.md)
