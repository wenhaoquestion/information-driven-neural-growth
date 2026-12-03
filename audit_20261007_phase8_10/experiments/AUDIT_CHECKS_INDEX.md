# New bounded checks executed during this audit

All paths are workspace-relative. These are newly written audit diagnostics, not historical scientific reruns, neural training or evidence of asymptotic correctness. Use an isolated copy for future replay because scripts write their result paths. Existing Python standard library suffices for the checks below. Recorded results include exact rational arithmetic where stated; numerical displays of rational prices are convenience summaries.

| Command | Retained result | Verified finite scope |
|---|---|---|
| `python3 cross_stage_audit_work/research/equal_mass/adversarial_diagnostics.py` | `research/equal_mass/adversarial_diagnostics_results.json` | 448 polynomial cases, all39at-most hierarchies, weight comparisons; additional five nonpolynomial hinge gadgets clearly separated |
| `python3 cross_stage_audit_work/research/equal_mass/lower_partition_check.py` | `research/equal_mass/lower_partition_results.json` | Exact reference Pareto dominance on whole epsilon interval; explicit feasible stochastic channel costs, no global stochastic optimizer |
| `python3 cross_stage_audit_work/research/weighted_top/adversarial_exact.py` | `research/weighted_top/results.json` | 29sources,N3–7;125972 hierarchy candidates;20000 kernels; exact anchor equality on four finite sources |
| `python3 cross_stage_audit_work/experiments/evidence_receipt_audit.py` | `experiments/evidence_receipt_audit.json` | Historical hashes/logs and108savedcost arrays; not numerical integration replay |
| `python3 cross_stage_audit_work/experiments/risk_boundary_checks.py` | `experiments/risk_boundary_checks.json` | 127schedules×3sources;15nonoptimalreport identities;441normalizationpairs; explicit scope counterexamples |
| `python3 cross_stage_audit_work/literature/source_issue_check.py` | `literature/source_issue_check.json` | Two rational source-local counterexamples; not project theorem counterexamples |

Each corresponding first-pass review documents how the command was run and its limitations. No claim is made that all raw historical measurements were independently reproduced. The evidence receipt script had an audit-only row-count/list mismatch initially; it was corrected to compare lengths, as disclosed in the first pass. No old artifact was changed. Source and result hashes are frozen in the bundle manifest.
