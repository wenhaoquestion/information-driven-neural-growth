# E16 codec guard delta

Added 16 work-before counters across durability, object_pool, journal_reader, journal_bridge, runtime_contract and attempts. All original full-module ASTs match after removing only the new codec_bounds import, take calls and loaded-module snapshot branch. Raw.read and Pool.read_member are both counted; nested canonical/parse calls are counted separately.

The root-owned helper supplies independent finite limits: codec 2**38, array_hash 2**30, member_read 2**28. These are event ceilings, not walltime, RSS or per-call byte guarantees. In particular generic hashes may process broad retained payloads; the family name array_hash does not imply a 1 MiB input cap. Fail-closed overflow occurs before original work and preserves the helper failure snapshot. No numerical logic, old I/O count, actual hash or read was removed.

The complete delta is recorded in SOURCE_IMPLEMENTATION.json, before/ snapshots and per-file diffs. All six full-module AST comparisons passed without importing project modules. No test, learner, fixture, data read, target, admission or approval was performed. Source integration still requires root freeze/resource composition and separately authorized tests.

This subtask used five leased commands, conservatively 10 command-seconds, including correction of the prior publication record task literal. E16 agent cumulative charge is 76 seconds; prior allocations were not reset.
