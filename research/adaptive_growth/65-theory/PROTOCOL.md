# Can sampling two populations beat a lottery?

[Issue #65](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/65)
· Round 004 · Writer theory · Independent checker review

This freeze follows analytic planning and precedes new numerical tests.
Use the [released #58 model](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/12a37eed1cc6fff0fa0bd1453e17028bc5b352e1/research/adaptive_growth/53-theory/PROTOCOL.md),
public primary work and fresh offline mathematics only. Integrate explicit
laws. No field or held data, random trials, predictions or scored panel.

## Information and costs

Nature fixes p in {5/8, 7/8} and q in [0,1] within 1/4 of p before
the learner draws any private coins. The learner commits to a lottery
over nonnegative integer counts (s,t) with s + 4t at most eight on
every draw. Spend s units on shifted audits from p and 4t on target
audits from q. These units constrain recruitment separately from the
service bill. Choose counts before sampling, with no adaptation.

Each independent audit draws two independent fair signs X and Z.
A fresh device copies X with its population probability, else Z.
Y is the copy flipped independently with probability 1/8. Observe
the population tag and all three signs including agreements. No
source label, p, q or feedback from service is available for design
or fitting. The new service device draws its source once from q.
It keeps that source over 64 requests with fresh signs and flips.
No outcomes arrive during service.

Keep one input, chosen before the current signs, or install both.
Charge total squared errors using the actual predictions plus 1/2
for installation and 1/32 for each of 64 second reads if installed.
Include the same-fee option of skipping second reads as a check.
Computation, storage, first reads and fitting have no separate fee.
Allow arbitrary randomized responses. The oracle knows q only in
addition to the common information and faces the same service menu.
Compare expected excess bill per deployment, worst over fixed (p,q).

## Claim at risk

A strict advantage from letting the design sample both populations
requires a smaller value than the **best lottery** supported on
s t = 0 with equally flexible responses. An attaining single-source
lottery at a universal lower bound defeats strict benefit. A numerical
overlap alone leaves strictness open. Report ties, negative results
and unresolved gaps. Also evaluate the three fixed full-budget
allocations (8,0), (4,1), (0,2) and check whether fixing the purchase
before sampling while still refitting changes the conclusion. In the
latter control allow joint randomization of counts and purchase.
Break service ties toward one input then X, except for explicit
mixtures of optimal actions. Keep all design ties, using fewer target
audits first when the search needs a deterministic choice.

## Proof and checks

* Use x = 8q - 4 in [-1,3] or [1,4]. For a state distribution,
  integrate the audit likelihood and optimize over all service
  responses using conditional means. For a fixed purchase, choose
  the architecture before data and the fit afterward. Compare
  designs under the same distribution to lower-bound lotteries.
  Prove the treatment of underspending.
* Seek distributions supported on endpoints first. Check feasible
  randomized policies over the **entire** intervals. Each fixed
  policy has an expected saving polynomial of degree at most three
  in x for each p. Check every oracle branch with exact polynomial
  bounds, subdivision or stationary points. Include interior states
  if needed. A valid state exceeding a reported bound, an omitted
  feasible response or a strategy beating a lower certificate
  defeats the corresponding result.
* Aim for intervals narrower than 0.000001 service units with
  rational arithmetic or explicit outward bounds. Preserve wider
  gaps. Reconstruct small likelihoods from raw triples and service
  losses directly. Verify the bounds independently of numerical
  search convergence. Use CPython 3.12, one thread, standard library.
  Compare to the released shifted-only result at eight audits.
* Public arithmetic check for isolated replication and local proof

      Two independent target audits each take values +, -, 0 with
      probabilities (16+3x, 16-3x, 32)/64. Put equal prior mass on
      x=-1 and x=4. After one + and one - in either order, what
      are the event probability, posterior mean u of x, and the
      larger of 9(4+u)^2 and 248+18u^2? Give exact fractions.
