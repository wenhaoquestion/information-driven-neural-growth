# Reproduce the certified-domain study

The original executable used Python 3.12.14, NumPy 2.3.5 and six workers with the numerical libraries restricted to one thread each. Plotting also uses Matplotlib. Run commands below from this prototype directory. For commands that regenerate outputs, use a writable copy of the project so the original timers and their delivery hashes remain available. [Source freeze](freeze.json) · [Runner interface](API.md) · [Archive schema and clocks](STUDY_API.md)

```sh
py=../../../../.venv/bin/python
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
"$py" -B release.py verify
"$py" -B release.py package
```

The first command checks the delivery and original archives, along with the preceding Round 24 release. The second command stages the model and fixtures in an empty temporary project and reproduces both validation receipts. The fixture includes unrestricted all-four equality against the original Round 24 numerical head, rejected domain violations and the empirical 7/8-observation boundary. [Model archive](shared_model.zip) · [Expected fixture](FIXTURE.md)

## Full or partial deployment replay

```sh
"$py" -B replay.py
```

The replay copies only sources and registration files bound by the original freeze. It reissues all 96 seed/condition pairs in a separate temporary tree, one stratum at a time. It compares the complete cases, chronological events and per-member numerical digests, including original bank weights, supplied features, release tapes, shadow roles, full search ranks, and same-history comparisons. Timers are recorded separately. Each deployment stages a bounded batch of compressed worker shards and removes it when the stratum has been checked.

For a smaller replay, this command writes one complete physical stream and its full model history to a new directory.

```sh
sample_dir=$(mktemp -d)
"$py" -B study.py 1 --stem band_d2 --seed 92500 --output-dir "$sample_dir"
```

## Independent scoring and costs

```sh
"$py" -B scores.py
"$py" -B tables.py
"$py" -B plot.py
"$py" -B resources.py
"$py" -B check_summary.py
"$py" -B check_resource_exports.py
"$py" -B check_ledgers.py --workers 4 --tables
"$py" -B structure.py
"$py" -B verify_structure.py
"$py" -B check_structure_rebuild.py
"$py" -B timing.py
"$py" -B check_display.py
"$py" -B check_handoff.py
```

The numerical ledger audit reconstructs the old bank and the domain-aware and original search on the historical features and original releases. The second scoring implementation independently prices the actually issued A marginals and joints, all three target frames and six windows, physical band calibration, and individual and pooled primary gains. The resource audit checks each phase delta against original snapshots. Gzip timestamps in regenerated analytical tables and wall, CPU and allocation measurements are environment-dependent. The field handoff check reads the public worker package and compares its five numerical sources with the controlled freeze. [Resource scopes](costs.md) · [Original manifest](results/controlled.json)

The structural audit found that the initial report reader omitted an internal node’s own split ID when listing features used by the inherited trees. The corrected reader includes the split at each node as well as its descendants. The independent verification checked feature occupancy, first-service and censoring fields on all 96 streams, and a fresh extraction reproduced every field in all eight structural tables for delayed-band seed 92501. The clean deployment replay separately matched all eight original case and event archives. [Structural verification](results/structure_verification.json) · [Representative table rebuild](results/structure_rebuild_verification.json) · [Full deployment replay](reproduction.json)
