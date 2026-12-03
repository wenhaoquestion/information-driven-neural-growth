# Erratum: allocated and nonzero parameter counts

2026-10-11. The first-milestone `../REPORT.md`, section5, incorrectly states that final dense allocated and nonzero parameter counts coincide. The saved arrays and JSON counts were correct. The report sentence was wrong.

A fresh direct count from all54 pilot parameter archives finds30 models with different allocated/nonzero counts. For `adaptive_full`, mean allocated count is1647.5 and mean nonzero count is1616.8333333333333. The first full model (`adaptive_full_10112000`) has1735 allocated versus1703 nonzero parameters. The32 exact zeros are in its incoming weight matrix. Independent reviewer reproduced these counts.

The distinction matters: a zero-valued coordinate remains allocated in a dense tensor and incurs the corresponding dense execution cost. It is neither proof of a removable unit nor unstructured sparse execution. Actual neuron deletion still changes incoming/outgoing tensor shapes and their optimizer states. All reported dense-size, width and dense-work comparisons remain unchanged; the inaccurate equality claim is withdrawn.

Evidence: `erratum_array_counts.json`, `review/erratum_audit.json`, and the unchanged first-milestone `.npz`/`.json` files. The original report and SHA manifest are preserved; `prior_evidence_integrity.json` verifies all558 previously manifested files before new work. This erratum supersedes only the inaccurate sentence, not the raw record.
