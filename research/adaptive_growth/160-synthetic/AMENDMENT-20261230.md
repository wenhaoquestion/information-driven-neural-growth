# Receipt key correction · December 30, 2026 Pacific

The [first receipt](seal-20261230-original.json) was pushed at [001b7cc7](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/001b7cc70d0670ed40c60040c38fc06e1d64014a). Running `forward.py` against that version stopped at the receipt comparison before scoring. JSON deserialization produced string keys for the three fit offsets. The generator used integers in memory.

The generator now uses string keys for these offsets. The [corrected receipt](seal.json) changes only the hash of the generator itself. Both receipts preserve identical decisions, transitions, fits, prices, input versions and protocol. No result was used to change a policy.

| Receipt | SHA-256 |
|---|---|
| Original | `eb1b9108db6d28711f9414242555437ffb2c529d574ac49ce38fdb902b77a5c3` |
| Corrected | `af4fafbf53f4f5f1ce498474cc01417296d9ccaf967fa83f79b77abd38e5cd30` |
