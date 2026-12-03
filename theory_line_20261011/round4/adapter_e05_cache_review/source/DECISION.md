# E05 source decision: retain strict integrity, redesign snapshot interpretation

Disposition: retain one exact-byte snapshot-summary cache as an unexecuted
source candidate, but HOLD diagnostic admission. The independent E04 review
found two pre-existing durable-failure blockers inherited by this candidate.
Resolve the publication/failure contract in a separately scoped repair and
review before running the proposed diagnostic. Do not launch the learner or
claim a scaling/time guarantee.

The retained E04 evidence identifies repeated metadata work as a useful narrow
target:128 unchanged callbacks retain only1,792 raw array bytes, but their
through-call validation takes19.907851676 seconds and reads96,617,265 bytes.
Pool reads are1,638,734 bytes. This supports investigating metadata work; it does
not partition the elapsed time into parsing versus directory/open/fsync costs.

The single runtime repair is an in-process cache of immutable snapshot schema
summaries and typed reference tuples. Every use first freshly reads and hashes
the complete metadata bytes and checks its persisted expected digest. Every
logical reference is then checked against the current guard's freshly verified
pool. Cache hits remove repeat JSON parsing, recursive schema validation, deep
copying and repeated dtype/header canonicalization. No data hash, stat result,
directory inventory, pool admission interpretation, array or mutable tree is
reused across public guards. An explicit load still parses and decodes fresh
detached arrays. Journal output wrapper validation uses the immutable summary.

The snapshot format, pool bytes, identity hash domain, publication ordering,
tail verification, orphan rules, reference quotas and numerical code stay at
the prior version. This preserves its behavior, including the newly identified
failure defects; it is not proof of the requested crash contract. A distinct
E05 source identity and fresh root prevent mixing
versions. The launcher/resource changes only constrain the proposed experiment:
exact reviewed source binding, one attempt,30seconds,16MiB, one compute thread,
unchanged E03/E04 charges. They do not change the learning algorithm or operation
cost proxy. No directory-inventory optimization or pool-log cache is included.

Source inspection caught and corrected an API hazard before freeze: an optional
None expected digest could skip a persisted-hash comparison. The proposed API
must require and validate the expected digest even on a cache hit. Tests include
this case. These are source findings, not evidence of tests having passed.

The source-specific lower bound remains: next-entry detection of any changed
historical byte requires fresh examination of the retained bytes. Growing
histories therefore retain quadratic cumulative reads, with additional pool
growth in all-new cases. A parser cache cannot make that contract linear. The
remaining directory/open/admission-log/receipt work may still dominate.

The newly available independent `adapter_e04_final_review/JOURNAL_FAILURE_REVIEW.md`
identifies (1) begin_stage assigning live ownership before final validation,
then raising on STOP while retaining same-instance privilege; and (2) call or
finish_stage publishing a closed intent before a later error, followed by a
failed emergency marker, leaving apparently valid success files on restart.
An in-memory latch alone does not fix the second case. The repair must state
the durable commit/ambiguous-publication boundary and external reconciliation
behavior without promising that an already failing disk can always save a
marker. These are unexecuted source counterexamples, not newly observed runs.
The pool review is conditionally positive, and the numerical map is unchanged;
neither overrides the Journal findings. E05 does not silently widen this one
parser-cache change to redesign publication semantics. Coordinator action is
to scope and review that prerequisite repair; do not issue the diagnostic lease
against this candidate as it stands.

Decision after the single diagnostic is predeclared. Require all targeted
integrity/value/quota tests, both complete32-call traces, and at least a2x
reduction in repeated snapshot parse/schema work on the repeated-prefix
fixture. Report wall time only as finite secondary evidence. If it fails, retain
the evidence and revisit a packed append-only metadata representation or an
explicitly reviewed integrity-policy change. Do not automatically extend the
timeout, retry variants, or call the branch successful based on unchanged-only
deduplication.

A passing diagnostic would support preparing the complete natural120-epoch
three-arm/all-selected-unit fixture described in FULL_COHORT_PROPOSAL.md. Its
source-specific storage bound and execution lease remain missing. The research
and full-formal-coverage acceptance gates remain not_met.
