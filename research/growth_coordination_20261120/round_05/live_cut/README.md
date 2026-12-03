# What does capacity added after the first real issue buy?

The companion forecasts keep every route and predictive bank present at the first prospective issuance. Each later receipt can update FTRL, bank posteriors and existing gate weights. The cap prevents further splits. The registered secondary comparison is primary local growing-bank loss minus companion loss on the same 2,160 prospective target hours. [Secondary protocol](PROTOCOL.md) · [Registration timestamp and hashes](registration.json)

**December is a control month.** Registration was sealed on November 20, 2026 at 23:13:35 Pacific, about ten seconds after the six-arm panel was issued. The companion was issued at 23:15:21 Pacific from the same 17,516 hours through October 2026. Six leaves were active at that point, compared with five at the historical cut. All 744 companion probabilities exactly equal the primary local forecast. In 186 hours they differ by more than 1e−12 from the historical fixed-bank arm. December's paired loss difference is necessarily zero for any complete label sequence. Its labels are pending. [Companion issue](state/issues/2026-12.json) · [File SHA-256 receipt](state/issues/2026-12.json.receipt.json) · [Primary issue](../trial/state/issues/2026-12.json)

**Later checks.** Run the companion immediately after the existing primary check. It reads only sealed local primary receipts. Each later panel must extend December's exact source-version prefix. It reconstructs the December model, caps it and then learns on the additional primary training hours. Publication enforces the same issue window, records its own UTC timestamp and SHA-256, and adds each file once. Settlement uses the first primary settlement's pinned archive and the immutable pair of forecast panels. Missing issues remain in the coverage record. Run from the repository root.

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_05/live_cut/run.py check
.venv/bin/python -B research/growth_coordination_20261120/round_05/live_cut/run.py status
.venv/bin/python -B research/growth_coordination_20261120/round_05/live_cut/verify_live_cut.py
~~~

**Verification.** On a deterministic stream, the uncapped model went from two to four leaves while the capped clone kept two. All three existing predictive banks and the existing gate odds updated on the capped path. On a reconstructed December state, 719 synthetic subsequent hourly labels changed the FTRL and gate weights while width stayed at six. A temporary full-driver replay also issued 744 January pairs with the registered October fallback when November was unavailable. In a separate disposable settlement with synthetic December outcomes and a revision, the secondary comparison used the first primary labels, returned zero for all 744 December pairs and kept the incomplete horizon explicit. None of the fixture outcomes entered the trial ledger. [Model checks](verify_live_cut.py) · [Primary driver audit](../checks/ISSUE_SETTLEMENT_AUDIT.md)
