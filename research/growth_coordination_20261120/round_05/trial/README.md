# Prospective Jersey City shadow trial

The trial forecasts the probability of at least 40 qualifying published starts in each eligible New York hour. The three monthly panels cover 2,160 hours from December 2026 through February 2027. The incumbent is the fixed one-step bank. The primary comparison is the sum of local-bank log loss minus fixed-bank log loss over all three months, in nats. A negative difference favors the local bank. [Registered protocol](PROTOCOL.md) · [Registration receipt](protocol_lock.json)

**December was issued November 21, 2026 at 07:13:26 UTC** (November 20 at 23:13:26 Pacific). The panel covers every December hour, with 4,464 probabilities from 17,516 training hours through October 31. It used the intended cutoff in full. A second implementation reproduced all six arms within 1.75 × 10⁻¹³. Two subsequent lead checks preserved the ledger and the complete set of 126 state files byte for byte, including their modification times. At issuance, coverage was 744 hours issued and zero scored. [Sealed December panel](state/issues/2026-12.json) · [SHA-256 receipt](state/issues/2026-12.json.receipt.json) · [Validation and next dates](verification.json)

## Existing hourly lead check

Run from the project root using its existing Python environment.

```sh
.venv/bin/python -B research/growth_coordination_20261120/round_05/trial/run.py check
```

The command uses the current system time. It verifies an existing issue, attempts release only in the registered window, and checks a target's exact official listing only after its final hour ends. Repeating it during an unchanged pre-target interval reuses the same issue and check receipt. An eligible source absence or validation failure gets a dated check receipt. The command also records a missed issue permanently if its deadline passes.

| Next scheduled work after the December issue | Earliest existing check | Source rule |
|---|---|---|
| Issue January's 744 hourly forecasts | December 20, 2026 at 00:00 Pacific (08:00 UTC) | Include November 2026 only if valid and available. Deadline January 1 at 00:00 New York. |
| Check December outcomes | January 1, 2027 at 00:00 New York (05:00 UTC) | Settle the sealed December ledger when the operator makes a valid archive available. |
| Issue February's 672 hourly forecasts | January 20, 2027 at 00:00 Pacific (08:00 UTC) | Include December 2026 only if valid and available. Deadline February 1 at 00:00 New York. |
| Check January and February outcomes | February 1 and March 1, respectively, at 00:00 New York (05:00 UTC) | The first validated version for each month supplies primary outcomes. |

### Inspect the trial

```sh
.venv/bin/python -B research/growth_coordination_20261120/round_05/trial/run.py status
.venv/bin/python -B research/growth_coordination_20261120/round_05/trial/verify.py --month 2026-12
```

`status` verifies local ledger records and reports each month's expected, issued and missed hours, available primary results, observed totals and the complete-window endpoint. A null total means no eligible hours have been scored. Partial results use the observed denominator. Once all hours settle, the complete-window field contains the registered contrast. Inspect each month's primary or supplementary, source-hash-named settlement under `state/settlements/YYYY-MM/` for the six losses, paired contrasts, threshold decisions, error costs and exact issue digest.

The same driver has `issue --month YYYY-MM` and `settle --month YYYY-MM` for a single registered month. Those commands enforce the same release windows. To audit training again from the cached operator ZIPs, add `--raw-cache /tmp/growth-jc-shadow-source` to the verifier. The raw cache is disposable. The durable state retains the exact hourly inputs, source version receipts and forecast panels needed to reconstruct the forecasts.

## Evidence

- [December forecast ledger](state/issues/2026-12.json) · [Exact file SHA-256 and size](state/issues/2026-12.json.receipt.json) · [First-issue verification](verification.json)
- [24-month source manifest](state/initial_training_manifest.json) · [Independent recount](state/initial_raw_verification.json) · [Source provenance](PROVENANCE.md)
- [Six-arm model and training contract](../model/API.md) · [Independent forecast reconstruction and synthetic scoring checks](verify.py) · [End-to-end driver fixtures](test_driver.py)

Each forecast record contains a single UTC issuance time and 744 or 672 rows of full-precision probabilities. The source manifest and code fingerprints accompany those rows. Stored primary and revision records carry self-checksums plus detached file digests. The timestamp is a local system-clock receipt.
