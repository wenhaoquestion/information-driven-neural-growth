# Reproducing the release clocks

The portable ZIP contains the common panel engine, the API, the machine-readable boundary fixture, its independent oracle test and the numerical source lock. Extract it into an empty directory. From the extraction root, run the following with Python and NumPy.

```sh
python -B research/growth_coordination_20261120/round_12/prototype/test_panel_head.py
```

The fixture exercises both clocks and includes unequal block lengths, missing outcomes, changes between two occupied entries and a return to empty. A warm panel arriving one block later changes which entry is available to the frozen warm selector. A separate terminal review qualifies without installing. [Fixture](panel_fixture.json) · [Tests](test_panel_head.py) · [Numerical source lock](model_lock.json) · [Portable release](shared_model.zip)

For the study, use a separate copy of the project so the published receipts and elapsed measurements stay available for comparison. From this prototype directory, run the following using the project environment. The official study used six workers. The two reporting helpers imported from earlier rounds are pinned in the study freeze.

```sh
python -B study.py 6
python -B check_ledgers.py
python -B read_ledgers.py
python -B plot_service.py
python -B timing.py
python -B resources.py
```

Each of five NPZ archives contains all 24 seeds. Within a seed, base probabilities, feature masks and outcomes are chronological across 24 warm blocks and 192 scored blocks. Candidate ID zero is the empty correction and ID −1 denotes an absent entry. The archive stores one actual served forecast per case per arm and clock, the original forecasts for each fresh challenger, any pending review ID and the bank's weights at issue. Recompute case loss on the saved validity mask. Read the archive axis order and the full list of entry IDs from the controlled JSON. [Registered study](PROTOCOL.md) · [Study freeze](freeze.json) · [Seed and event records](results/controlled.json)

The per-seed time-to-service export uses scored block 33 as onset. A delay of zero means the changed entry already served on that block. The additive law reports −CD as the newly introduced component and separately counts time serving either +AB or −CD. Terminal releases never add future service exposure. Timing samples use serial native calls on an independently generated variable-length fixture. [Service and censoring](results/seed_repair.csv) · [Timing scope](timing.json)
