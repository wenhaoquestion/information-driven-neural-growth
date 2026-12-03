# R9 participating-author note: global permanent-token obligations

P09-R9-FULL-PATH-ACTIONS. Pure analysis; participating author, **not** the formal independent reviewer. This file is the only write made by this author.

Read scope: R9 frozen QUESTION, OPERATION_PROTOCOL, DISPATCH and DISPATCH_MESSAGE; bounded R8 THEORY, FAILED and COORDINATOR_ACCEPTANCE; R4 THEORY for its complete exact-output witness and physical resource accounting; R9 AUTHOR_FORCED_OUTPUTS for the exact finite-parameter strengthening received during author consolidation. The designated live `research/continuous_20261012/STOP.json` was absent at entry and at the pre-write check. No archived STOP was treated as a new live instruction. Any newer direct human pause or live STOP takes priority.

## 1. A lower-bound lemma for arbitrary prescribed output times

Consider one arbitrary complete protocol-valid path, with its once-selected admissible initial state, its actual permanent-token history and its finite sequence of actions. Let `tau(k)` be the committed output time at capacity k. At this time all transactions have completed, every temporary buffer has been released, and there are exactly k−1 distinct permanent tokens at the k−1 actual cut sites. No E can straddle such an output time because an E transaction cannot contain another structural action and the output is transaction-complete.

For any a<b, let C_a and C_b be the actual cut-site sets at these two outputs. Count the E actions after `tau(a)` and through `tau(b)`; equivalently, these are the actions in stages a→a+1 through b−1→b. Then

\[
J_{(a,b]}\ge |C_a\setminus C_b|. \tag{1}
\]

**Proof.** For each p in C_a\C_b, take the unique token physically occupying p at `tau(a)`. If this token underwent no nontrivial E in the indicated interval, it would remain at p at `tau(b)`: S creates a token but does not move any extant token; an E on another token fixes this token's external boundary; deletion, replacement, renaming and crossing are prohibited. This would contradict p not belonging to C_b. Therefore this token has a first nontrivial E in the interval. Distinct p identify distinct tokens, and each E moves exactly one selected token, so these assigned first E actions are distinct. This proves (1).

The lemma uses the identities actually present at the first output. They may include the single initial token and any tokens born during earlier stages. It makes no assumption about when these tokens were created or how much they moved before the first output. It does not choose a minimum matching or injection, and does not impose any quality condition on transient states.

## 2. Disjoint intervals yield additive obligations on the same path

Let a_0<a_1<...<a_s be selected capacities along that one actual path. Applying (1) gives

\[
J(\sigma)\ge\sum_{r=0}^{s-1}
 |C_{a_r}\setminus C_{a_{r+1}}|. \tag{2}
\]

Indeed, the stage sets defining the half-open intervals `(a_r,a_(r+1)]` are disjoint. Each obligation is charged to a real action in its own interval. A single token can supply obligations in several intervals, but must execute a separate E in each such interval: its presence at the later interval's starting site makes any earlier motion insufficient. Hence repeated charging of the token identity is not repeated charging of one action.

This addresses the following potential evasions explicitly:

- **Preemptive motion:** a move before an anchor cannot discharge an obligation that begins with the token's actual location at that anchor. If another token replaced it there before the anchor, the current occupant is the charged token.
- **Newborn tokens:** a token born before the interval is included exactly like any older token. Tokens born inside the interval cannot delete or move an obligated starting token for free.
- **S before E or arbitrary interleaving:** the proof only uses the selected token's location at the two committed outputs. The position of each S inside the interval is unrestricted.
- **Revisits and rollbacks:** the first departure suffices for the lower bound, while every later departure or return is still included in the actual total J.
- **Replacing an empty site or changing the output sequence:** occupying a vacated site with another token does not undo the original token's charged departure. Any admissible output sequence is covered if its relevant endpoint cut sets satisfy the forcing hypotheses.
- **A temporary true merge:** disappearance of a cut inside a transaction belongs to the E on that very token. The complete output cannot keep it permanently absent without restoring the token elsewhere, and no unfinished transaction can cross an output.

No free initial state is inserted at an anchor. The proof only observes a state reached by the original path and then continues following that same path.

## 3. Equal-length anchors give the exact harmonic lower bound

Fix an integer L≥3 and N=L!. For every l=2,...,L let

\[
q_l=N/l,\qquad
P^{[l]}=[1,l]\mid[l+1,2l]\mid\cdots\mid[N-l+1,N],
\]

and write its cut set as

\[
C_l=\{l,2l,\ldots,N-l\}.
\]

**Forcing hypothesis.** At capacity q_l, every admissible factor-two output is P^[l]. It is sufficient that this hold for exact q_l-cell interval outputs; Section 5 gives a stronger source interface covering every unrestricted at-most-q_l competitor.

Every complete admissible path must visit these anchored geometries, in increasing capacity order

\[
q_L<q_{L-1}<\cdots<q_2.
\]

All these capacities belong to the output range 2,...,N−1. For L=3 the first anchor is the actual initial capacity 2; for L≥4 it occurs strictly later. In either case no separate initial-state assumption is made.

For l≥3, l and l−1 are coprime and l(l−1) divides L!. Thus

\[
|C_l|=N/l-1,\qquad
|C_l\cap C_{l-1}|=N/[l(l-1)]-1,
\]

and the interval from q_l to q_(l−1) has the unavoidable obligation

\[
J_{(q_l,q_{l-1}]}\ge
|C_l\setminus C_{l-1}|
=\frac Nl-\frac{N}{l(l-1)}
=N\frac{l-2}{l(l-1)}. \tag{3}
\]

These intervals are disjoint on the same physical path. Summing (3) and using

\[
\frac{l-2}{l(l-1)}=\frac2l-\frac1{l-1}
\]

gives

\[
\boxed{\quad
J(\sigma)\ge N\sum_{l=3}^{L}\frac{l-2}{l(l-1)}
=N\left(H_L+\frac1L-2\right).
\quad} \tag{4}
\]

The prefix before q_L and the suffix after q_2, when present, contribute only additional nonnegative actions. Equation (4) is uniform over the initially chosen P_2, over all intermediate approximate outputs, over all token correspondences and over all finite legal E/S schedules and revisits. Therefore, whenever the path set is nonempty,

\[
\boxed{\quad
\frac{J_{\rm full}(\mu_N)}{N-3}
\ge\frac N{N-3}\left(H_L+\frac1L-2\right)
\longrightarrow\infty.
\quad} \tag{5}
\]

Here H_L diverges, for instance H_L≥log(L+1). No passage to an infinite-atom physical source is made; N=L! merely selects a sequence of actual finite problems.

## 4. Nonemptiness, resident objects and true fees

R4 THEORY, Sections 2–6, supplies for **every** finite legal source one actual complete path of original exact optima. It selects its initial exact P_2 once, chooses each successor compatibly with the actual current optimum, transports the permanent tokens by legal E actions, and performs exactly one S per stage. In particular,

\[
\mathcal F(\mu)\ne\varnothing,\qquad
J_{\rm full}(\mu)\le
D_N:=\left\lfloor\frac{(N-2)^2}{4}\right\rfloor.
\]

Its exact optima satisfy the factor-two requirement. Its E-before-S implementation has W≤K, so it belongs to the R9 class with W≤K+1. This witness is used only for nonemptiness and finite reachability; it does not narrow the lower-bound class to its scheduling rule or W≤K. Since achievable J values form a nonempty subset of the nonnegative integers, the minimum in the definition of J_full exists.

For every E in any path, with actual adjacent cells A,B, selected cut b and replacement cut d, the protocol retains

\[
\begin{aligned}
R(P^-)&=R(P)-r(A)-r(B)+r(A\cup B),\\
R(P')&=R(P)-r(A)-r(B)+r(A')+r(B'),\\
\Delta M&=\sum_{\min(b,d)<i\le\max(b,d)}m_i>0.
\end{aligned}
\]

For q complete cells, the E resident sequence is q,q+1,q+1,q,q−1,q,q. Before S one has q=K−1 and after S one can have q=K, so the maximum is at most K+1 in the full allowed class. Buffer creation serves P; merge commit, retirement of the two old cells and preparation serve P^-; resplit commits P'. S serves the old state before its refinement commits. These are actual serving states, not simultaneous hidden alternative partitions.

Initial P_2 is normalized by original U_2. The inherited stage entry and every E/S or repeated buffer serving state in stage k→K=k+1 use the same original U_K. A true merge does not change this denominator to one for a lower cell count. The lower proof needs no transient risk ceiling and introduces none. All output transactions close, so the cut sets used in (1) are actual complete states.

Equation (4) is an action-count lower bound. It does not imply a positive source-independent lower bound on total moved mass: the individual crossed masses can be arbitrarily small. All repeated motions are still charged to M, and every path retains exactly S=N−3. Source access, exact risk and output certification, prefix calculations, parameter/report precision, proposal rejection, routing, token records, logs and storage remain separate costs. No low total computation or training conclusion is made.

## 5. Source-forcing audit: the explicit finite parameter t=16N

This section is a participating-author audit of the source interface, not an invocation of the R9 candidate as an accepted theorem. The exact bounds in AUTHOR_FORCED_OUTPUTS strengthen the initial asymptotic route below and discharge the forcing hypothesis at one explicit finite parameter, without replacing the original unrestricted denominators.

For N=L!, L≥3, set t=16N and use the actual positive normalized source

\[
L_i=t^{N+1-i},\quad x_i=e^{-L_i},\quad
z_1=L_1^{-2},\quad z_i=L_{i-1}^{-1}\ (i\ge2),
\]
\[
w_i=z_i e^{L_i},\quad T=\sum_iw_i,\quad m_i=w_i/T.
\]

For every finite t, the masses sum to one, 0<x_1<...<x_N<1, and H_0>0. For a nonempty subset A set W_A=Σ_(i∈A)w_i, Z_A=Σ_(i∈A)z_i and

\[
F_t(A)=W_Ah(Z_A/W_A),\qquad
\Phi_t(P)=\sum_{A\in P}F_t(A)=TR(P).
\]

For 0<u<1, elementary entropy inequalities give

\[
u\log(1/u)\le h(u)\le u[\log(1/u)+1].
\]

The z sequence grows by factors at least t. If A contains at least two atoms and a=min A, b=max A, then

\[
Z_A\le\frac{t}{t-1}z_b,\qquad W_A\le e^{L_a}Z_A,
\]

and consequently

\[
F_t(A)\le Z_A[\log(W_A/Z_A)+1]
\le\frac{t}{t-1}z_b(L_a+1)
\le2z_bL_a=2t^{b-a-1}. \tag{6}
\]

The last inequality follows from L_a≥t and t≥3, since (t/(t−1))(1+1/L_a)≤(t+1)/(t−1)≤2. For every pair i<j, one has z_j/z_i≤t^(2N) and L_i≥t². Hence

\[
\log\frac{w_i+w_j}{z_i+z_j}
\ge L_i-\log2-2N\log t\ge L_i/2,
\]

where log2+2N log t≤1+2Nt=1+t²/8≤t²/2. It follows that

\[
F_t(\{i,j\})\ge\tfrac12z_jL_i
=\tfrac12t^{j-i-1}. \tag{7}
\]

Both bounds are exact inequalities at the single finite parameter t=16N. Each l-block witness satisfies

\[
\Phi_t(P^{[l]})\le2(N/l)t^{l-2}.
\]

If j−i≥l, then (7) yields

\[
F_t(\{i,j\})\ge\tfrac12t^{l-1}
=8Nt^{l-2}>4(N/l)t^{l-2}
\ge2\Phi_t(P^{[l]}). \tag{8}
\]

Thus all barriers needed below hold simultaneously at t=16N. There is no threshold search or capacity-dependent parameter.

Concavity of h gives the exact superadditivity

\[
F_t(A\cup B)\ge F_t(A)+F_t(B)\ge F_t(A)
\]

for disjoint nonempty A,B. Therefore any cell containing two atoms whose index gap is at least l has raw risk exceeding 2Φ_t(P^[l]). This statement applies to arbitrary noncontiguous cells.

Now take any unrestricted deterministic partition Q with at most q_l=N/l cells. If Φ_t(Q)≤2Φ_t(P^[l]), every cell has span at most l−1 and thus cardinality at most l. Covering all N atoms then requires exactly N/l cells of exactly l atoms each. A set of l distinct integer indices of span at most l−1 must be an entire consecutive interval of length l. These intervals cover 1,...,N uniquely, giving Q=P^[l]. In particular every competitor Q other than P^[l] has

\[
\Phi_t(Q)>2\Phi_t(P^{[l]}).
\]

It follows directly, without intervalizing or changing a denominator, that

\[
TU_{q_l}=\Phi_t(P^{[l]})>0,
\]

and every unrestricted at-most-q_l Q with R(Q)≤2U_(q_l) is P^[l]. This supplies the forcing hypothesis of Section 3 simultaneously for every l with one actual explicit finite t=16N. Exact certification of capacities outside this anchor set is unnecessary for the lower bound; the original U_k remains defined at every capacity, and the R4 witness ensures a complete admissible path exists.

### Preserved initial author route

Before the exact parameter bounds were shared during author consolidation, this author obtained the following valid asymptotic existence route. If A contains at least two atoms and a=min A, b=max A, then at fixed N,

\[
W_A\sim w_a,\quad Z_A\sim z_b,\quad
\log(W_A/Z_A)=L_a+O(\log t),
\]

so the natural-log entropy expansion used in R8 gives

\[
F_t(A)\sim z_bL_a=t^{b-a-1}.
\]

The exponential separation makes W_A dominated by its smallest-index term; the polynomial separation makes Z_A dominated by its largest-index term. The exceptional definition of z_1 preserves both conclusions. Each singleton cost tends to zero but stays in the actual TOTAL risk throughout.

For each fixed l≥2, every block in P^[l] has b−a=l−1, hence

\[
\Phi_t(P^{[l]})\sim (N/l)t^{l-2}.
\]

For every pair i<j with j−i≥l, these asymptotic equivalents imply

\[
\frac{F_t(\{i,j\})}{\Phi_t(P^{[l]})}
\sim \frac lN t^{j-i-l+1}\longrightarrow\infty.
\]

There are only finitely many l=2,...,L and pairs at fixed N=L!. Consequently there is one finite integer t for which all exact inequalities

\[
F_t(\{i,j\})>2\Phi_t(P^{[l]})
\quad(2\le l\le L,\ j-i\ge l)
\]

hold simultaneously. One may define t_N as the least integer t≥2 satisfying this finite list. These fixed-N limits prove existence; this definition does not execute a numerical parameter search and makes no efficiency or precision claim.

The final source definition uses t=16N, not this least-integer predicate. The retained route records author development; it is not a scientific failure or a formal-review correction.

## 6. Result and remaining scope

The token result is complete: forced equal-length outputs at q_l=N/l imply the exact bound (4) over all initial states and complete legal histories. The source audit in Section 5 and AUTHOR_FORCED_OUTPUTS supply these anchors at the explicit finite parameter t=16N. Together with the accepted R4 nonemptiness witness, they prove (5) for a genuine normalized source family and identify no missing global-token condition. The participating-author derivations should be consolidated before the one permitted formal independent review.

This note does not certify external originality, practical source representation, numerical feasibility, actual network performance or a universal cumulative-mass lower bound. The full-path action result, if accepted with its common finite source certificate, refutes every universal finite C in J_full≤C(N−3), and any universal joint certificate containing that action bound.

Scientific numerical runs, scans, simulations, training, external searches, package installation, paid actions, uploads, global-control edits and messages/new user chats: **0**. No formal independent review was performed by this participating author.
