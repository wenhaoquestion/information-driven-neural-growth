# Did admitting a pair improve the next forecasts on its route?

For the filtered dictionary with early rejection, accepting the pair reduced subsequent log loss in **2 of 11 admissions** and increased it in **9**, with no ties at the registered 10⁻⁹-nat tolerance. Across 37,223 follow-up forecasts, acceptance cost 1.333 nats more than letting the existing learner continue without the pair. The individual comparisons lasted from 505 to 16,197 same-route visits, with a median of 1,979. [Registered comparison](continuations_protocol.md)

The table gives cumulative differences in nats on each stream’s follow-up visits. A negative value favors the first policy named. The two branches started from the same state at each recorded admission and issued matching first forecasts. Both continued training all their existing coefficients. The accepting branch also trained the new pair from a zero coefficient. [Replay implementation](continuations.py)

| Archive | Admissions with lower / higher / tied loss on acceptance | Follow-up / scored visits | Accept − decline | Mixture − accept | Mixture − decline | Event records |
|---|---:|---:|---:|---:|---:|---|
| Fremont Bridge | 0 / 3 / 0 | 4,469 / 17,540 | +0.347 | −0.179 | +0.168 | [Fremont](continuations_seattle.json) |
| I-94 traffic | 1 / 0 / 0 | 6,184 / 23,084 | −0.210 | +0.100 | −0.111 | [I-94](continuations_i94.json) |
| Beijing PM2.5 | 0 / 4 / 0 | 24,487 / 39,724 | +1.717 | −0.963 | +0.754 | [Beijing](continuations_beijing.json) |
| Jersey City trips | 1 / 1 / 0 | 1,431 / 17,516 | −1.069 | +0.339 | −0.730 | [Jersey City](continuations_jc.json) |
| Italian CO | 0 / 1 / 0 | 652 / 4,414 | +0.549 | −0.312 | +0.237 | [Italian CO](continuations_air.json) |
| **Total** | **2 / 9 / 0** | **37,223 / 102,278** | **+1.333** | **−1.015** | **+0.318** | |

Beijing contributed the largest excess loss, with all four admissions increasing loss. Jersey City illustrates why the sign counts and magnitudes matter separately. Its first admission saved 1.273 nats over 505 visits, while its second cost 0.204 nats over 926 visits. All three admissions on the newly introduced Fremont series increased loss. [Beijing events](continuations_beijing.json) · [Jersey City events](continuations_jc.json) · [Fremont events](continuations_seattle.json)

The episode mixture began with equal probability on accept and decline, forecast from their current likelihood weights, and revised those weights after each label. Its cumulative loss also follows from the arithmetic mean of the branches’ whole-episode likelihoods. On the filtered-early episodes it recovered 1.015 nats relative to accepting every recorded pair and still cost 0.318 nats more than declining each one. This required retaining and updating a second learner on every follow-up visit. [Mixture definition and endpoint check](continuations.py)

For the other search policies, accept minus decline totaled **+0.402 nats** for raw 64 (4 lower, 5 higher, 43,199 visits), **+1.138** for raw early (3 lower, 6 higher, 37,945 visits) and **+0.441** for filtered 64 (3 lower, 7 higher, 34,846 visits). Each policy generates its own admission dates and follow-up exposure. Comparisons stop after the closing label of the next recorded admission on that route or at stream end. At the next admission, both learners restart from the realized accepting history. The contrasts therefore estimate local consequences at observed gates. A policy that routinely declines or mixes could produce different future admissions and outcomes. [Episode boundaries and scope](continuations_protocol.md)
