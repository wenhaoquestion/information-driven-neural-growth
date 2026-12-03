# RESUME07 HB04 metadata checkpoint

Verdict: **metadata_repair_checkpoint_verified**. The CU2 row now has credit `1` and pending `false`; the staged registry differs only in these two fields. All other 236 rows, six derived bindings and 207 frozen F16 payload hashes match. Registry partition remains **237 = 38 + 1 + 1 + 197**, with zero new proof credit.

The named administrative finding may be closed at this checkpoint. F17 remains active; its full package and future canonical state may still change. This is not CU1 proof acceptance or final F17 acceptance. No Lean, model, renderer replay, or canonical writes were performed.

Metadata manifest SHA-256: `86dcc5a84bb0560d9d0572508ad7f72e8a187f1908adb1e1d791f67c8c3c9dd9`. Current registry SHA-256: `5d101b4fd656ae2fa4c25295c41003fb21304393e734476541a0922cc9b1334e`. Preserved F16 manifest SHA-256: `5b0e0d1bed101b3362fe27ffe0bc23078316a522c3c758ab8af2a9fa53752545`.

Conservative charge: 30 command-seconds (cap 120), one thread. Exact checks, bindings and measured verification duration are in the sibling JSON.
