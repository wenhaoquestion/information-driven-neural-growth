# Reproducing the two field evaluations

The source receipt preserves the bounded Broadway edition. The Fremont transfer uses the original raw archive and the exact feedback, assessment and day-mask files bound by the preceding rounds. The numerical worker reads one site’s feedback tape at its first due releases. Numerical code, the declared calendar grammar and its signed tape are the only project inputs used during original service. Reference probabilities, class labels hidden from learners and the replay’s budgeted schedules are checked separately. [Broadway source and coverage](source/CENSUS.md) · [Domain certificate](domain_certificate.json) · [Field and shift contract](CONTRACT.md)

Use Python 3.12 and NumPy 2.3.5 in the repository's supplied environment. Each full replay by default uses a fresh temporary directory. To retain the files, pass an empty directory using --work-dir and a new path with --receipt. Replays reuse the archived response without making a new network request.

```sh
.venv/bin/python -B research/growth_coordination_20261120/round_25/evaluation/test_field.py
.venv/bin/python -B research/growth_coordination_20261120/round_25/evaluation/test_outcomes.py
.venv/bin/python -B research/growth_coordination_20261120/round_25/evaluation/test_mechanism.py
.venv/bin/python -B research/growth_coordination_20261120/round_25/evaluation/reproduce.py --site broadway
.venv/bin/python -B research/growth_coordination_20261120/round_25/evaluation/reproduce.py --site fremont
```

Each numerical replay reconstructs 24 warm and 24 scored monthly issues per clock from the first warm hour. The worker issues 18 policies on the same hour grid, saves each original joint/marginal, records prospective gate and component prices, and captures the prior and domain-aware candidate rankings at every opening. On the original four-cell policy's history, the detached wider search is an assessor diagnostic with separately measured cost. It neither advances the head nor supplies its nominee to the learner. The first-forward opening uses releases 19–22 on delayed feedback and 20–23 on prompt feedback. Every decision made after the last issue has zero subsequent service. On the Fremont transfer, both original rounds’ forecast fields are compared at the same clock, absolute issue, timestamp and physical row before transfer_check.json and then execution_receipt.json are written. [Forecaster](public_worker.py) · [Original transfer check](transfer_check.py)

Each standalone price uses the indicator's calendar and the models it calls. Residual policies pay for the original live bank and its quarter calendar. An original native tree pays for its quarter calendar, and each direct calendar runs independently. Three timed replays and one separate traced replay check per-issue commitments and terminal counters for every policy. The timing records separate the live calendar, bank and residual issue and release stages. Native work counters itemize candidate fitting and confirmation within those stages. The detached candidate search has its own wall and CPU measurements. Elapsed measurements vary across runs. The clean check compares deterministic forecasts, decisions, scores, schedule memberships, class-specific missing-label ranges and candidate-displacement ledgers by whole-file SHA-256. [Clean replay receipts](reproduction.json) · [Independent verifier](verification.json)

To repeat the independent reconstruction, run the command below from the repository root. It rereads archived source data and checks the published clean receipts. It prints its verification record to standard output.

```sh
.venv/bin/python -B research/growth_coordination_20261120/round_25/evaluation/verify.py
```
