# Independent journal source and failure review

Reviewer: /root/e04_journal. Root transcribed the returned assessment and the separate begin-stage follow-up. All993 lines of durability.py, all605 lines of test_journal_v2.py and both failure/integrity specifications were read. The18 omitted lines843–860 were supplied verbatim by root. Two serialized source-reading commands; no imports, tests, numerical calls, model/data/archive reads or writes.

**Fix first for the stated durable failure semantics.** The entry/prefix/tail design is otherwise coherent under the documented sole cooperative writer premise. The two source counterexamples below were not executed.

## Failed begin_stage retains live ownership

At durability.py714–715, begin_stage assigns `_live_stage` before its final validation. A STOP arriving between intent persistence and that validation causes the method to raise without clearing the newly acquired live ownership. Fitter.run calls begin_stage at engine.py303–305 outside its try at306. The engine's failure wrapper therefore does not revoke that privilege. After the fixture STOP is retired, the same Journal instance can validate and admit calls in that still-open stage, while a new instance correctly rejects it.

This needs no disk failure or failed emergency dump. On any unsuccessful exit after ownership assignment, revoke the newly granted ownership. Add a separately authorized bounded regression that injects this STOP timing, retires only that fixture STOP, and checks same-instance admission and restart both remain blocked. The frozen failed root must not be repaired or resumed.

## Closed publication followed by a failed failure dump

Journal.call publishes a closed intent at944 through `_atomic`. `os.replace` at373 occurs before directory fsync/close at379. If synchronization or a subsequent exit validation raises, call enters947–954. Its emergency handler can itself fail at `failure_before_marker`830 before writing anything; the handler suppresses the secondary exception837–840. The old intent has already become closed. The root can retain exactly the four valid success files with no failure artifact and no failed-instance latch. Later guard/load/restart can validate it and admit a new name.

finish_stage has the analogous window at740, followed by exit validation742 and the best-effort marker744–753. The durable stage can be closed and live ownership cleared despite the method raising. A single failed marker does not restore a durable unresolved state. An alternative expected-control path is a STOP observed at the final validation after publication, followed by a failing emergency marker; this issue is not limited to uncatchable power loss.

Existing tests355–384 fail inside the callback while the call intent is open. Stage tests403–417 inject before closed-intent publication. Neither tests this window. Add bounded call/stage regressions that inject an error after closed replacement and a failure before emergency marker creation. Check same-instance admission, load and restart. A memory-only latch does not solve restart. A proposed repair must specify its durable commit/ambiguous-publication boundary and any external reconciliation dependency; it must not silently weaken the failure-blocking contract or assume failed writes can always save a marker.

## Accepted conditional source properties and coverage limits

The nonblocking exclusive lock at239–265 spans each public operation and clears the size map, pool view and reference context on exit. Entry `_validate` at473–586 freshly verifies all retained pool bytes and call records. Exit validation reuses only that operation's validated prefix, checks the registry, new records/tail and all stages. The sole-writer limitation is correctly described; it does not cover writers ignoring the lock.

Fresh logical file-size scans reject symlinks/nonregular artifacts; write/snapshot errors invalidate size maps. Content verification remains separate. Snapshot bundles bind typed references and output structure; explicit loads guard first and return detached values. Call registries/chains/file sets/reservations and stage membership/contiguity/terminal receipts remain checked. Caller/engine scientific completeness is not proved by Journal.complete's required-name subset check.

Useful finite tests cover detached aliases and typed payloads168–232; same-stat corruption233–255; missing/orphan/open pool and missing calls256–319; newly published-output corruption321–331; in-call/secondary failure preservation333–384; stage interruptions386–417. The same-worker SIGTERM test563–601 correctly disclaims hard kill and actual worker-exit testing. There is no journal low-level short-write/fsync/close injection or lock-contention/reentrant fixture in this file. These are coverage limits, not a claim that such errors necessarily pass. The interrupted trace and full cohort remain unexecuted obligations.
