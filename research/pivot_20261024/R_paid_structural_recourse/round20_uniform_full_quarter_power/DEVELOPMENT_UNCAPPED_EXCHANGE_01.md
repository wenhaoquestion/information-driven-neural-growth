# R20 actual first development: uncapped chain supermodularity

Author /root/r20_uncapped_exchange. This is a collaborating derivation snapshot, not a formal review. It is written before the polished appendix and is to remain immutable.

The frozen R20 inputs have all been read. The accepted unrestricted fixed-current exact-target geometry gives a maximum-overlap target Q whose changed common-cut blocks begin/end with Q and have no PP. Unlike R19, arbitrary QQQ runs are allowed.

Split at every QQ. Each resulting task is an alternating chain q0<p1<q1<...<pr<qr. A task can have r=0, including arbitrarily long runs of such zero-P tasks. There are d=b-a tasks. Processed-task subset S defines the mixed cut set retaining common cuts, all old P cuts of unprocessed tasks, and all Q cuts of processed tasks.

New key observation: introduce the mathematical common refinement H(S) whose cut set is ALL old P cuts together with all Q cuts of processed tasks. H is a scalar risk comparison, not an actually resident second model, a free refinement installation, or an allowed deletion transaction.

True ordered interval risk is supermodular as a function of inserted cuts. For a proposed gap q with current neighbors l<q<r, its risk reduction is
\[
 \Delta(l,r;q)=c(l,r)-c(l,q)-c(q,r).
\]
As more surrounding cuts are inserted, l moves right and r moves left. Strict interval Monge shows that Delta cannot increase. Hence the risk's insertion marginal cannot decrease, which is supermodularity. Grouping disjoint Q-cut sets into tasks preserves this property, so H(S) is supermodular in S.

For a processed task, every old p_i lies strictly between neighboring target cuts q_(i-1),q_i. Both target cuts have been inserted into H(S), there is exactly one old P cut between them, and no cut from any other task can lie in that interval. Thus passing from the comparison refinement to the mixed cut set adds precisely the unary quantity
\[
 \tau_e=\sum_{i=1}^r
 [c(q_{i-1},q_i)-c(q_{i-1},p_i)-c(p_i,q_i)].
\]
This sum is independent of every other task's status, and for r=0 it is zero. Therefore
\[
 R(P(S))=H(S)+\sum_{e\in S}\tau_e
\]
is supermodular for arbitrary old cell lengths, without a two-task-interface or degree bound. No polynomial interaction expansion or claim that long cells have only pair interactions is needed.

Consequently G(S)=R(P)-R(P(S)) is submodular. Sum of remaining current marginals dominates G(all)-G(S). Choosing a remaining task of maximal CURRENT gain makes every j-task output satisfy
\[
 R(P(S_j))\le (1-j/d)U_a+(j/d)U_b.
\]

The actual execution is separate from the comparison refinement: move the original old tokens p_i left to q_(i-1) in increasing order and then S at q_r, or right to q_i in decreasing order then S at q_0. The same token is restored at each target; no old token is deleted. Every other task's cuts remain outside this chain's span, even for long Q runs. Both routes are legal in any task order and have the same mixed endpoint. A zero-P task is one S.

The two route fees sum to (q_r-q_0)/N. Selecting the cheaper direction and summing disjoint chain spans gives actual batch mass at most
\[
 \frac1{2N}\sum_e(q_{e,r_e}-q_{e,0})\le\frac12.
\]
More locally this is at most half the sum of original masses of changed common-cut blocks; the chain-span expression is the sharper actual certificate. All repeated moves in later batches remain charged. The batch endpoints are shared physically.

This establishes an unconditional exact-endpoint chord batch if the accepted unrestricted compatibility geometry is included/proved. It does NOT count the needed batches, prove an original from-capacity-2 entropy envelope, or settle the full quarter-power endpoint.

Development failure preserved: trying to carry R19's pairwise shared-triple expansion directly into a long old cell is unjustified. Long Q runs can produce arbitrary-order interactions. The common-refinement-plus-unary identity avoids that false restriction.

Read-only previous files actually opened: R19 AUTHOR_TRIPLE_EXCHANGE.md and R6 COORDINATOR_ACCEPTANCE.json. All scientific numerical/source/candidate evaluation, enumeration/scans, simulation/training and external operations are zero. STOP was absent immediately before this write. No M70, old delivery or global control was edited or accessed beyond the stated sources.
