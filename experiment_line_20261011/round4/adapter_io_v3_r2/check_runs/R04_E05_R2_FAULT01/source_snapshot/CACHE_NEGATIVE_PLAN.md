# E05-CR-01 held negative-cache matrix

Status: source authored, unexecuted, outside FAULT01. The accepted coordinator
intake of `theory_line_20261011/round4/adapter_e05_cache_review/REVIEW_v1.md`
identified missing prospective negative tests, not an observed cache bypass.
This file and `tests/test_cache_negative.py` add source coverage only. Neither
target modules nor tests were imported or executed to prepare them. Runtime
cache, pool and numerical sources were not changed by this task.

The first R1 runner still discovers only `test_outcome_policy.py`. This matrix
is not included in FAULT01's tests, test count, plan or proposed30-second budget.
Its setup additionally requires a real engineering WorkerSession whose frozen
spec config explicitly binds `cache_negative_matrix = "E05-CR-01-v1"`.
Generic environment variables or a FAULT01 worker do not satisfy that check.
This guard is not an execution grant. A new admission remains necessary.

## Finite source inventory

Seven unittest methods contain27 named finite cases. These numbers count planned
methods/cases, not assertions or executed passes.

| Method suffix | Cases | Direct obligation |
| --- | ---: | --- |
| `typed_ref_invalid_fields_after_cache_hit` | 19 | After a measured summary-cache hit, reject nonhex/short IDs, changed dtype/shape/byte count, empty dtype, negative bytes, boolean fields, string/integer/tuple subclasses, and a TypedRef subclass. A valid warmed reference must still validate afterward. |
| `warmed_dangling_reference_is_not_pool_authority` | 1 | A syntactically valid summary with a deliberately absent canonical ID may warm, but must fail against the fresh object table. |
| `warmed_summary_does_not_hide_new_orphan` | 1 | After admitting a second object, warmed references to only the first must fail exact orphan coverage; the complete reference set passes first. |
| `warmed_summary_cannot_hide_outstanding_admission` | 1 | Inject after full new blob append and before its close record, retain the failed pool, then show a warm old summary cannot bypass the next strict guard's outstanding-admission failure. |
| `warmed_duplicate_refs_still_pay_guard_reference_quota` | 1 | Three warmed logical occurrences of one object exceed a guard limit of two, while two occurrences pass. Deduplication cannot erase logical-reference charges. |
| `lru_eviction_due_to_cumulative_reference_slots` | 1 | With entry limit20 and slot limit3, summaries of2,1,2 slots evict by cumulative slots. Check the surviving hit, evicted miss/reparse, unchanged summary values and exact eviction increments. |
| `warmed_on_disk_stage_members_are_freshly_checked` | 3 | After two warm Journal guards, mutate valid JSON at stage intent, stage receipt and stage registry separately, preserving length/mtime. New callback must not run; live Journal becomes poisoned and cannot load results. |

The19 TypedRef cases are explicitly enumerated by `TYPED_REF_CASES`; stage
members by `STAGE_MEMBERS`. The malformed objects are newly constructed from
a valid cached TypedRef; the test does not mutate a cached frozen summary. This
targets the new exact-type fast path directly. The altered cache capacity in
the LRU fixture is installed before pool construction and restored by the test
context; it is not evidence for a supported hot-policy-change API.

All prospective arrays are freshly generated two-element float64 serializer
fixtures. Six independent pool roots admit at most eight such object payloads
in total, including the outstanding object's full raw blob: at most128 raw
array bytes. Each pool has at most two actual object payloads; its enforced
fixture limits are four objects,64 bytes per array,4096 pack bytes,65536 admission
bytes,8192 snapshot metadata/tree bytes,16 members,128 nodes and depth16. The
guard-reference case uses limit2; other pool cases use32. These bounds do not
cover Python memory, source copies, metadata, Journal fault files or total disk
usage and are not a storage/time certificate. No model fitting, optimizer,
forward pass, old array/data decode or benchmark loop appears in this suite.

## Retained evidence and remaining integration work

Each pool method writes a deterministic `cache_negative/<method>/ASSERTIONS.json`
after its assertions, with per-case records and explicit engineering-only scope.
A failed assertion leaves its partial root and cannot be reported as complete.
Pool changes use the admitted AggregateBudget callbacks. Stage variants use
three distinct `WorkerSession.trial(..., fixture=True)` identities; each creates
one scalar-only Journal stage/call, then becomes quarantined after the intentional
mutation. The original member bytes are saved separately before corruption.
No failed fixture is repaired or resumed.

The following obligations are deliberately **pending**, so source completion is
not presented as an executable follow-on package:

1. Freeze a separate plan with the exact seven test IDs,27 case IDs, six pool
   paths and three stage trial identities/config/source/resource bindings. The
   stage names are `test_warmed_on_disk_stage_members_are_freshly_checked.` plus
   each member filename; their physical path uses the existing trial-name hash.
2. Specify independent external evidence validation for direct pool fixtures.
   The current FAULT01 validator expects its12 Journal fixtures and15 mock
   supervisor assertions. It does not accept this suite's six direct pool
   fixtures or `ASSERTIONS.json` format, and must not silently treat child
   assertion success as independent cache-integrity certification.
3. Add the three stage roots to that distinct plan with poisoned/quarantined
   outcomes. Independently determine their exact audit rejection class/message
   from the frozen source, rather than count ordinary restart-authority rejection
   as evidence that stage metadata was freshly checked. Their child-side source
   assertions already require the warm live path to reject before its callback.
4. Account for all retained source/metadata/failure bytes and fresh external
   audit work, then obtain affected-source review and a separate finite runtime
   and storage lease. No30-second/16-MiB entitlement, measured completion time,
   result acceptance or automatic continuation is asserted here.

The older v3 tests remain read-only background source. Existing cold dictionary
reference tests do not substitute for these warmed TypedRef cases. Existing
state-detachment and stale-view tests remain useful distinct coverage. E05-CR-02
launcher hold wording and E05-CR-03 subtotal wording are separate source-review
items, not silently declared resolved by this negative-test matrix.
