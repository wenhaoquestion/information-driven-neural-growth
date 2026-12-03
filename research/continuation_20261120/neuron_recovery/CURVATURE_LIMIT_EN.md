# Identical splitting curvature, opposite finite-step outcomes

Two binary prediction problems can have the same parent, population risk, full parameter gradient, full parameter Hessian and splitting matrix, yet disagree on whether the same finite split improves population risk. Both parents below are genuine local minimizers within the width-one model. The disagreement persists after one full population gradient update of the children at learning rate 0.025. There is also a single-population example with two minimum-eigenvalue directions and opposite finite-step gains.

## Two populations with a simple negative eigenvalue

Let the three input magnitudes 0, 1, 2 each have probability 1/3, with equal conditional probabilities for either sign at positive magnitudes. Use the scalar-input model
$$
 f(x)=a\tanh(b+wx)+c,\qquad
 (w,b,a,c)=(0,\operatorname{atanh}(1/2),1,-1/2).
$$
The parent logit is zero everywhere. Define two conditional Bernoulli laws by writing $e_j=1/2-p(Y=1\mid |X|=j)$. Set
$$
 (e_0,e_1,e_2)=(3s-1/8,\ 1/8-4s,\ s),\qquad s\in\{-1/16,+1/16\}.
$$
The respective positive-label probabilities are $(13/16,1/8,9/16)$ and $(7/16,5/8,7/16)$. Each table extends to a smooth binary teacher on the real line. Interpolate $\operatorname{logit}p_j$ by a quadratic polynomial $P$ in $j^2$ and set $p(x)=\sigma(P(x^2))$. The two teachers share an architecture and input law.

For the augmented input $\bar x=(x,1)$, both sources give
$$
 \mathbb E e=0,\qquad \mathbb E eX=0,\qquad \mathbb E e X^2=1/24.
$$
At the common parent $\tanh''b=-3/4$. Its splitting matrix in the $(w,b)$ coordinates is therefore
$$
 S=\mathbb E[e\,a\,\tanh''(b+wX)\bar X\bar X^\top]
   =\begin{pmatrix}-1/32&0\\0&0\end{pmatrix}.
$$
The input-weight axis is the unique minimizing direction up to sign. Both parent risks are $\ln 2$ and both gradients vanish. Their ordinary full Hessians also coincide. In the cross-entropy Hessian formula, the term from $\sigma'(f)\nabla f\nabla f^\top$ is identical, while every entry of the term containing $e\nabla^2 f$ is determined by the three matched moments above. The splitting matrix is a separate object from that ordinary Hessian. The local directional expansion for a symmetric split is the one analyzed by [Wu, Wang and Liu, NeurIPS 2019](https://proceedings.neurips.cc/paper/2019/hash/3a01fc0853ebeba94fde4d1cc6fb842a-Abstract.html).

To check local optimality of the width-one parent, reparameterize its offset by $g=c+a\tanh b$, giving $f=g+a(\tanh(b+wx)-\tanh b)$. At $g=w=0$, the gradient in $g,w$ vanishes for every nearby $a,b$ by the first two matched moments. At the stated parent the $g,w$ Hessian is diagonal with entries $1/4$ and
$$
 (1/4)(3/4)^2(5/3)-1/32=13/64.
$$
The first term uses $\mathbb E X^2=5/3$. By continuity this two-dimensional Hessian stays uniformly positive definite in a neighborhood of all four parameters. For each nearby $a,b$, Taylor expansion in $g,w$ about zero gives $R\ge\ln2$ in that neighborhood. Parameters $a,b$ remain unidentified along the constant-predictor manifold, so the local minimum is non-strict.

### Finite action

Split into two children with output weights $1/2$, hidden biases $b$ and input weights $\pm\epsilon$, with $\epsilon=b=\operatorname{atanh}(1/2)$. Their combined logit is
$$
 d(x)=[\tanh(b+\epsilon x)+\tanh(b-\epsilon x)]/2-1/2 .
$$
The logits at magnitudes 0, 1 and 2 are $0,-1/10,-2/7$, using $\tanh(2b)=4/5$ and $\tanh(3b)=13/14$. Write $G_s$ for parent population loss minus split population loss in nats. The identity $\ell(d,p)=\ln2+(1/2-p)d+\ln\cosh(d/2)$ gives
$$
 3G_s=1/80-4s/35-C,\qquad
 C=\ln\cosh(1/20)+\ln\cosh(1/7).
$$
The bounds $1/99\le C\le 1/800+1/98$ follow from $\cosh u\ge1+u^2/2$, $\ln(1+y)\ge y/(1+y)$, and $\ln\cosh u\le u^2/2$. The resulting certified bounds are
$$
 G_{-1/16}\ge 107/39200>0,\qquad
 G_{+1/16}\le-263/166320<0 .
$$
These are two evaluations of the same action at the unique most negative direction and the same step size. Since the full two-jet at the parent agrees, a decision rule based only on these local quantities receives identical inputs.

### One step of joint recovery preserves the disagreement

Now let both children train, including their input weights, biases and output weights and the shared scalar intercept. Use one full population gradient-descent step at $\eta=1/40$ with the same ordinary logistic cross-entropy as above. On either update segment both output coefficients have magnitude at most 1, since they start at $1/2$ and each output-coefficient gradient has magnitude at most 1.

For $\|\bar x\|\le\sqrt5$ and $|a_j|\le1$, the squared logit-gradient norm is at most 13. The intercept contributes 1, the two output weights contribute at most 2, and the two hidden parameter pairs contribute at most 10. In each hidden-unit block the logit Hessian norm is at most $2\|\bar x\|^2+\|\bar x\|$, using $|\tanh''|\le2$ and $|\tanh'|\le1$. The two blocks act on disjoint coordinates. Consequently the population-risk Hessian norm is bounded by $13/4+10+\sqrt5<17$. At this step size the usual descent inequality guarantees that the initially improving action still improves.

For the initially harmful source, at magnitudes 0, 1, 2 the initial split residuals $|\sigma(d_j)-p_j|$ are bounded by $1/16,\,3/20,\,1/16$. This follows from monotonicity and $0\le\sigma(0)-\sigma(-u)\le u/4$. The squared logit-gradient norm at the split itself is bounded by $11/2$ because each $a_j=1/2$. Thus the squared *population* gradient norm is at most $(11/2)(11/120)^2=1331/28800$. A two-sided Taylor bound limits the risk reduction in that update to
$$
 \eta(1+17\eta/2)\,\|\nabla R\|^2
 \le (97/3200)(1331/28800)
 <263/166320.
$$
The possible recovery is smaller than the initial harm.

The statement compares the trained children against their own common stationary parent. It gives a finite-horizon counterexample for ordinary gradient descent. It leaves the empirical 200-step Adam outcomes in the accompanying experiment an empirical question. Global minimization over the unrestricted width-two class can always attain at least the parent's performance by cloning it. Here a sufficiently small split actually improves each population since both have the same negative curvature.

## One smooth teacher with two equally steep directions

The ambiguity can also occur within one source in two dimensions. Give the five groups $0,\pm(1,0),\pm(2,0),\pm(0,1),\pm(0,2)$ equal mass 1/5 and split the pair masses evenly. Assign residuals $1/2-p$ to these groups in the order
$$
 (-1/4,\ 3/8,\ -1/16,\ -1/8,\ 1/16).
$$
A smooth logit extending this table can be written as $c+P_1(x_1^2)+P_2(x_2^2)$, using quadratic polynomials with zero constant terms to match the two values on each axis. Use the same constant-logit parent with $w=(0,0)$. The residuals sum to zero, and each axis-weighted second residual moment is $1/40$. The splitting matrix in the two weights and bias is $\operatorname{diag}(-3/160,-3/160,0)$. Splitting along either axis at the previous amplitude affects only its two nonzero magnitude groups. The respective gains are $(11/560-C)/5>0$ and $(3/560-C)/5<0$. Thus choosing among tied minimum eigenvectors can reverse the actual finite-step effect even when the teacher is fixed. The preceding one-dimensional construction establishes the cross-source failure with a *simple* eigenvalue.

## Sufficient information for a finite-step decision

There is a useful positive counterpart. Fix a parent, one selected hidden unit of output weight $a$, and a unit parameter direction $v$. Let $q=v^\top\bar X$, $\lambda=v^\top S v$, and assume the activation has bounded second and fourth derivatives $D_2,D_4$ on the segments used by the split. If the two children keep half the output weight each, then
$$
 \left|R_{\rm split}-R_{\rm parent}-\frac{\epsilon^2}{2}\lambda\right|
 \le \epsilon^4\,\mathbb E q^4
 \left(\frac{|a|D_4}{24}+\frac{a^2 D_2^2}{32}\right).
$$
Indeed the symmetric change of logit differs from $a\epsilon^2q^2\phi''/2$ by at most $|a|D_4\epsilon^4q^4/24$. Its absolute size is at most $|a|D_2\epsilon^2q^2/2$. The binary cross-entropy has absolute first derivative at most 1 and second derivative at most 1/4, yielding the displayed bound. For a selected negative $\lambda$, a strict upper bound on the right side below $-\epsilon^2\lambda/2$ certifies a population improvement at that amplitude. Subsequent updates known to decrease that same population objective preserve the improvement. The experiment selects with empirical gradients and trains with Adam, so both the population approximation and the behavior of those updates require their own evidence.
