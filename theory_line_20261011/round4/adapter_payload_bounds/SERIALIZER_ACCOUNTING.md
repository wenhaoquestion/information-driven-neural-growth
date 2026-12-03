# Exact serializer recurrences and disk accounting

All sizes here are byte lengths of compact JSON without a trailing newline unless the source record grammar explicitly includes one. Let `q(s)` be the JSON-quoted UTF-8 byte length of a string, `J(v)` ordinary compact JSON length, `sep(n)=max(n-1,0)`, and `d(x)` the decimal digit count of a nonnegative integer. Typed snapshots use `ensure_ascii=False`; journal records use `ensure_ascii=True`. Natural snapshot keys and string values are ASCII. Ordinary path strings require a separate escaping bound.

## Typed trees

For tagged tree length M:

```
M(atom(v)) = 17 + J(v)
M(list(xs)) = 19 + sep(len(xs)) + sum M(x)
M(tuple(xs)) = 20 + sep(len(xs)) + sum M(x)
M(dict(k_i:v_i)) = 19 + sep(n) + sum (3 + q(k_i) + M(v_i))
snapshot_envelope(root) = 21 + M(root)
output_envelope(value,state) = 61 + M(value) + M(state)
```

Native nonfinite atom tags take 31 bytes for nan/inf and 32 for negative inf. The successful scalar bounds use 32 JSON bytes for every ordinary number and therefore dominate those lengths as well. Array contents are opaque raw typed bytes, including any array NaN/Inf on a failure path; they are never expanded into JSON numbers.

For shape `(d_1,...,d_r)` set `T=2+sep(r)+sum d(d_i)`. A typed array reference occupies

`Ref = 101 + q(dtype) + d(nbytes) + T`.

An array node is `20+Ref`; a NumPy-scalar node would be `21+Ref`. The actual persisted numerical schemas use arrays plus native Python scalars. Both actual dtype strings `<f8` and `<i8` have quoted length 5. The maximum array node has 136 bytes at shape `(48,6)` and nbytes=2304.

For a complete state, step and next ID having at most three digits,

```
state_envelope(h) = 2661 + 4*d(40h) + 6*d(8h) + 4*d(48h)
                         + 14*d(h) + d(step) + d(next_id)
```

The envelope is at most 2,737 bytes for h<=20 and 2,745 for h<=48. A state embedded inside another tree contributes 2,724 bytes at h=48, not another envelope. This distinction prevents charging extra envelopes per state.

The abstract grammar implementation in `derive_bounds.py` tracks bytes, tagged nodes, tagged depth, full-state occurrences, auxiliary array references, and residual bytes separately. Every before/output schema except the three large fit terminals has residual at most 9,100 bytes; a uniform **16,384-byte** residual allowance is used. The three terminals are built explicitly with maximum history/event/operation lengths. Widths and state multiplicities in the abstract schemas are independently enlarged, so not every abstract tree is jointly reachable; this is a safe upper bound. Actual call-position multiplicities determine the cohort sum.

With S=12,132 state occurrences, A=716 auxiliary references, N=1,579 calls, and terminal residuals R_i,

`snapshot_metadata <= 2724*S + 136*A + 16384*(2*N-3) + sum(R_i)`.

There are exactly two snapshots per successful call (before/output); the three fit outputs use their explicit terminal residual in place of the generic residual. Full-state and auxiliary contributions for those outputs are already included in S and A and are not added a second time. History/event/operation entries contribute metadata, not hidden state arrays.

## Content-addressed pack and admission log

Array object identity is determined by typed header plus exact content. Identical clones reuse the existing pack object even though their logical references remain distinct. The object header length is

`H = 41 + q(dtype) + d(nbytes) + T`.

The open record length is `220+H+d(offset)+d(seq)`; close is `289+d(seq)`. Thus each successful admission pair is `509+H+d(offset)+2*d(seq)`. At U<=11,555 and pack<=9,336,016, use H<=56, offset digits<=7 and sequence digits<=5. Each pair is at most **582 bytes**, and the full log is at most **6,725,010 bytes**. Object contents are appended to the pack only once. The largest pair easily fits the 16 KiB record limit.

## Ordinary JSON and inventories

For ordinary JSON:

```
J(list(xs)) = 2 + sep(n) + sum J(x)
J(dict(k_i:v_i)) = 2 + sep(n) + sum(q(k_i) + 1 + J(v_i))
```

The successful call/stage registry grammar is

`25 + sep(N) + sum(102 + q(name_i) + d(i))`.

Under safe ASCII names of at most 80 bytes, the call registry is bounded by 298,455 bytes. The computation uses the longest possible sequence digit count for every entry, rather than relying on the actual distribution. Stage names use the same generous bound with six entries.

With optional plan, the successful root contains `4*N + 2*S_stages + 9` logical files: before/output/intent/receipt per call, intent/receipt per stage, lock, cohort identity, two registries, plan, completion, and the three pool files. This is **6,337** files. Empty lock content contributes zero; directories and filesystem block/inode overhead are outside logical-byte accounting. Absence of the optional plan decreases the count by one.

The retained total sums pool FORMAT/pack/log, cohort identity, registries, optional plan, completion, all call files, and all stage files exactly once. `BOUNDS_v1.json.retained_terms` contains the numeric ledger. No generic per-record quota is substituted for this reachable structure census.

## Atomic rewrite peak

Suppose current retained size R already includes an old target of a bytes and an atomic rewrite first creates a temporary containing b bytes. The transient logical size is R+b; after successful replace it is R+b-a. Therefore a successful monotone-prefix journal is safely bounded by its final retained upper bound **plus the largest old rewritten target**, not plus the sum of every temporary ever created. The extra old target is at most 298,455 bytes here. An additional 8,192 bytes covers the source's conservative precheck margin.

`128,348,984 + 298,455 + 8,192 = 128,655,631` bytes.

Pool writes are append operations and have no second disk pack file in this path. Rewrites of an intent during numerical progress do not add snapshots. Failed atomic replacements may leave their temporary behind; that is a different failure inventory and is not silently counted as successful completion.
