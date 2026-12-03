# What the two search calendars guarantee

For the registered 16,384-visit run, the square schedule saves **9,600 to 12,672 challenger forecast/update pairs** against dense search with the same three-resident replacement policy and weight rule, for every label stream. It provides no search opportunity during three of the five recurring-signal intervals. Whether the corresponding feature had already earned a resident slot determines whether it can contribute predictions then. [Registered protocol and change dates](../prototype/PROTOCOL.md) · [Starting design](../../round_06/checks/turnover.md)

## Charged work on a realized roster

Use local visit numbers starting at one. Let $J$ be dictionary size, $K<J$ the number of residents at the start of a sweep, $B$ the slot length, and $C=JB$. The dense sweep starts at $s_r=1+Cr$ and the square sweep at $s_r=1+Cr^2$, both with $r=0,1,\ldots$. Feature $j$, numbered from zero in sweep order, has slot $[s_r+jB,s_r+(j+1)B-1]$. A review changes membership **after** the last label, so an executed full slot costs $B$ shadow forecasts, $B$ shadow updates, and one review. A partial executed slot through the reporting horizon costs the rows actually visited and has no closing review yet.

At cutoff $T$, put $w_j=\max(0,\min(B,T-s_r-jB+1))$. Let $A$ be the roster at sweep start, and let $E$ contain the members of $A$ evicted before their own slots. Because an expert can enter only at the end of its own slot, every initially absent feature stays absent until its slot. An initially present feature that leaves early also stays absent until its slot. The exact number of charged pairs in this sweep is consequently

$$
Q_r(T)=\sum_{j\notin A} w_j+\sum_{j\in E} w_j .
$$

In particular, a full sweep costs $B(J-K+|E|)$. Even a fixed-width bank can execute more than $J-K$ reviews in a sweep. A feature evicted after its slot adds no extra work until a later sweep. For a full sweep, $|E|$ is also bounded by the number of successful replacements in that sweep.

There is a sharp roster-only range even at a partial cutoff. Write $\ell$ for the number of consecutive residents starting at slot zero. The lower end is $\sum_{j\notin A}w_j$, attained by never replacing. The upper end is $\sum_{j\ge\ell}w_j$. Before the first missing feature there is no challenger that can evict a resident. From that first missing slot onward a valid replacement sequence evicts the next still-resident feature whose slot lies ahead, and repeats as necessary. This executes every remaining slot. These extrema are sharp over legal roster transitions. Likelihood data and the review margin constrain the realized transitions further. Under the repeatedly appendable rule, admissions leave $E$ empty, so the sweep-start roster determines this sweep's shadow work. All slots skip once the dictionary is fully resident. Under append-once, truncate the last searched sweep at the qualifying label, then charge zero shadow pairs thereafter. Its occupancy rises from three to four on the following forecast. Separately charge $\sum_{t=1}^T K_{t-}$ resident evaluations, where $K_{t-}$ is occupancy **before** the forecast on row $t$. An appending bank can increase this total after every successful review.

For the registered $J=16,K=3,B=64$, there are 16 complete dense sweeps and four complete square sweeps. Square sweeps occupy visits 1–1,024, 1,025–2,048, 4,097–5,120 and 9,217–10,240. Each full sweep costs 832–1,024 pairs. Armwise this gives 13,312–16,384 for dense and 3,328–4,096 for square. In a matched comparison the first **two** sweeps, data, and transitions coincide exactly. Cancel them before subtracting. The remaining 14 dense and two square sweeps give

$$
64(14\cdot13-2\cdot16)=9{,}600\ \le Q_d-Q_s\le\
64(14\cdot16-2\cdot13)=12{,}672 .
$$

Each replacement arm also incurs $3T=49,152$ resident forecast/update pairs. Those cancel in the difference. The interval bounds the work denominator; it supplies no sign or monetary value for the loss difference. A paired sweep log gives the exact denominator via the identity above. With many fixed routes, apply the identities to each route's local visit count and sum. Include upstream vector construction and routing separately if they already compute dormant features. Fewer shadow likelihoods then certify fewer expert evaluations even if raw feature construction costs are identical. Timing, allocated state, and warm selection have their own measurements.

## First clean opportunity for a particular feature

Suppose feature $j$ is continuously absent from a change on visit $t$ through the start of its first entirely post-change window. Put $x=\max(0,(t-1-jB)/C)$. The index of that window is $r=\lceil\sqrt{x}\rceil$ under square search and $r=\lceil x\rceil$ under dense search. The exact inclusive delay to its closing label is

$$
D_{\rm clean}=s_r+(j+1)B-t .
$$

If a window straddles onset, it can already earn admission at its close using mixed evidence. If the feature was resident at onset, it can issue a forecast using its learned state immediately. If it wins a fresh challenge, the first prediction using its new resident state is on the visit **after** the close. A loss comparison needs these distinctions and the subsequent labels.

Between consecutive slots for this feature, the number of entirely unprobed visits is $C(2r+1)-B$ on the square schedule, versus $C-B$ on the dense schedule. A change one visit after a square-slot start waits $C(2r+1)+B-1$ visits inclusive to the next fully fresh close. Thus the worst late clean-opportunity delay really can grow proportionally to $\sqrt{Ct}$ even though a continuously present detectable signal keeps getting fresh chances. After a terminal score horizon there may be no further scored opportunity.

## Registered intervals

The entries count fully contained windows **if the feature is dormant at its slot**. Delay is the number of visits from onset through the first such closing label. Ranges span all 16 possible slot positions. They do not depend on the hidden feature permutation or on observed losses.

| Signal and inclusive visits | Dense full windows | Dense first-close delay | Square full windows | Square first-close delay |
|---|---:|---:|---:|---:|
| Lasting A, 2,701–16,384 | 13–14 | 116–1,076 | 2 | $1460+64j$ |
| Recurring A, 2,701–5,437 | 2–3 | 116–1,076 | 1 | $1460+64j$ |
| Recurring B, 5,438–8,174 | 2–3 | 67–1,027 | 0 | — |
| Recurring C, 8,175–10,911 | 2–3 | 82–1,042 | 1 | $1106+64j$ |
| Recurring D, 10,912–13,648 | 2–3 | 97–1,057 | 0 | — |
| Returning A, 13,649–16,384 | 2–3 | 112–1,072 | 0 | — |

In a dense regime beginning partway through a slot, one particular feature also has a partially exposed window already underway. In phase order A, B, C, D, A, these slot IDs are 10, 4, 15, 10, 5. A last-label close can count as a full window yet leave zero later forecasts in that phase. In the square arm, the B interval falls wholly between complete sweeps. D and returning A see exactly the same unchanged roster, carried forward from visit 10,240. A prediction using returning A may reflect warm selection, a successful earlier challenge, or even an admission between A episodes. The absence of a return-phase admission alone does not distinguish those histories.

For a stand-alone counterexample, put a pulse on a dormant IID fair bit throughout visits 5,438–8,174 inclusive. At baseline $1/2$, set the label equal to this bit with probability $\eta>1/2$ and flip it otherwise. Draw the match indicator independently on each row. Conditional on the past, take the other accessible current predictors to be independent of the bit and the match indicator. The square arm never observes it through its shadow or resident heads on those **2,737** rows. Its accessible label/input law then agrees with the null of independent fair labels. Expected loss is at least $\log 2$ per row, while a predictor knowing the bit and its conditional law incurs binary entropy $h(\eta)$. The expected shortfall against this oracle is at least $2737[\log2-h(\eta)]$ nats. This is an information restriction on the scored predictor. A baseline or other head that uses the bit gives a different problem. The registered generator additionally retains its warm signal, so this stand-alone numerical formula is illustrative rather than an estimate for the study.

The registered generator gives a separate, model-specific information bound. Fix the concealed IDs and treat its draws as independent random draws. In any of the three wholly unprobed phases, condition on the target being absent at onset. Give the restricted predictor both the base logit and the warm anchor for free. Their sum $v$ takes values $-1.05,-0.25,0.25,1.05$ with equal probability, independently of the fresh target bit. Set $p_\pm(v)=\sigma(v\pm1.8)$ and $\bar p(v)=[p_+(v)+p_-(v)]/2$. Its expected per-row loss exceeds the fully informed oracle's by at least

$$
\frac14\sum_v\left[h(\bar p(v))-\frac{h(p_+(v))+h(p_-(v))}{2}\right]
=0.2597107654\ \text{nats}.
$$

This gives **710.83 nats** across 2,737 blind rows in B or D and **710.57 nats** across the 2,736-row return of A. The same bound applies after previous A experience if the current A bit is unavailable. A resident bit or an upstream baseline encoding it changes the information set. The bound is conditional on the blind roster and compares expected loss with a predictor that knows the conditional law. The measured dense arm also has to fit that law. A fixed list of pseudorandom replay outcomes has its own realized deviations.

The roster check enumerates every legal one-sweep replacement path for all ten two-resident rosters in a five-feature dictionary and verifies the extrema at every possible partial cutoff. The independent schedule check enumerates the registered slot offsets. [Roster checker](check_roster_bounds.py) · [Schedule checker](check_schedule.py)

~~~sh
python3 -B research/growth_coordination_20261120/round_07/theory/check_roster_bounds.py
~~~
