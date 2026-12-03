# What a single 64-visit challenge can certify

For a persistent signal with true offsets $(-2,+2)$, a fresh probe of the hidden coordinate succeeds with probability at least **0.99405585**. Subsequent reviews can still evict it. Under the model below, the joint probability of admission followed by eviction at any particular later review, with uninterrupted residence until that review, is at most **0.00064666**. Both bounds allow the competing calibrators' weights to depend on their past observations.

## Assumptions and score

Consider a single fixed route with baseline $1/2$, $J>B=4$ binary coordinates, and 64 independent visits per review. On each visit the bits are independently fair. Fix the hidden coordinate $H$ and set $Y=X_H$ with probability $p=\sigma(2)$, independently flipping it otherwise. Start the calculation when a **fresh** challenger for $H$ begins a block. This conditional model lets the warm ranking, prior reviews and null served heads have arbitrary histories. It differs from the registered simulation, which also varies the baseline and retains a warm signal. The very first challenger at commissioning copies its warmed side weights. Fresh uniform priors apply to later rotations. [Actual update and review](../prototype/cost_bank.py) · [Registered generator](../prototype/PROTOCOL.md)

Write $Q_0=2^{-64}$ for the fair probability of the block's realized labels. Let $K$ count matches with $X_H$, and let $Q_*$ be the true conditional label likelihood. Then $K\sim{\rm Binomial}(64,p)$ and

$$
Z(K)=\log(Q_*/Q_0)=K\log(2p)+(64-K)\log(2(1-p)).
$$

Given the full sequence of match indicators, $Y$ is still an IID fair sequence because $X_H$ is independently fair. Every nuisance bit is also IID fair and independent of these labels. Thus for any nuisance coordinate $j$ selected before the block, its normalized online head satisfies $\mathbb E[Q_j/Q_0\mid\text{past, match sequence}]=1$. The head may update throughout the block. The claim uses the nuisance head's forecast from its own bit and the constant baseline.

## Admission and repeat opportunities

The fresh challenger gives mass $1/25$ to the correct pair of side offsets, so $Q_H\ge Q_*/25$ on every block. Choose any one served feature $j$ from the block's starting state. Failure to win by a factor of ten against the weakest served head implies $Q_j>Q_H/10$. Define

$$
F(c)=\mathbb E\min(1,c e^{-Z(K)}).
$$

Conditional Markov bounds given the matches, followed by averaging over $K$, give a failure probability at most $F(250)=0.005944148624$. For a warmed rather than fresh probe the same argument uses $F(10/\pi)$, where $\pi$ is its starting mass on the correct pair. As long as $H$ remains unserved, rotating forward in cyclic feature-index order reaches it within $J$ block reviews. After $k$ fresh probes the probability of having failed every one is at most $F(250)^k$, by iterated conditioning. Starting at a rotation boundary after the warmed probe, $64Jk$ visits suffice for those $k$ opportunities unless an earlier one succeeds.

## Retention, prediction and resets

On a later review with $H$ still serving, let $\eta$ be its correct pair's posterior mass **at the beginning of that block**. Dropping $H$ requires a nuisance challenger to beat it by a factor of ten. Since $Q_H\ge\eta Q_*$ during the block, the conditional eviction probability is at most $F(1/(10\eta))$. The warm-history selection event can affect $\eta$ substantially.

For a bound over the whole admission attempt, run a prospective copy of $H$'s head from the fresh probe onward on every visit, even if the deployed scheduler rejects or evicts it. Its correct-pair mass after $t$ rows is $\eta_t=Q_*^{1:t}/(25Q_H^{1:t})$. The ratio $Q_H^{1:t}/Q_*^{1:t}$ is a unit-mean likelihood-ratio martingale given the starting history. The prospective mass equals the actual one whenever $H$ was admitted and continuously retained. At a fixed later block boundary the event of continued residence is known. Dropping its indicator from the conditional probability upper bound and using concavity of $F$ gives

$$
\Pr(\text{admitted, first evicted at this review}\mid\text{fresh probe start})
\le \mathbb E F(1/(10\eta_t))\le F(25/10)=0.000646659094 .
$$

For example, conditional on admission, the probability of eviction within the next 12 reviews is at most $12 F(2.5)/(1-F(250))<0.00781$. The averaging over the prospective trajectory precedes the final division by the probability of admission.

The probe contributes no served prediction until the visit after promotion. During uninterrupted residence, let $r$ count served-mixture intervals starting at admission and ending at a chosen horizon. Counting a new interval whenever another candidate replaces a served head gives the pathwise likelihood bound

$$
Q_{\rm adaptive,served}\ \ge\ 6^{-r}\,\eta_{\rm admission}\,Q_{\rm *,served}.
$$

Indeed each mixture restart puts $1/6$ on $H$, and $H$ retains its two calibrated side posteriors across those restarts. Their likelihoods telescope over the entire residence. Rejected reviews add no restart charge. This accounts for prediction after discovery. A deployment comparison also includes the search period, signals the fixed bank retained from warm-up, and intervals following any eviction.

## Permanent admission can fail with probability one

On any infinite uninterrupted residence, the two posteriors on $H$ would concentrate on the true offsets by the finite-grid strong law. Now consider a 64-row block with $Y$ alternating, $X_H=1-Y$ throughout, and all nuisance coordinates zero throughout. This pattern has strictly positive probability on every independent block. It occurs infinitely often almost surely. On these blocks a served nuisance head with any starting side weights earns at least $Q_0\exp[-64\log\cosh(1)]$, because its sole visited side sees 32 zeros and 32 ones. A fresh nuisance challenger earns at least $Q_0/5$ from offset zero alone. Along the proposed infinite residence, the informative head's block likelihood on these patterns would tend to $(1-p)^{64}$. This is strictly smaller than both the served nuisance lower bound and $Q_0/50$. The code therefore selects $H$ as the weakest head and evicts it at a sufficiently late occurrence, a contradiction. The fixed block length and fixed threshold allow eventual eviction even with a stationary signal. The bounded-horizon retention estimates above quantify a different event.

## Reproduce the finite probabilities

The computation sums 65 possible match counts. It needs only Python's standard library.

~~~python
from math import comb, exp, fsum, log

n = 64
p = 1 / (1 + exp(-2))

def failure_bound(c):
    terms = []
    for k in range(n + 1):
        z = k * log(2*p) + (n-k) * log(2*(1-p))
        probability = comb(n, k) * p**k * (1-p)**(n-k)
        terms.append(probability * min(1, c * exp(-z)))
    return fsum(terms)

miss = failure_bound(250)
evict = failure_bound(2.5)
print(f"{miss:.12f} {evict:.12f} {12*evict/(1-miss):.8f}")
~~~
