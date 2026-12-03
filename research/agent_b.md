# Independent exploration B: irreversible representation growth

Both `RESEARCH_TASK_EN.md` and `RESEARCH_INPUTS_EN.md` were read in full before exploration. No scientific model was inherited from older work.

## STRONGER SHANNON CORE (agent C's improvement, independently proved here)

The original construction below is valid, but this revised parameterization removes its baseline-risk limitation and should be the manuscript's Shannon centerpiece. Keep the general-generator extension in its separate, excess-risk scope.

Set

    w=exp(-L), epsilon=w^2=exp(-2L),
    delta=sqrt(log(2)/L), c=(1-2w)/2,

with the same four masses and conditional label probabilities as below. Let R(P)=H(Y|P(X)) be TOTAL Bayes logarithmic loss and let R_k^* minimize it among k-cell deterministic partitions. Let rho_L^R be the minimum over complete hierarchies of max{R(H_2)/R_2^*,R(H_3)/R_3^*}. Then

    rho_L^R / sqrt(L) -> 1/(2 sqrt(log(2))).

Thus the unbounded factor applies to total predictive loss as well as residual excess loss. The absolute risks still vanish, and no lower bound on fixed-scale absolute damage is claimed.

### Full proof of the strengthened asymptotics

Use the same six cluster-cost definitions a,b,r,q,t,u below, but with epsilon=w^2. For small x>0,

    h(x)=x log(1/x)+x+O(x^2).

This follows by Taylor expansion of -(1-x)log(1-x) at zero, with a remainder bounded uniformly by x^2 for 0<x<=1/2. Here delta is of order L^(-1/2), so log(1/delta)=O(log L)=o(L).

For the near pair, c+w=1/2 EXACTLY, and its centroid is

    m=2w delta+(1-2w)w^2=2w delta+O(w^2).

The entropy derivative h'(x)=log((1-x)/x) is O(L) between 2w delta and m. The mean-value theorem therefore gives h(m)=h(2w delta)+O(w^2 L). Consequently

    a=(1/2)h(m)-c h(w^2)-w h(delta)
     =w delta[L-log(2 delta)+1]-w h(delta)+O(w^2 L)
     =w delta(L-log(2))+O(w delta^2+w^2 L)
     ~w delta L.

The term c h(w^2)=O(w^2 L) has been absorbed into the error. The displayed cancellation uses h(delta)=delta log(1/delta)+delta+O(delta^2). Replacing delta by 1-delta in the centroid, and using h(1-delta)=h(delta), gives b~wL directly.

The rare-pair cost is unchanged algebraically:

    r=2w(log(2)-h(delta))~2w log(2).

For t, the total triple mass is c+2w=(1+2w)/2, and the total mass of positive labels in it is z=cw^2+w=w+O(w^2). Thus

    (c+2w)h(z/(c+2w))
      =z[log((c+2w)/z)+1]+O(z^2/(c+2w))
      =w[L-log(2)+1]+O(w^2 L).

Subtracting c h(w^2)+2w h(delta) yields

    t=wL+w[1-log(2)-2h(delta)]+O(w^2 L)~wL.

As before, q->log(2) and u->log(2). The latter follows from q<=u<=q+w log(2), using a KL-to-Bernoulli(1/2) upper bound for the extra merged rare point.

The six asymptotics are therefore exactly the same as those used in the finite enumeration below, so D_2^*=2a, D_3^*=r for all sufficiently large L. The common irreducible Bayes loss is now

    B0=H(Y|X)=2c h(w^2)+2w h(delta)=o(w).

In particular B0/r->0. The optimal deterministic two-cell partition is AU|VB; the optimal three-cell partition is A|UV|B. The EXACT eventual best hierarchy factor for TOTAL risk is

    rho_L^R=min{(B0+a)/(B0+r), (B0+t)/(B0+2a)}.

Proof of the exact formula: choosing a near pair at level3 permits the optimal level2 partition and yields the first ratio; choosing UV permits best level2 cost t and yields the second ratio; any other level3 pair costs at least a. Both displayed ratios exceed 1 eventually, so levels already optimal contribute no larger factor. Because B0=o(w), the two ratios have the same asymptotics as a/r and t/(2a), respectively, proving the theorem.

All strict-optimum and open-neighborhood robustness arguments from the original construction carry over. The four-state cardinality is minimal for a complete-hierarchy obstruction: with at most three source states, only k=2 is nontrivial, and any optimum at that level extends to a full hierarchy (agent C's observation).

## Main candidate result: no constant price of a posterior hierarchy

This result was derived independently here, then communicated to the root and agent C for adversarial checking. It is a deterministic finite-state representation result, not a stochastic rate-constrained information-bottleneck result.

Let X have four states A,U,V,B, with probabilities c,w,w,c where c=(1-2w)/2. Given X, the binary label Y has success probabilities

    eta_A=epsilon, eta_U=delta, eta_V=1-delta, eta_B=1-epsilon.

Use epsilon=exp(-L), w=epsilon^2, delta=sqrt(log(2)/L), and let L tend to infinity. All source and conditional probabilities have full support for sufficiently large L. For a deterministic representation partition P define excess logarithmic Bayes risk

    D(P)=H(Y|P(X))-H(Y|X)
        =sum_C sum_(x in C) p_x KL(Ber(eta_x)||Ber(eta_C)),
    eta_C=sum_(x in C) p_x eta_x / sum_(x in C) p_x.

Let D_k^* minimize D over partitions with k nonempty cells. A complete hierarchy consists of partitions H_4,...,H_1, each formed from the preceding by merging two cells. Equivalently a growth process splits cells. Define its simultaneous approximation factor on k=2,3 by max{D(H_2)/D_2^*,D(H_3)/D_3^*}; levels 1 and 4 impose no further constraint.

**Theorem.** For the above family, the minimum hierarchy factor rho_L satisfies

    rho_L / sqrt(L) -> 1/(2 sqrt(log(2))).

Consequently no universal constant can approximate all cardinalities by a single deterministic representation hierarchy, even with four source states, a binary target, and full support.

### Complete proof via six cluster costs

Write h for binary entropy in nats, and define weighted Jensen cost

    J(c,w;p,z)=(c+w)h((cp+wz)/(c+w))-c h(p)-w h(z).

By symmetry the six distinct costs needed are:

* a = J(c,w;epsilon,delta), the near rare-anchor pair AU or VB;
* b = J(c,w;epsilon,1-delta), the far rare-anchor pair AV or UB;
* r = 2w(log(2)-h(delta)), the rare pair UV;
* q = 2c(log(2)-h(epsilon)), the anchor pair AB;
* t = r+J(c,2w;epsilon,1/2), either triple AUV or UVB;
* u = q+J(2c,w;1/2,delta), either triple ABU or ABV.

The exact seven two-cell partition costs are 2a, 2b, q+r, t, t, u, u. The exact six three-cell costs are a,a,b,b,r,q.

For z in [0,1] and m=(c epsilon+wz)/(c+w), the Bregman identity gives

    J(c,w;epsilon,z)
       = w KL(Ber(z)||Ber(epsilon))
         -(c+w) KL(Ber(m)||Ber(epsilon)).

The second term is nonnegative and at most

    (c+w)(m-epsilon)^2/[epsilon(1-epsilon)]
    <= w^2/[(c+w)epsilon(1-epsilon)] = O(w^2/epsilon).

The KL upper bound used here follows from log t <= t-1 and is precisely KL(P||Q)<=chi^2(P||Q). Since w=epsilon^2, this error is o(w). Replacing w by 2w preserves the bound. Also

    KL(Ber(z)||Ber(epsilon))
       = z L-h(z)-(1-z)log(1-epsilon).

Since delta->0 and delta L->infinity, it follows that

    a ~ w delta L,  b ~ w L,
    r ~ 2w log(2),  q -> log(2),
    t = w[L-2h(delta)-log(1-epsilon)]+O(w^2/epsilon) ~ w L,
    u -> log(2).

For the last claim u>=q and its extra pair cost is bounded above by w KL(Ber(delta)||Ber(1/2))<=w log(2), so no unstated continuity uniformity is needed.

These asymptotics imply, for all sufficiently large L, D_2^*=2a and D_3^*=r, both strictly. They also imply a>r, b>a, q>a, t<q+r, and t>2a.

If the hierarchy merges UV at level 3, its possible level-2 costs are t,t,q+r. Its best factor is exactly t/(2a). If it merges a near pair, it can attain the optimal level-2 partition AU|VB, and its best factor is exactly a/r. Any other level-3 merge has cost at least a and therefore factor at least a/r. Thus, exactly for all sufficiently large L,

    rho_L=min{a/r,t/(2a)}.

The two terms obey

    a/r ~ delta L/[2 log(2)],
    t/(2a) ~ 1/(2 delta).

At delta=sqrt(log(2)/L), both are asymptotic to sqrt(L)/(2 sqrt(log(2))), proving the theorem.

More generally, for any delta->0 with delta L->infinity, the same argument proves

    rho_L=(1+o(1)) min{delta L/[2 log(2)],1/(2delta)}.

The displayed delta balances the two incompatible hierarchy choices and maximizes this leading expression over delta. No universal upper bound over all four-state instances is claimed.

### Robustness and interpretation

For every prescribed M there is a full-support instance and an open neighborhood of its joint distribution for which every hierarchy has approximation factor greater than M. Proof: choose L with rho_L>2M; all partition costs, their positive minima, and the finite minimum over hierarchy ratios are continuous in the full-support joint law.

At two cells, each rare posterior must join its near common anchor. At three cells, the optimal operation is to represent the anchors separately and merge the two rare states, despite their very different label probabilities. The two optimal partitions cross. The theorem quantifies the necessary failure of any hierarchy; it is stronger than showing two optima are nonnested. Both near-optimal future capacity planning and myopic exact information maximization are implicated.

Important scientific limitation: D_2^*, D_3^*, and the absolute additional regret all vanish in this construction. The unbounded statement is about multiplicative approximation of residual excess Bayes risk near sufficiency. It does not imply large absolute prediction damage or bad full Bayes-risk ratio. The common-anchor label noise contributes H(Y|X) of order epsilon L, larger than the residual losses. The theorem is an obstruction to a uniform hierarchy guarantee, not a demonstration of a large finite-data neural benchmark effect.

## Extension proposed by root and checked here

Let phi be symmetric about 1/2, continuous and strictly convex on [0,1], differentiable on (0,1), with phi'(epsilon)->-infinity. Define excess Bayes risk by the Jensen gap of phi (equivalently a proper-score Bayes risk -phi). Put

    C=phi(0)-phi(1/2)>0,
    s=-phi'(epsilon)->infinity,
    delta=sqrt(C/s).

Choose positive w(epsilon)<=epsilon^2 sufficiently small that the weighted Jensen expansions at the fixed epsilon and the three q values delta,1-delta,1/2 have additive error o(w). Such a choice exists by differentiability at epsilon; w may depend on phi. The condition w<=epsilon^2 also implies ws->0. Indeed, continuous convex phi has integrable nonnegative -phi' near zero, and monotonicity yields epsilon[-phi'(epsilon)] <= integral_0^epsilon [-phi'(t)]dt ->0.

With c=(1-2w)/2, the expansion of the positive Jensen cost G is

    G(c,epsilon;w,z)=w D_phi(z||epsilon)+o(w).

It applies equally with 2w for the pair involving the combined rare centroid. Since phi is bounded on [0,1], epsilon s->0, delta s=sqrt(Cs)->infinity, one obtains

    a~w delta s, b~ws, r~2wC, q->C, t~ws, u->C.

The same finite-partition proof gives

    rho_epsilon ~ sqrt(s)/(2 sqrt(C)).

This root extension is sound under the stated choice of w. A pointwise Taylor expansion with a preassigned w=epsilon^2 is not justified for an arbitrary generator without further curvature control. The logarithmic case has the explicit remainder and can use w=epsilon^2.

## Actual numerical checks

A Python `decimal` computation (precision 220 decimal places, no third-party packages) evaluated KL sums directly, avoiding cancellation in h(mean)-mean(h). Exact enumeration of the seven k=2 and six k=3 costs, and all compatible hierarchy types, gave:

| L | minimum hierarchy factor | factor / sqrt(L) | near-first a/r | rare-first t/(2a) |
|---:|---:|---:|---:|---:|
|4|1.329742585|0.664871292|35.281511565|1.329742585|
|9|2.049868707|0.683289569|9.298348494|2.049868707|
|16|2.656692000|0.664173000|7.757976393|2.656692000|
|25|3.245740322|0.649148064|7.643948153|3.245740322|
|49|4.417872586|0.631124655|8.319073753|4.417872586|
|100|6.184101055|0.618410106|9.887991525|6.184101055|
|225|9.148316573|0.609887772|12.819099936|9.148316573|

The limit constant is 1/(2 sqrt(log(2))) approximately 0.60056. D_2^*=2a and D_3^*=r held at every tabulated point. At L=225, the losses are approximately 9.067676e-195 and 3.536783e-196, respectively. Higher L needs precision scaled with L (this is why ordinary double precision is unreliable).

An earlier exploratory random search sampled 150,000 positive 4-by-{2,3,4,6} joint tables with log-uniform entries over several spreads. It enumerated all relevant hierarchy costs, finding a maximal observed ratio 2.3706566. The extreme example involved two rare states and two common opposite anchors, which suggested the analytic construction above. The random search was discovery evidence, not proof. It used seed 841. The exact code was subsequently saved as `code/exploratory_search_b.py` and rerun successfully into `results/exploratory_search_b.json`, reproducing exactly the returned best score, table, and discovery index 26707. Its naive double-precision entropy subtraction is explicitly not a certificate for small losses; the main reproducible quartet computation uses high precision.

Reproduction snippet for the tabulated deterministic family:

```python
from decimal import Decimal as D, getcontext
getcontext().prec = 220
l2 = D(2).ln()
def h(x): return -x*x.ln()-(1-x)*(1-x).ln()
def d(p,q): return p*(p/q).ln()+(1-p)*((1-p)/(1-q)).ln()
def J(c,w,p,z):
    m=(c*p+w*z)/(c+w)
    return c*d(p,m)+w*d(z,m)
for n in [4,9,16,25,49,100,225]:
    L=D(n); eps=(-L).exp(); w=eps*eps
    delta=(l2/L).sqrt(); c=(1-2*w)/2
    a=J(c,w,eps,delta); b=J(c,w,eps,1-delta)
    r=2*w*(l2-h(delta)); q=2*c*(l2-h(eps))
    t=r+J(c,2*w,eps,D('0.5'))
    u=q+J(2*c,w,D('0.5'),delta)
    o2=min(2*a,2*b,r+q,t,u); o3=min(a,b,r,q)
    factors=[max(r/o3,min(t,q+r)/o2),
             max(a/o3,min(2*a,t,u)/o2),
             max(b/o3,min(2*b,t,u)/o2),
             max(q/o3,min(q+r,u)/o2)]
    rho=min(factors)
    print(n,rho,rho/L.sqrt(),a/r,t/(2*a),o2,o3)
```

## Prior work checked and failed routes

1. **Charvin, Catenacci Volpi, Polani (2023), Exact and Soft Successive Refinement of the Information Bottleneck**, Entropy 25, 1355, DOI 10.3390/e25091355. Accessible full 51-page primary PDF: https://uhra.herts.ac.uk/id/eprint/10690/1/entropy-25-01355.pdf. Inspected introduction, Proposition 4, relevant discussion and Appendix D. Their object is stochastic rate-constrained IB. Proposition 4 gives a convex-hull successive-refinement criterion under injectivity. They already motivate adapting representation granularity through development and show numerical failures of nesting. Therefore nonnested information-optimal representations by itself is NOT new. The present result differs in hard cardinality/deterministic partitions and an unbounded minimax multiplicative approximation factor. Appendix D conjectures uniqueness/injectivity of canonical IB decoders under strict concavity; explored but did not resolve or use it.

2. **Arutyunova and Roeglin, The Price of Hierarchical Clustering** (arXiv 2205.01417; Algorithmica 2025 DOI 10.1007/s00453-025-01327-7). Primary pages inspected: https://arxiv.org/abs/2205.01417 and https://link.springer.com/article/10.1007/s00453-025-01327-7. Their definition of simultaneous approximation over k-clusterings is exactly the relevant comparison tradition. They prove sharp constants for center/radius/diameter and discuss established constant hierarchy bounds for k-median and k-means. Thus terminology and general question must be credited. The new candidate is an unbounded weighted logarithmic posterior loss example at four source states, not invention of the price-of-hierarchy concept.

3. **Chaudhuri and McGregor, Finding Metric Structure in Information Theoretic Clustering**, primary PDF discovered at https://cseweb.ucsd.edu/~kamalika/pubs/cm08.pdf. It compares KL sum costs and Hellinger clustering and obtains logarithmic-factor approximations. The inspected passage specifically uses a binary aggregation tree in its proof, so this is a close source requiring further inspection before final novelty language. Crucial difference may be uniform vs arbitrary weights: our weights go to zero while source alphabet stays four. Agent C is auditing this source and related Bregman hierarchy lower bounds independently.

4. **Banerjee et al. (2005), Clustering with Bregman Divergences**, JMLR 6, primary record https://www.jmlr.org/beta/papers/v6/banerjee05b.html. The KL centroid/Bregman representation connection is established prior art, not original here.

Rejected/occupied possibilities: generic entropy-only structural decisions, posterior sufficiency, local spectral IB bifurcation thresholds, and merely demonstrating nonnested optimum clusterings were either elementary or directly occupied. A universal O(sqrt(log(1/epsilon))) upper bound for four-state binary-posterior instances was considered but not proved. A broad generator endpoint-slope theorem is more useful than forcing such an upper bound prematurely.
