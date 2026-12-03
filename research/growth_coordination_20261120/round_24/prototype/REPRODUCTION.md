# Reproduce the controlled residual study

The observed deployment used Python 3.12.14, NumPy 2.3.5 and a six-worker driver. Matplotlib is needed only for the figure. The model archive includes its source, public interface, fixture inputs, expected decisions and both fixture tests. The controlled freeze also binds the original native bank and comparison heads, generator, seeds, release encoding, scoring code and timing protocol. [Frozen contract](freeze.json) · [Portable model](shared_model.zip) · [Archive dictionary](STUDY_API.md)

## Verify the originals

Run the following from this prototype directory in the original project. The first command checks the complete delivered file manifest, the preceding round's delivery and the source and numerical verification receipts. The second command can also be run before the full delivery exists. It unpacks the model into an empty temporary project and reruns both suites, including the independent literal fixture.

```sh
py=../../../../.venv/bin/python
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
"$py" -B release.py verify
"$py" -B release.py package
```

## Regenerate cases and forecasts

The clean replay stages only the files listed in the pre-outcome freeze into an empty temporary tree. It regenerates the four strata in succession to limit disk use. Each stratum must match the original case archive and full event archive byte for byte. This covers 24 seeds per stratum, 216 blocks per seed, every original policy and prospective role, full bank weights, model state, release and assessment commitments. Wall times, CPU counters and process-memory readings are measured again. Run this and subsequent report scripts in a writable copy of the project to retain the original timing and audit receipts.

```sh
"$py" -B replay.py
```

For a smaller reproduction confined to an empty output directory, this command generates one registered case with both its warm and scored history.

```sh
trial_dir=$(mktemp -d)
"$py" -B study.py 1 --stem interaction_d2 --seed 92400 --output-dir "$trial_dir"
```

## Reprice and audit

The following commands regenerate the score, calibration, service, search and resource reports from the original delivered cases. The independent ledger verifier rebuilds the evolving 1,331-member bank and evaluates competitive topologies and admission decisions from released inputs. The separate summary verifier examines scoring and displays. The handoff check compares the deployed public and controlled numerical sources and only reads the public archive.

```sh
"$py" -B scores.py
"$py" -B tables.py
"$py" -B plot.py
"$py" -B structure.py
"$py" -B verify_structure.py
"$py" -B timing.py
"$py" -B resources.py
"$py" -B check_ledgers.py --workers 4 --tables
"$py" -B check_resource_exports.py
"$py" -B check_summary.py
"$py" -B check_handoff.py
```

The study driver stores deterministic numerical issues in NPZ and event ledgers in gzip JSON lines. Numerical binary64 values, explicit missing codes and the original offset indices are retained. Machine timings, gzip timestamps for independently regenerated tabulations and high-water memory depend on the machine and invocation. The clean replay compares deterministic original case and event bytes, while the table checks compare scientific quantities. [Study design](PROTOCOL.md) · [Portable fixture](FIXTURE.md)
