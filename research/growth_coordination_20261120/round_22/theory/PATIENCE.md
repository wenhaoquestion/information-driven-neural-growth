# What an early split closure can lose

In a fixed four-release review on the registered offset grid, the matched parent test admitted a true split with probability **.717409**. Requiring the same two hurdles but giving a split more time raised that probability to **.950090**. When the fitted parent was true, the same change raised false split admissions from **.024149 to .030754** and postponed some correct parent updates. The unguarded rule admitted the false split with probability .197807. [Registered decisions](../BRIEF.md) · [Independent finite calculation](check_patience.py)

## Three rules on one common evidence stream

At used look k write W=g(T,I), F=g(P,I) and D=g(T,P). Because the three functions use the same A readings and issue-specific bases, W=F+D at every look. Let a=ln 20 and b=ln 10. The registered unguarded and parent-tested rules share close J, the first look with W≥a or W≤−a, or the fourth look. At J the unguarded rule chooses T when W≥a. The matched rule chooses T when W≥a and D≥b. Both otherwise choose P when F≥a and I in the remaining cases.

For this analysis define a **patient** comparator with close K at the first simultaneous W≥a and D≥b, the first W≤−a, or look four. It keeps I in service while waiting. At K it uses the same parent-tested disposition, including the parent fallback. This comparator is an analytical alternative. It was not one of the registered deployments.

Pathwise J≤K. Every matched T is also a patient T at the same look. Recovery of an additional T occurs precisely when J<4, W_J≥a, D_J<b and a later look through four first reaches both upper conditions before the lower boundary. Both inequalities must hold on that same later look. Earlier evidence against I can disappear before evidence against P accumulates. If P=I, then F=0 and D=W, so the dispositions and close times all agree. If T=P, D=0 throughout and the parent-tested branch cannot promote T. A fully empty release consumes a look. At terminal release a qualified disposition has no future service, and administrative exhaustion before a boundary or the fourth release supplies no authority for a fallback.

## A reachable single-review comparison

Fix the synthetic base at H=V=+1, giving native A-busy probability .66668149. Each issue has 32 hours in each X child, 24 with a known A in each child and the remaining eight withheld. The inputs and this visibility pattern are fixed for the example. Take I at offset 0, P at +.5 and T at offsets (0,+1.5). Their low/high child probabilities are (.666681,.666681), (.767315,.767315) and (.666681,.899638). One four-block history with 64 low-child successes and 86 high-child successes among 96 known A values per child gives these exact grid optima, P for an unsplit refit and T for the split. With other predicates constant, X is the only eligible splitting location. This conditions on one open review and uses no registered seed paths.

Suppose the first release has **19 and 22 successes** in the low and high child. Its (W,F,D) is (4.1923,3.2481,.9442). Unguarded chooses T and matched chooses P. Three possible continuations illustrate what the extra time buys.

| Later known successes per child | Patient disposition | Effect |
|---|---|---|
| (16,22) at look 2 | T at 2 | W=8.3847 and D=3.3885. Under true T the split saves 2.7138 nats/64 over P on future panels. |
| (18,18) at each remaining look | P at 4 | W=−1.2307, F=5.4924, D=−6.7231 at expiry. Under true P the matched test screened a nuisance split costing 3.1306 nats/64 and could serve P three issues earlier than patient. |
| (9,18) at each remaining look | I at 4 | At 2, D=2.8885 while W has fallen to 2.3847. Treating the first look’s W crossing as permanent would incorrectly promote T. |

Every finite label sequence here has positive probability under each of I, P and T. The designation “useful” or “nuisance” comes from specifying the true law for fresh service.

## Exact finite distribution

For each simple truth, the 24 known A outcomes in each child are independent Bernoulli draws with that child’s true rate. The checker convolves the two binomial count distributions at each release. Its live state retains both cumulative success counts and, if the matched rules have already closed, their dispositions and close time. It therefore prices the **same possible continuation** under all three rules. The following are finite sums evaluated in floating point. Exhaustive short paths check the recurrence, including divergent closes.

| True law | Rule | Keep I | Choose P | Choose T | Mean used releases |
|---|---|---:|---:|---:|---:|
| I | Unguarded | .989091 | .003157 | .007752 | 1.3350 |
| I | Matched | .990815 | .004783 | .004401 | 1.3350 |
| I | Patient | .991805 | .003658 | .004537 | 1.3409 |
| P | Unguarded | .553561 | .248632 | .197807 | 2.2146 |
| P | Matched | .573272 | .402579 | .024149 | 2.2146 |
| P | Patient | .563409 | .405837 | .030754 | 2.4918 |
| T | Unguarded | .011338 | .000786 | .987876 | 1.5324 |
| T | Matched | .113582 | .169009 | .717409 | 1.5324 |
| T | Patient | .014561 | .035349 | .950090 | 1.8721 |

Under T the matched hurdle diverts .270467 of all opened reviews, or 27.38% of the unguarded T choices. Patient restores .232681 of all reviews, comprising .095484 from matched I and .137197 from matched P. Under P the matched hurdle diverts .173657 of all opened reviews, or 87.79% of the unguarded T choices, while patient later promotes .006605 of all reviews that matched had screened. Some fallback dispositions also change I→P or P→I, so an increase in structural promotion alone does not determine expected service loss.

## Cost of continuing while I serves

Consider a continuing deployment with only this one review and frozen dispositions afterward. If the origin is t and release lag is L, a decision after j looks can first serve at t+j−1+L. When K>J, there are K−J intervening issue panels where patient still serves I and matched serves its choice M. The first common panel after both decisions compares patient’s final choice C with M. Each service panel again has 32 hours in each child. Define R_X as the known-law expected Bernoulli loss on all 64 original hours for choice X. The extra waiting cost is E[(K−J)(R_I−R_M)]. The continuing difference per common fresh panel is E[R_C−R_M]. Positive values mean patient costs more. These expectations use fixed laws and prospective issues, without scoring the earlier selecting labels as future service.

| True law | R_I / R_P / R_T, nats per 64 | Extra waiting cost | Difference per common fresh panel | Through first common panel |
|---|---|---:|---:|---:|
| I | 40.7362 / 42.4050 / 47.1458 | −.00464 | −.00101 | −.00565 |
| P | 36.2716 / 34.7200 / 37.8506 | +.36030 | +.00538 | +.36568 |
| T | 35.5686 / 33.5100 / 30.7962 | +.44471 | −.83530 | −.39059 |

The waiting-cost identity uses predictability at each **service** issue. For issue s let h=s−t+1−L be its latest available look. On {J≤h<K}, both that event and the matched choice M are known before outcomes on s. Under the stationary law with independent panels the expected contrast contributed by that issue is E[1{J≤h<K}(R_I−R_M)]. Summing over service issues gives K−J such indicators on each path. Conditioning on the eventual close time K before pricing every earlier waiting panel can give a different, biased answer. A changing conditional risk requires the sum of the issue-specific contrasts.

Under T the expected gain on the first common fresh panel pays back the extra waiting in this example. Under P, prompt service of a qualified unsplit refit is valuable and patience costs more even after both have acted. Future changes of law, intervening searches and terminal decisions can change this accounting. The checker prints the complete paired disposition matrix and all three witness paths.

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_22/theory/check_patience.py
~~~
