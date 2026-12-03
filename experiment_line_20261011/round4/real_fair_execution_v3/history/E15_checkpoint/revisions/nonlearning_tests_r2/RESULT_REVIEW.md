# E15 supplemental nonlearning tests

One frozen r2 execution passed36/36 cases:26 byte cases rerun against the revised sources,3 bounded diagnostic cases, and7 cleanup cases. Six actual standalone metadata children were launched and reaped. The cleanup tests invoked the production helper and the actual preparation main; only isolated test coordination paths were substituted.

TERM, ignore-TERM then KILL, post-spawn publication failure, and preparation wait failure were exercised. The expired-deadline case explicitly injected wait unavailability on a real child. Its production result remains unknown; separate bounded test cleanup later reaped it. Direct-child cleanup is not descendant session clearance.

The outer test command charged3 seconds. Counting nested production preparation calls and child lifetimes again gives a conservative r2 total of20 test seconds, cumulative22/60 with r1. The new subtask used26/70 command seconds. This intentionally overlapping upper bound is not a throughput measurement.

Actual target topology, target-phase admission, full Journal integration and whole-system failure acceptance remain untested. failure_paths_pass remains false. No production source was edited, and no learner, numerical/data module or scientific slot was used.
