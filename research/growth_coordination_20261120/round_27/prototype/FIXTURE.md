# Registered allocation fixtures

All probabilities, row order, sizes, and the fixed random generator for the small panels are recorded in `allocator_fixture.json`. These inputs were written before any native R27 output or empirical access. All three stress issues have 64 intended hours, K=6, a bank probability of 0.5 on every hour, and a budget of 6 log(21/20).

| Issue | Grown A forecast in original hour order | Generating A probability |
|---|---|---|
| Near-uniform | Repeat (0.783, 0.216, 0.785, 0.218) sixteen times | Same as the grown forecast |
| Rare aligned | 0.995 on hour 0; 0.535 on each of hours 1–63 | Same as the grown forecast |
| Rare reversed | Identical to rare aligned | 0.005 on hour 0; 0.465 on each other hour |

The near-uniform issue tests whether equal hourly caps already solve the shared problem. The rare issues test what happens when the intended trade concentrates on one hour and its valuation is respectively correct or reversed. The two latter issues must produce identical deployable forecasts. Their known-law optimizations are assessed separately.

The small corpus includes full feasibility, identity, K=1, K=N, exact and nearly tied adverse directions, varying bank probabilities and both sides of a representable budget boundary. On small panels the independent benchmark expresses each K-subset as an explicit linear risk inequality and minimizes the separable objective. A supporting-hyperplane lower bound independently certifies each feasible answer. Every emitted forecast is priced on both binary outcomes and compared to the exact top-K risk allowance. Independent tests also cover invalid external calls and interior probabilities close to the binary64 endpoints.
