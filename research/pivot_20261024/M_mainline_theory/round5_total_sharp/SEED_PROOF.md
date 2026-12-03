# Candidate four-cell entropy merge lemma and total-risk closure
Coordinator derivation, 2026-10-25. Candidate pending independent proof integration. Natural logarithms.

Let four aggregate cells have masses m_i >= gamma, sum_i m_i <= 1, and sorted interior Bernoulli centroids 0 < x_1 <= x_2 <= x_3 <= x_4 < 1. Let H_i=m_i h(x_i), H=sum H_i and J_ij=(m_i+m_j)h((m_i x_i+m_j x_j)/(m_i+m_j))-H_i-H_j.
Set L=log(1/gamma)>=1, t=1/(L+1)<=1/2, C=(L+1)/log(L+1).
Claim: min(J_12,J_23,J_34) <= C H.

If x_2 <= t, put z=m_1 x_1+m_2 x_2, M=m_1+m_2, s=log(1/x_2). Then z>=gamma x_2 and M<=1, hence log(M/z)<=L+s. The elementary entropy upper bound h(q)<=q(log(1/q)+1) gives Phi(M,z)<=z(L+s+1). Since x_1,x_2<=x_2, the original entropy H_1+H_2>=z s. Subtracting yields J_12<=z(L+1)<=((L+1)/s)(H_1+H_2)<=C H. All inequalities non-asymptotic.
If 1-x_3<=t, reflect the last pair to get J_34<=C H.
Otherwise x_2>t and x_3<1-t. Both centroids belong to [t,1-t], so H_2+H_3>=(m_2+m_3)h(t). Bound J_23 by merged risk <=(m_2+m_3)log2. Finally h(t)>=t log(1/t)=log(L+1)/(L+1), so J_23<=(log2)C(H_2+H_3)<=C H.

For the original six-state source with p_i>=gamma, six distinct interior posteriors, an optimal at-most-four partition has exactly four nonempty cells (otherwise split an unequal-posterior cell strictly improving entropy). Their masses are at least gamma and their internal entropies sum to the fine flat TOTAL risk V. Merge the pair supplied by the lemma to get a three-cell partition with risk <=(1+C)V.
Let U be the three-cell flat total optimum. Since U>=V>0, u=U/V>=1. Preserving a three-cell optimum and refining to four gives price <=u, with no assumption on contiguous cells. Preserving the four-cell optimum and merging as above gives price <=max(1,(1+C)/u). Thus tau<=min(u,max(1,(1+C)/u))<=sqrt(1+C).
All admissible six-state gamma satisfy gamma<=1/6, so L>=log6>1. As gamma tends to zero, bound is (1+o(1))*sqrt(L/logL).
Together with M4's already proved family, whose minimum mass is exactly gamma=e^-L and price is asymptotic to sqrt(L/logL)/(2+2log2), this would establish T_6(gamma)=Theta(sqrt(L/logL)). The leading optimal constant is not established. Arbitrary fine/coarse cells are allowed and all denominators include the original Bayes baseline.

The four-aggregate cheap-merge lemma concerns H equal to aggregate TOTAL entropy, not excess distortion. It requires four cells; applying it to only three would be invalid. This is the boundary needed when comparing Phase4 capacity2/3 with capacity3/4. No numerical check or external novelty claim is made.

