# R1 author note: four-cut composition closes the attempted counterexample route

Status: stable author manuscript, not an independent review. This note changes no frozen protocol or control file. Scientific numerical work, scans, and training: 0. The source-side positive-domain witness is supplied separately in AUTHOR_ENTROPY.md and must be accepted together with the main proof; the abstract theorem below is not a substitute for that source check.

## 1. Exact charged distances, with converses over all legal paths

Let the four possible cut locations be \(V=\{1,2,3,4\}\), with strictly increasing mass coordinates \(z_j=\sum_{i\le j}m_i\). Write \(\delta(i,j)=|z_i-z_j|\). An E operation moving a cut token from \(i\) to \(j\) costs exactly \(\delta(i,j)\), and S creates one new cut token for free. Original tokens cannot be erased, swapped, or moved across each other.

For a one-cut state \(\{i\}\) and a two-cut state \(S\),
\[
d_{2,3}(\{i\},S)=\min_{j\in S}\delta(i,j). \tag{1}
\]
Every legal path sends the old token to some final \(j\in S\); the sum of its charged moves is at least \(\delta(i,j)\). All other moves are nonnegative. This applies even when S occurs early, the new token moves, or the old token backtracks. To attain (1), move the old cut directly to a minimizing \(j\) using one E (unless already there), then insert the other target cut by S. The E first merges the two current cells into all five atoms; that merge is a real state.

Let \(S=\{e,p\}\) be a two-cut state and \(T\) a three-cut state. If \(S\subset T\), the distance is zero by a single S. Otherwise \(T=V\setminus\{e\}\) for the unique point \(e\in S\setminus T\), and
\[
d_{3,4}(S,T)=\min_{q\in V\setminus S}\delta(e,q). \tag{2}
\]
For the lower bound, follow the two old tokens to their final distinct positions in \(T\). If the old token at \(e\) ends at \(q\ne p\), its own path length is at least \(\delta(e,q)\), and \(q\in V\setminus S\). If it ends at \(p\), the other old token must end at \(q\ne p\), with \(q\in V\setminus S\); their combined path lengths are at least \(\delta(e,p)+\delta(p,q)\ge\delta(e,q)\). Motion of the new token cannot lower these bounds. Thus (2) covers every allowed path and every S timing.

For attainability choose a minimizing \(q\in V\setminus S\). If \(p\) is not strictly between \(e\) and \(q\), move the \(e\)-token directly to \(q\). If \(p\) is strictly between them, first move the \(p\)-token to \(q\), then move the \(e\)-token to \(p\). These are legal adjacent-cell E operations with no token crossing; the latter case costs
\[
\delta(p,q)+\delta(e,p)=\delta(e,q).
\]
After either construction the occupied cuts are \(\{p,q\}\subset T\); insert the remaining cut of \(T\) by S. There are at most two E operations, all before S. This construction never uses a free permanent merge or a free split-then-merge substitution.

The bounds (1)–(2) are geometric accounting tools. They do not by themselves establish the composition theorem below.

## 2. Abstract positive-denominator composition theorem

Take arbitrary nonempty families
\[
A\subset V,\qquad {\cal B}\subset {V\choose2},\qquad {\cal C}\subset {V\choose3},
\]
and put \(D=\{e:V\setminus\{e\}\in{\cal C}\}\). These need not yet be entropy threshold families. Define
\[
f(S)=\min_{i\in A,j\in S}\delta(i,j),\qquad
g(S)=\min_{T\in{\cal C}}d_{3,4}(S,T),\qquad
a=\min_{S\in{\cal B}}f(S),\quad b=\min_{S\in{\cal B}}g(S).
\]
If \(D\not\subset S\), then \(g(S)=0\), since an allowed terminal triple contains \(S\). If \(D\subset S\), equation (2) gives
\[
g(S)=\min_{\substack{e\in D\\q\in V\setminus S}}\delta(e,q). \tag{3}
\]
The composition assertion is
\[
a+b>0\quad\Longrightarrow\quad
\min_{S\in{\cal B}}\{f(S)+g(S)\}\le2(a+b). \tag{4}
\]

### Case I: \(b>0\)

Equation (3) and positivity of the distances imply \(D\subset S\) for every \(S\in{\cal B}\). Thus \(|D|\le2\). If \(|D|=2\), the family \({\cal B}\) is the singleton \(\{D\}\), so the left side of (4) equals \(a+b\).

It remains that \(D=\{e\}\), and all pairs contain \(e\). Choose \(S_a\) attaining \(f(S_a)=a\) and \(S_b\) attaining \(g(S_b)=b\). If they coincide, use this common pair. Otherwise write
\[
S_a=\{e,p\},\qquad S_b=\{e,q\},\qquad p\ne q.
\]
Choose \(x\in V\setminus S_b\) such that \(\delta(e,x)=b\). If \(x\ne p\), then \(x\notin S_a\) as well, and \(g(S_a)\le b\). Hence \(f(S_a)+g(S_a)\le a+b\).

If \(x=p\), then \(\delta(e,p)=b\). Because \(e\in S_b\),
\[
f(S_b)\le\operatorname{dist}(e,A).
\]
If a minimizing incidence for \(f(S_a)=a\) uses \(e\), this right side equals \(a\). If it uses \(p\), the triangle inequality gives
\[
\operatorname{dist}(e,A)\le\delta(e,p)+\operatorname{dist}(p,A)=a+b.
\]
Consequently \(f(S_b)+g(S_b)\le a+2b\le2(a+b)\). This case covers both \(a=0\) and \(a>0\).

### Case II: \(b=0,\ a>0\)

Strict positivity of all mass gaps implies
\[
A\cap\bigcup_{S\in{\cal B}}S=\varnothing.
\]
If \(|A|\ge2\), there is at most one two-element subset of \(V\setminus A\), so nonemptiness forces \({\cal B}\) to be a singleton. The desired equality then follows. Otherwise \(A=\{i\}\), and all allowed pairs lie in the three-point set \(V\setminus\{i\}\).

Choose \(S_a=\{j,\ell\}\) with \(f(S_a)=\delta(i,j)=a\). If \(g(S_a)=0\), use \(S_a\). Otherwise \(D\subset S_a\). If \(j\in D\), the allowed triple omitting \(j\), together with the vacant cut \(i\), gives
\[
g(S_a)\le\delta(j,i)=a,
\]
so \(f(S_a)+g(S_a)\le2a\).

If \(j\notin D\), then \(D=\{\ell\}\). Since \(b=0\), an allowed pair with zero \(g\) exists and must omit \(\ell\). It also omits \(i\), because every allowed pair does. If \(h\) is the remaining point of \(V\setminus\{i,j,\ell\}\), the only possible such pair is \(\{j,h\}\). For this pair, \(f(\{j,h\})\le\delta(i,j)=a\) and \(g(\{j,h\})=0\). This completes the exhaustive proof of (4).

For the frozen Shannon task, substitute the admissible one-cut outputs for \(A\), the admissible two-cut outputs for \({\cal B}\), and the admissible three-cut outputs for \({\cal C}\). Equations (1)–(2) identify the abstract distances with the original all-path cumulative recourse distances. No alteration of \(U_k\), the fixed quality factor 2, the token convention, or the allowed operations is made. The source-side arguments must still establish nonemptiness of the families and of the positive-denominator domain.

## 3. Complete resource path associated with (4)

Select the common \(S=P_3\) supplied by the proof, an initial cut \(i\in A\) attaining \(f(S)\), and a terminal triple \(T\in{\cal C}\) attaining \(g(S)\). Execute the upper constructions in (1) and (2). These share the actual state \(P_3\), rather than using different independently selected middle outputs.

- There are exactly two ordinary splits, one per capacity stage.
- There is at most one E in the 2-to-3 stage and at most two E in the 3-to-4 stage: total \(J\le3\).
- Every move is charged by its actual mass-coordinate distance. Total charge is exactly \(f(S)+g(S)\le2(a+b)\), including any same-atom recrossing across the stages.
- All E moves occur before that stage's S. Under the frozen one-buffer implementation, stage 2-to-3 uses at most three resident cells, and stage 3-to-4 uses at most four. The final output itself has four cells. Thus this particular serial realization has global resident peak four, within the frozen bounds \(K+1=4\) and \(K+1=5\).

For each executed E, record its actual pre-state \(Q\), adjacent cells \(L,R\), merged state
\[
Q^-=(Q\setminus\{L,R\})\cup\{L\cup R\},
\]
and post-state \(Q'\). Their exact risks are
\[
R(Q),\qquad R(Q^-)=R(Q)-r(L)-r(R)+r(L\cup R),\qquad R(Q').
\]
Buffer preparation and retirement repeat either \(Q\)'s or \(Q^-\)'s prediction risk exactly as in the frozen protocol; no distinct active state is suppressed. Each S adds its before/after risk, with no increase on committing the refinement. If the first-stage E is used, its merged state is the single cell \([1,5]\), with risk \(h(\sum_i m_ix_i)\). Every listed state is a deterministic partition of the original source, so its absolute risk is at most \(h(\sum_i m_ix_i)\). This elementary ceiling is not a uniform risk ratio relative to \(U_3\) or \(U_4\). Each normalized intermediate risk must use its actual stage's original \(U_K\).

The source table, prefix coordinates/statistics, family selection, risk evaluations, token records, and candidate reports are separate offline computation and storage. The E count does not certify low total implementation cost or a neural training advantage.

## 4. Failed counterexample route and zero-domain distinction

The attempted divergent construction required independent cheap paths to use different pairs \(S,S'\), while every shared-pair path crossed a heavy atom. Four cut sites impose two constraints: positivity of \(a\) forces every allowed singleton outside every allowed pair, leaving at most three sites for the pair family; positivity of \(b\) forces every allowed pair to contain the same one or two omitted sites. The proof above shows that one cheap independent shift then repairs an admissible common-pair choice at at most twice the independent total. Thus no positive-denominator counterexample can be produced by separating heavy cut gaps and small cut gaps, even for arbitrary nonempty families.

The condition \(a+b>0\) cannot simply be dropped for arbitrary families. For instance, the abstract families
\[
A=\{1\},\qquad {\cal B}=\{\{1,2\},\{3,4\}\},\qquad {\cal C}=\{\{1,3,4\}\}
\]
have \(a=b=0\), while each available shared pair has \(f+g>0\). This is only an abstract family example. It does not assert that these exact families arise from the frozen Shannon thresholds, and it is not a counterexample to the positive-denominator question.

All statements here remain author-stage deductions. The eventual batch-level independent review must be performed by an agent who did not participate in these proofs. This manuscript is stable after the text-escaping repair and will not be changed before that review unless the parent explicitly requests a correction.
