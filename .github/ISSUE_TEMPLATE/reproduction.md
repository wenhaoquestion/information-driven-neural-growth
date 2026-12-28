---
name: Reproduction discrepancy
about: Report the first mismatch and identify which conclusion depends on it.
title: "[Reproduction] "
---

<!-- Preserve both versions. Omit private paths, restricted data and unreleased results.
If disclosure would break a blind, contact the authorized lead privately. -->

## Reference
- Round, source commit, protocol and expected receipt or hash
- Claim at risk and downstream users of the result

## Smallest safe reproduction
- Exact revision, tool versions, command, seed, input versions and hashes
- Expected vs observed, including units, denominator and tolerance
- First divergent case or step, check logs or public-safe fixture

## Resolution
- Writer, checker, affected paths and proposed independent check
- What would resolve the discrepancy? If a repair is needed, give a new dated path and link the original.
