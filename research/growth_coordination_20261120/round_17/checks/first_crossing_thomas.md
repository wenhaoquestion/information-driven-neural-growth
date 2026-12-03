# First crossings for Thomas Street insertions

Each fitted H=8 policy nominated exactly one insertion from the empty residual in 2024–25. Both nominated the hour ≥ 20 × Saturday × northbound triple in January 2024. Its gain exceeded ln 10 on the first release of that panel. Neither coarse H=8 policy proposed an insertion. [Independent reconstruction](first_crossing_thomas.py) · [Review and service chronology](first_crossing_thomas.json)

| Release clock | Fitted coefficient | Known January gain, nats | First service | Uninterrupted service with original coefficient |
|---|---:|---:|---|---|
| Two months | −0.127967 | 4.874377 | March 2024 | March–September, 10,270 direction-hours |
| One month | −0.143026 | 5.075526 | February 2024 | February–August, 10,222 direction-hours |

All 35,080 issued direction-hours settled on each clock, including both directions for every January hour. Each crossing therefore has exactly one possible stopping outcome. Under delayed release the learner had already issued a February shadow on 1,392 direction-hours. The January crossing retired that panel before its evidence was used. There were zero terminal insertion reviews and zero direction-hours of terminal service. This calculation covers original empty-to-triple nominations only. [Public execution receipt](../evaluation/execution_receipt.json) · [Stopping rule](first_crossing.md)

The verifier checked the original issue and panel hashes, rebuilt incumbent and shadow probabilities from the issued calendar base, frozen tuple and coefficient, and recomputed gains from the paired directional labels. The maximum absolute cumulative-gain discrepancy was 9.1 × 10⁻¹⁴ nats. Reconstructed stopping releases, installations, discarded evidence and the first subsequent change in the served coefficient all matched the original issue ledger. [Reconstruction and input hashes](first_crossing_thomas.json)
