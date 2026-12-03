# What one delayed interaction reveal costs under the registered synthetic laws

For the strong single-pair law, withholding the true pair for 64 post-onset forecasts costs an ideal reduced predictor **16.621 nats** against immediate full knowledge. For the weaker pair it costs **3.711 nats**. With two opposite-sign pairs, 64 forecasts with neither visible cost **12.588 nats**. The same 64 forecasts with either one visible cost **6.995 nats**. These are population expectations under the registered generator. [Controlled-study laws](../BRIEF.md) · [Exact enumeration](oracle_laws.json)

### Conditional risk and the unchanged warm predictor

The warm logit is $h=0.4B+0.65Z_0$, where $B$ and the anchor $Z_0$ are independent fair signs. Thus $h$ takes −1.05, −0.25, 0.25 and 1.05 with equal probability. Write $U=Z_AZ_B$ and $V=Z_CZ_D$. The generator assigns distinct IDs to the anchor and these four features, so $U,V$ are independent fair signs, also independent of $h$. The strong and weak single-pair laws have $p=\sigma(h+bU)$ with $b=1.8$ and $0.75$. The two-pair law has $p=\sigma(h+1.2U-1.2V)$. The stationary law uses $\sigma(h)$ and the linear change uses $\sigma(h+1.8Z_A)$. [Generator specification](../BRIEF.md)

For an oracle allowed to use $h$ and a subset $S$ of the planted signs, the optimal reduced conditional probability is $q_S=E[p\mid h,S]$. Compute it by averaging the full probabilities over the equally likely hidden signs. The full-information risk is $R_* = E[H(p)]$, where $H$ is binary entropy in nats. The conditional oracle has risk $R_S = E[H(q_S)]$. Its excess over $R_*$ equals the expected KL divergence from $\mathrm{Bern}(p)$ to $\mathrm{Bern}(q_S)$. A second comparator keeps the warm logit and plugs in the registered coefficients on visible terms only. Before any reveal it always issues $\sigma(h)$. Its excess also includes the cost of failing to adjust the conditional probabilities for uncertainty in the hidden terms. [Calculation](oracle_laws.py) · [Numerical outputs](oracle_laws.json)

| Post-onset law | Planted signs visible | Full oracle risk | Optimal reduced excess / visit | Warm logit with visible coefficients, excess / visit | Optimal reduced excess over 64 visits |
|---|---|---:|---:|---:|---:|
| Stationary | None | 0.628820 | 0 | 0 | 0 |
| Linear +1.8 | None | 0.414582 | 0.259711 | 0.274741 | 16.621 |
| Linear +1.8 | Changed main sign $Z_A$ | 0.414582 | 0 | 0 | 0 |
| One pair +0.75 | None | 0.583846 | 0.057983 | 0.058811 | 3.711 |
| One pair +0.75 | Its product $U$ | 0.583846 | 0 | 0 | 0 |
| One pair +1.8 | None | 0.414582 | 0.259711 | 0.274741 | 16.621 |
| One pair +1.8 | Its product $U$ | 0.414582 | 0 | 0 | 0 |
| Two disjoint pairs +1.2, −1.2 | Neither | 0.467344 | 0.196691 | 0.204385 | 12.588 |
| Two disjoint pairs +1.2, −1.2 | Either one | 0.467344 | 0.109289 | 0.117141 | 6.995 |
| Two disjoint pairs +1.2, −1.2 | Both | 0.467344 | 0 | 0 | 0 |

The two-pair contributions cancel on half the inputs and sum to +2.4 or −2.4 on one quarter each. With neither revealed, the ideal probability at $h$ is therefore $\frac14\sigma(h-2.4)+\frac12\sigma(h)+\frac14\sigma(h+2.4)$. With $U=u$ revealed it is $\frac12[\sigma(h+1.2u-1.2)+\sigma(h+1.2u+1.2)]$. At $h=1.05,u=1$ this gives 0.8550. Simply adding the known +1.2 coefficient gives 0.9047. The first reveal saves **0.087402 nat** per subsequent forecast against the optimal reduced parent, and the second saves a further **0.109289 nat**. Either discovery order gives those same expected gains. [All conditional probabilities](oracle_laws.json)

### Converting a reveal delay to expected loss

Count delay in **forecasts issued before** the oracle can use a term. The registered horizon has 2,048 pre-onset and 10,240 post-onset forecasts. Pre-onset every oracle already knows the warm law. For one pair, let $d$ be the number of post-onset forecasts without the reveal, capped at 10,240 for a miss. Suppose the first forecast after the reveal immediately uses the true term and coefficient. Total expected excess is $0.25971077d$ for +1.8 and $0.05798267d$ for +0.75 with the optimal reduced parent. Keeping the warm parent until reveal gives $0.27474085d$ and $0.05881063d$, respectively. A miss for the whole horizon costs the optimal reduced parent 2,659.44 nats at +1.8 or 593.74 at +0.75. [Full-horizon expectations](oracle_laws.json)

For two pairs, let $d_1\le d_2$ count post-onset forecasts before the first and second reveals, with the same cap. The optimal reduced conditional oracle's expected excess for a fixed schedule is

$$
0.19669105\,d_1 + 0.10928927\,(d_2-d_1).
$$

The analogous oracle that freezes the warm logit and inserts each revealed term at its true coefficient incurs $0.20438508\,d_1+0.11714080\,(d_2-d_1)$. A single reveal with the second pair undiscovered uses $d_2=10{,}240$. For a reveal schedule determined by past labels, the expected total uses the expected numbers of forecasts in each state because the next features and label are fresh draws. Realized losses conditional on a particular observed stopping time need not equal those fixed-delay averages. [Rounding-free rates](oracle_laws.json)

**Scope and checks.** These oracles know the generating law and calculate the best probability given a specified set of revealed terms. A fitted head sees the raw features and has finite training data, a fixed optimizer and parameters that continue learning. A newly admitted product starts with a zero coefficient. In the linear control the changing sign is already among its main effects, so its reveal calculation describes information about an existing main effect. Any pair product alone adds no information about that main sign conditional on the anchor and baseline for pairs that exclude the anchor. For a pair consisting of the anchor and the changed main sign, the product and the known anchor reconstruct the main sign. The calculation charges neither search nor coefficient fitting. An independent enumeration over all $2^{12}$ raw input vectors and both baseline signs agreed with the reduced finite-state sums to $10^{-12}$. The checks cover the conditional-entropy and likelihood-ratio identities, symmetry between the two reveal orders, and zero excess with full information. The calculation uses only the written synthetic laws. [Reproducible calculation and assertions](oracle_laws.py)
