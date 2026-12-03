# Evidence from a surviving meter shortened one split review

Of 32 original Elliott Bay tree and root reviews, 29 had the same recorded decision at the same release when single-meter readings were included. Two more remained open when the archive ended under either rule. One delayed tree split proposed in November 2023 would have crossed the rejection boundary on its second release, two released panels before its original expiry. The earlier decision would free a review slot. Subsequent candidates and schedules under that policy require a new replay. [Protocol](observed_evidence_protocol.md) · [Every review and release](observed_evidence.json)

At that second release the cumulative complete-pair gain was zero and the coarsened gain was −2.49 nats, beyond the −2.30 rejection threshold. Depending on the unknown counterparts, the complete-data gain could have been anywhere from −4.52 to +130.99 nats. The observed meter therefore supplied an operationally consequential signal while leaving even the sign of the full-pair evidence unknown. None of the 32 frozen comparisons changed from rejection to adoption or from adoption to rejection. Across both clocks, some rows occur in more than one policy’s comparison.

| Feedback and policy | Reviews | Used panels | One-meter row evaluations | Added log gain on original path, nats |
|---|---:|---:|---:|---:|
| Delayed tree | 8 | 24 | 4,470 | −4.377 |
| Delayed root | 5 | 9 | 3 | +0.071 |
| Prompt tree | 9 | 29 | 3,696 | −0.563 |
| Prompt root | 10 | 18 | 3 | +0.036 |

Run the check with the project Python environment against the captured issues, original shadow probabilities and paired measurement ledger. It tests all nine observation patterns, verifies each original evidence increment and stopping reason, and records the two models’ sharp joint-gain bounds on the same possible underlying outcomes. The counts above price comparisons, with no candidate refits. [Executable calculation](observed_evidence.py) · [Independent information calculation](partial_information.md)
