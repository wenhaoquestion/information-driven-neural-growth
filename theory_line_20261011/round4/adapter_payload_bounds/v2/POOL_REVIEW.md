# Independent ordinary-record and serializer review

Reviewer: `/root/e04_pool`, RESUME02. Review method: exact frozen source and draft v2 documentation, manual algebra only. No target imports, arithmetic script, numerical operation, test, compiler or payload read. Source-read process slot explicitly released. This record transcribes the reviewer's substantive findings; root applies the listed documentation repairs separately.

| Bound | Independent conclusion and source |
|---|---|
| Closed call intent4KiB | Sufficient with request<=1KiB, safe ASCII names<=80 bytes and numeric encodings<=32 bytes; complete structure <2.4KiB. durability881–889,924–947 |
| Call receipt12KiB | Exactly9 Journal+29 pool counters;38-entry map<=3801 bytes; two maps and fixed fields <8.5KiB. durability175–178,388–394,935–941; object_pool68–77 |
| Closed stage intent4KiB | Sufficient; stated premises give <2KiB. durability703–708,741–743 |
| Stage receipt83*k+2048 | Call-name list<=83*k+1 for nonempty stages; fixed fields within2048. durability731–735 |
| Completion150*N+8192 | Receipt map<=150*N+1; six required terminal call names, one I/O map and fixed fields fit8192. durability988–993 |
| Cohort identity256KiB | Sufficient for seven source paths, two location paths,8KiB config and8KiB remaining overhead. Generic128KiB config allowance alone is insufficient. durability139–154,179–184,199–200 |

The32-byte numeric allowance must include signed I/O deltas because cache gauges may decrease. Future harness must check encoded lengths or supply a complete independent counter induction. Snapshot integer limits do not constrain ordinary JSON counters.

Required documentation corrections: pool canonical checks/header/admission encodings use `ensure_ascii=False` but persisted Journal snapshots use `ensure_ascii=True` (object_pool85–88; durability69,435–436). The ASCII-payload premise makes these byte lengths equal. All derived pool paths must fit4096 bytes, including25-byte longest suffix `/objects/admissions.jsonl`; root length alone is insufficient (object_pool341–345). Canonical FORMAT must itself fit16KiB, or directory spelling must be constrained to prove it. Arbitrary control/quote/backslash escapes can defeat a root-only length argument. Ordinary Chinese characters are safe. FORMAT fields are version, directory, limits and domain (355–359), not identity hashes.

Rank-zero float64 typed reference length is109 bytes: dtype quoting5, shape[] length2, nbytes8 length1. NumPy scalar node length130; zero-dimensional ndarray node129; standalone envelope adds21. Both typed forms may share an object if header/content match, but every occurrence is a logical reference. Native float uses the atom path (713–743).

The successful atomic envelope is supported: only registries and intents are rewritten; snapshots/receipts are newly published, and existing plan/completion records are not rewritten by successful repeated queries. Call-registry upper298455 dominates old rewritten targets. Add it once plus8192 precheck margin (durability341–380,710,892,930). Failed temporary accumulation and wrapper/emergency artifacts remain outside this result.

Disposition: ordinary-record allowances accepted **conditional on explicit encoded-length/path/FORMAT premises and the listed wording repairs**. No lifecycle implementation review or execution admission was performed.
