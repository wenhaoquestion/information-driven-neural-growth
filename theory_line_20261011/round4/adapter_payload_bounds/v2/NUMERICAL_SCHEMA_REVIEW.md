# R04-E05-PAYLOAD-THEORY-02 numerical schema review

Disposition: **PASS for the corrected numerical source-to-expression census, under the stated successful one-seed natural-workload premises.** The reviewed v2 script has not been executed by this reviewer. Its corrected assertions are supported by manual source derivation. Existing v1 report/census/premise prose still needs the acknowledged v2 corrections before final publication. This is neither execution clearance nor a failure-payload, complete-harness, runtime, memory, or filesystem-allocation certificate.

CONTROL was active with RESUME02 at the read guard; no active workspace/control STOP or STOP.json was present. Work consisted of text inspection, SHA-256 commands, manual reasoning, and this report. No target import, arithmetic script, numerical test, array/model/data payload, or learner execution occurred. Only this review file was written.

## Exact reviewed bindings

Paths below are relative to `theory_line_20261011/round4/adapter_payload_bounds/`.

| File | SHA-256 |
|---|---|
| `v2/derive_bounds.py` | `51a3e514dc148cabe60cdee5e69d9d2ded06d04395bee861eb9669d7bdd550a1` |
| `source/MANIFEST_v1.json` | `9259c3d6ecd0c4dcaabece7a635498b3648cee31ddebc4e42cf4a5334d1a20d6` |
| `INTAKE.json` | `6ae123f89b79511e6b02a108d15b58f7c5522c7a0c6c937dbb94b9ca5febe5d5` |
| `source/numerics.py` | `1842400e32cb01fd341d08b8682bd57125fb148bd34c6df101b672f032c12512` |
| `source/engine.py` | `660c1338de620185c0b56c47dffe844aee3c0be44492261e4b5125bccf000b61` |
| `source/synthetic.py` | `074cea10cce356ed6e724b84421bd0955c214ec47bdfef005af5614ed013f962` |
| `source/object_pool.py` | `c4eb2e0739921bd9c1c015ca667f81448557b233c9582a3d944909d8492ab7d1` |
| `PAYLOAD_CENSUS.md` (old-number draft) | `1c049c9f1e991bfa75423054f0b0ea80b570ce01f5112a85e3c96b36082e13d0` |
| `METADATA_AND_PREMISES.md` (old-number draft) | `0e49e93bfaaee8e40d7fe53ecf9e2c44c2859a745fcfbfb6782938bd25ee0eed` |
| `REPORT.md` (old-number draft; fixes seeds 91/17) | `14d654d7e0a76e6376beec52bfab6f2c25dd988f5a28bb55886bfeb7957906de` |

The manifest hash is checked against the expected identity; this review does not claim a new verification of every manifest payload. Numerical and engine source clauses were checked directly. The script hash was repeated after the source inspection and remained unchanged.

## Tolerance correction and its two occurrences

`numerics.py:589–598` explicitly converts ranking scale and minimum adjacent gap to native `float`, but not tolerance. The expression `max(1e-12, 128 * np.finfo(np.float64).eps * (d+h+c+1) * scale)` can yield a native float or a NumPy float64 scalar. `object_pool.py:713–739` checks `np.generic` before native atoms and encodes that scalar as a typed reference, with dtype `<f8` on the bound platform, shape `()`, and eight raw bytes.

The scalar reference dictionary has 109 canonical JSON bytes: a 64-hex ID, five-byte quoted dtype, one-digit nbytes, empty shape, keys and punctuation. The enclosing `{"t":"scalar","ref":...}` adds 21 bytes, giving **130 bytes**. The native finite-float atom is at most the script's 49-byte allowance. The corrected `typed_scalar()` at v2 lines 77–82 therefore uses valid independent upper components: size 130, auxiliary references 1, native residual 49. These component maxima need not occur together; their use can overcount but cannot underestimate either branch. The earlier residual-zero concern is resolved.

The engine executes at most 24 ranking events. Each tolerance first occurs in the ranking call's returned metadata (`engine.py:263–268`). The same metadata is stored in one event record (`296–299`) and appears once more in the screened fit terminal (`345–352`). Fitting context contains only current/best/alternatives; checkpoint records and operation-ledger entries do not contain events. Cohort certification returns only labels/status/booleans (`393–398`), and utilities exclude screened fits (`415–416`). Thus there are at most **24 distinct tolerance objects, 192 raw bytes, and 48 additional retained logical typed references**. Re-reading or validating existing metadata is not another retained occurrence. Progress rewrites the intent only; it does not create another context snapshot.

Object identity includes the typed header and bytes (`object_pool.py:719–725`), so a shape-`()` scalar must not be assumed to share identity with a shape-`(2,)` loss vector. Equal tolerances across events may deduplicate, but no such equality is used. Within an event the terminal reuses the returned value without modifying its dtype/shape/content, so two retained references need at most one new object.

The screened terminal now contains 18 state-array references, one development-loss reference, and at most 24 typed tolerance references: **25 auxiliary and 43 total typed references**, as asserted at v2 lines 216–217. Candidate and scratch terminals retain 19. The maximum single-snapshot count remains the shortlist's **163**; a maximal ranking output needs only 128, including its baseline and tolerance.

## Complete successful return audit

| Source return | Scalar conversion / typed content | Census treatment |
|---|---|---|
| State constructors/copies, `numerics.py:76–143,188–266` | Four groups of four arrays; IDs/born arrays. Constructor step/next_id are native integers and remain so under this engine. | 18 arrays per full state; clocks at most three decimal digits. |
| `batches:275–279` | One int64 `(2,)` permutation slice. | One typed reference per stream; only two possible distinct typed contents. |
| `train_epoch:396–422`, `_adam:393` | Native integer updates/clipped counts; `_adam` uses `int(...)`. | No auxiliary typed output. |
| `gate:313–320`, `shared_metrics:323–332` | Losses remain float64 `(2,)`; CE and accuracy use explicit `float`. | One loss reference; remaining fields native atoms. |
| `proposal:425–453` | Outgoing matrix float64 `(k,6)`; singular values use `tolist()`, scale uses `float`, event passes `_integer`; digest and booleans native. | One proposal object; five native singular-value floats at d=5,c=6. |
| `norms:456–463` | Float64 `(h,)`. | One object for each of at most three candidate deletion-norm calls. |
| `_paired:482–490`, selectors `493–534` | Mean/SE/CE explicitly converted to `float`; eligibility explicitly `bool`; row width/order native from engine. | Existing row state and gate-loss vector; no new typed scalar or loss array. |
| Rank and fallback `537–602` | Scores explicitly `float`, index/ID explicitly `int`; metadata integers from native lengths/arguments; booleans/literals native; minimum gap explicitly `float` or None. Tolerance is the sole remaining native/NumPy scalar union. | Baseline loss plus possible typed tolerance; intermediate fallback states/losses are not returned on success. |
| Engine checkpoint `160–173` | Native CE/accuracy; comparison gives native bool; step explicitly `int`; digest string. | The local checkpoint loss vector is discarded, not persisted. |
| Engine decision/shortlist `191–197,245–247,281–287` | Native integers and lists; screened count explicitly `int`; midpoint score combines native CE and width. | No additional typed scalar. |
| Engine utility `479–493` | Endpoint CEs and their differences are native floats; ID/born explicitly `int`; counts/work native. | No typed value per endpoint/unit row. |
| Fixture specification, `synthetic.py:26–29,48–58` | Constructor seed native `int`, native dimensions/counts, digest/provenance strings. | Input/label arrays are not placed in numerical callback returns. |

The audit found no further successful persisted NumPy scalar or array producer omitted from the corrected expression map. This statement excludes arbitrary externally injected valid-looking state mappings, arbitrary contexts, exception capture and future wrapper payloads.

## Source-derived call and occurrence sums

The per-call state pairs in the draft census remain sound. The common fit calls contribute 132 state occurrences: initialization 2, initial checkpoint 4, later checkpoints 24*5, restore 5, terminal 1. Scratch's 120 stream/train pairs add 960, giving 1,092.

A maximal admitted candidate event contributes 95 state occurrences, replacing the ordinary two-epoch contribution 16. Six such replacements give `1092 + 6*(95-16) = 1566`. Its auxiliary-reference count is `122 + 6*4 = 146`.

A maximal screened event contributes 311 state occurrences, again replacing 16; `1092 + 24*(311-16) = 8172`. Its corrected auxiliary count is `24*13 + 72 + 2 + 24 = 410`: 13 per event including ranking tolerance, 72 ordinary streams, restore and terminal development losses, and 24 terminal tolerance repetitions. The old 362 becomes 410 without changing state occurrences or numerical calls.

Each h-unit utility contributes `31*(h+1)` state occurrences and `3+2h` auxiliary references. At h=20 these are 651 and 43. The internal cohort certificate contributes no typed references.

| Procedure | Calls | State occurrences | Auxiliary typed references | Total typed references |
|---|---:|---:|---:|---:|
| Candidate | 322 | 1,566 | 146 | 28,334 |
| Screened | 772 | 8,172 | 410 | 147,506 |
| Scratch | 268 | 1,092 | 122 | 19,778 |
| Candidate utility | 108 | 651 | 43 | 11,761 |
| Scratch utility | 108 | 651 | 43 | 11,761 |
| Cohort certificate | 1 | 0 | 0 | 0 |
| Upper total | **1,579** | **12,132** | **764** | **219,140** |

Thus v2 lines 224–232 correctly retain S=12,132 and use A=764 and `18*S+A=219140`. These are independent upper counts, not a claim that all maxima are attained simultaneously.

## Distinct content and raw-byte sum

Every complete state has `B(h)=400h+192` raw bytes. Training can change 16 p/m/v/age arrays, at most `384h+192` bytes, while leaving IDs/born unchanged. Structural edits can change 12 non-c group arrays and IDs/born, at most `400*target_width` bytes. The four six-element c arrays are exact copies. Clone/checkpoint/restore alone preserve typed content and need no new object. These equalities follow from source operations and do not assume favorable numerical outcomes.

The v2 rows at 233–247 cover 132 candidate, 240 screened, 120 scratch and 84 utility updates; 6 candidate, 96 screened and 40 utility structural edits; three initial states; proposals, norms, baselines, tolerance scalars, retained losses and permutations. The 241 retained gate/development vectors are `12 + 144 + 82 + 3`. Checkpoint-local loss vectors and fallback-local intermediates do not enter successful snapshots. Selection and terminal reuse does not create new content. The two-permutation bound is a finite exhaustive content argument for int64 permutations of two elements, not an empirical equality assumption.

Manual addition of those rows gives **11,579 possible distinct typed objects and 9,336,208 raw pool bytes**. All raw producer sizes and the unchanged maximum individual array size 2,304 bytes remain valid. The corrected object upper bound is below the proposed 12,288 capacity; it does not prove that the default 8,192 would actually be exhausted.

## Containers, scalar premises, and publication corrections

The v2 history schema uses the exact seven engine keys. Its candidate-event schema includes both paired fields even on refusal, safely bounding the shorter refusal variant. The screened schema includes rank metadata even when rank is None and two survivor orders even when fewer survive. The minimum-gap float envelope dominates None. Candidate/screened/scratch operation counts 321/771/267 exclude their subsequently emitted terminal call, as the engine does. The new typed-scalar leaf leaves tagged-node counts and depths unchanged; the terminal and rank encoded sizes increase. The union model retains the native-float residual, so the separate aggregate residual allowance is conservative.

`REPORT.md:11` fixes generator seed 91 and model seed 17. With those fixed inputs, source-generated labels fit the smaller explicit string bounds, natural state clocks fit three digits, and native finite binary64 outputs fit the conservative 32-character JSON allowance. Source acceptance of arbitrary large seed integers does not establish that bound for other callers. The v2 scalar lemma correctly separates accumulated work below 10^15 from the default caller cap equal to 10^15. External path/config/counter/timing bounds remain explicit harness premises, outside this numerical review.

Before publishing the v2 package, update the already acknowledged draft documents: add rank-tolerance typed scalar content; describe screened terminal 43 typed references rather than presenting 19 arrays as the whole typed payload; use screened auxiliary 410, total auxiliary 764 and total typed references 219,140; add the 24 objects/192 bytes; replace 11,555/9,336,016 by 11,579/9,336,208; distinguish native float atoms from the tolerance union; correct strict default-cap wording and use “at most 1,579 calls.” Derived byte totals must come from the subsequent authorized v2 certificate, not the superseded v1 result.

No numerical census blocker remains in the reviewed v2 script. Failure-state captures, emergency/supervisor reserves, ordinary journal grammar, source/file/path allowances and eventual execution admission retain their separate review obligations.
