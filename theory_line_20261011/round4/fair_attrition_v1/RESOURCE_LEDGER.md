# Resource closure

This task has a new300 command-second allocation including60 for closure, one command thread and8MiB artifacts. It does not reuse the earlier60 seconds. Three bootstrap metadata reads retain a6-second debit. Nine completed canonical leases contribute18 seconds; their exact durations, hashes and closed/reaped receipts are in `RESOURCE_LEDGER.json` and `closed_receipts/`.

At publication the known debit is24 seconds. The final publication command uses the exact canonical lease identified in `publication_tail`. The unchanged helper writes its closed receipt after the authoring child exits. Its actual elapsed time and `ceil(elapsed)+1` charge must be read from that receipt, not guessed in the document it is still writing.

Final charged seconds =24 + that final receipt's charge. Final retired seconds =300 − final charged seconds. All unspent seconds, including unused closure/tail reservation, are retired; available balance is0. The31-second bounded tail planning reservation is not an actual charge. No further work is authorized by remaining nominal budget. External reasoning and unmeasured overhead remain unknown, not zero.

These records establish this nontraining review's direct command closure. They do not establish historical descendant-session clearance for E16 or clear its `target_failed_unknown` phase.
