# Reproducing the Round 11 forecasts

The [standalone model archive](shared_model.zip) contains the numerical code, transitive model dependencies, frozen API and two technical checks with the original project-relative paths. Extract it into an empty directory and run the following from that directory with Python and NumPy.

```sh
python -B research/growth_coordination_20261120/round_11/prototype/test_birth_head.py
python -B research/growth_coordination_20261120/round_11/prototype/check_dimensions.py
```

The [interleaved fixture](birth_fixture.json) stores all warm and issued rows, boundary probabilities and effective pair coefficients from a separately written polynomial implementation. Route 5 first rejects its opening probe, then confirms (3,4) at local visit 128. Route 18 confirms at 64. Route 9 remains in an unfinished probe and route 14 has an empty dictionary. The test also evaluates all 32 signed inputs in dimension five at the birth boundary. A second technical check compares inherited fixed heads and the normalized exhaustive rule at widths 2, 12 and 45. [API](API.md) · [Fixture test receipt](verification.json) · [Dimension check](dimension_verification.json)

`model_lock.json` records the shared numerical sources and fixtures. `freeze.json` also pins the controlled generator, scoring driver, inherited reporting helpers and registered study design. It was created before scoring any of the 24 registered seeds. Use a separate full project copy to replay results. The original run used six workers. Run the following from this prototype directory using the project's Python environment.

```sh
python -B study.py 6
python -B check_ledgers.py
python -B read_ledgers.py
python -B plot_coefficients.py
python -B timing.py
python -B resources.py
```

The independent refit compiles its included C polynomial implementation with a local C compiler. The resource export also reads the separately published historical receipts when present. Native warm, forecast and update elapsed times depend on the host and concurrent jobs. Forecasts, decisions and operation counts have independent verification. The study repeats seed 91100 for each law and checks every NPZ array after serialization. One NPZ per law contains raw warm and deployment data, issued probabilities, active test IDs, prelabel parent and shadow forecasts, post-label cumulative evidence, and the AB and CD coefficients in force when each forecast was issued. The target pair columns use the latent labels AB and CD consistently across changes and arms. [Model lock](model_lock.json) · [Study freeze](freeze.json) · [Study protocol](PROTOCOL.md)

The human-readable tables recompute losses directly from the prelabel probabilities. They locate the qualifying closure in the per-visit evidence, reconcile its time to the event record, and compare every prefix forecast to the rank-one control at the same visit. Zero-birth streams contribute their full 12,288 visits to the total loss and zero visits to the post-birth subset. The full JSON records conditional exposure lengths separately for horizons 1, 2, 8, 64, 256, 1,024 and the remaining stream. [Registered outputs](results/controlled.json) · [Issued-forecast tables](results/tables.md)
