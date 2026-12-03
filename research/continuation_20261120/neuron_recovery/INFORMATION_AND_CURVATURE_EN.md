# Exact feature information and exact curvature together can give the wrong finite-split decision

Can true information gain remove the ambiguity in a negative splitting eigenvalue? Two explicit binary populations give *the same value for both quantities*. They have the same parent, gradient, ordinary Hessian, splitting matrix, input distribution and candidate predictors. The same finite action strictly raises risk in one population and strictly lowers it in the other. Risk here is population binary log loss in nats.

## The identity behind the question

Let a parent feature $Z$ and child feature $W$ satisfy $Z=f(W)$. For any parent and child probability reports $q_Z,q_W$, write $K(U,q)=\mathbb E D(P(Y\mid U)\|q(U))$. Then
$$
R(q_Z)-R(q_W)=I(Y;W\mid Z)+K(Z,q_Z)-K(W,q_W).
$$
This follows by taking conditional cross-entropies at each feature. Even if the parent is calibrated, a fixed child's report must pay its own conditional KL error. With an unrestricted, population-optimal readout on each representation the two KL terms are zero and the gain equals conditional information. The example measures the actual tied readout that the split creates.

## Two worlds with identical inputs to the decision

Let $J=|X|$ be uniform on $0,1,2,3,4,5$. Conditional on a positive $J$, the signs of $X$ are equally likely. Let $r_j=1/2-P(Y=1\mid J=j)$, and set

| Magnitudes | World + | World − |
|---|---:|---:|
| 0 and 5 | $+3/8$ | $-3/8$ |
| 3 and 4 | $-3/8$ | $+3/8$ |
| 1 | $-1/8$ | $-1/8$ |
| 2 | $+1/8$ | $+1/8$ |

All Bernoulli probabilities lie strictly between 0 and 1. The conditional laws can be extended to smooth functions on the real line by interpolating the six logits by a polynomial in $x^2$, then applying the logistic function.

The parent logit is $f=a\tanh(b+wX)+c$ with $a=1$, $w=0$, $b=\operatorname{atanh}(1/2)$, $c=-1/2$. Its prediction is the true constant marginal $1/2$, so its risk is $\ln2$ in either population. The identity $0^2+5^2=3^2+4^2$ makes the moment $\mathbb E[rX^2]=1/16$ the same; also $\mathbb E r=\mathbb E[rX]=0$. The population splitting matrix in coordinates $(w,b)$ is $\operatorname{diag}(-3/64,0)$ in both worlds. Their full gradients vanish and their ordinary Hessians coincide: the only outcome-dependent terms in the second derivative are linear in those three moments.

The parent is a local minimizer within the width-one model. Use the offset parameter $u=c+a\tanh b$, so that $u=w=0$ gives a constant zero logit for every nearby $a,b$. The derivatives in $(u,w)$ vanish there by symmetry and centering. At the stated point its Hessian in these coordinates is $\operatorname{diag}(1/4,159/128)$, using $\mathbb E X^2=55/6$. It remains positive definite in a neighborhood by continuity, which gives a non-strict local minimum in all parameters.

Split with half the original output weight on each child and input weights $\pm b$. The first child's activation alone is strictly monotone in $X$, so the child feature pair recovers $X$ exactly. Even the scalar deployed logit
$$
g_j=\tfrac12[\tanh(b+bj)+\tanh(b-bj)]-\tfrac12
=-\frac{3}{8}\frac{\tanh^2(bj)}{1-\tanh^2(bj)/4}
$$
is strictly decreasing in $j$ and recovers $J$. The conditional label distribution depends only on $J$. Thus the population feature information gain, also attainable from the scalar score, is identical in both worlds:
$$
I(Y;W\mid Z)=\ln2-[4h(1/8)+2h(3/8)]/6>0 .
$$

## The signs for the tied readout

Let $\Delta=R_{\rm split}-R_{\rm parent}$, so positive values mean harm. $g_0=0$, $g_1=-1/10$, $g_2=-2/7$. Set $C=\sum_{j=0}^5\ln\cosh(g_j/2)$. The logistic loss identity gives
$$
6\Delta_{\pm}=C+(g_2-g_1)/8\ \pm\ 3(g_5-g_3-g_4)/8.
$$
Using $\tanh(jb)=(3^j-1)/(3^j+1)$ gives $|g_3|=169/410>2/5$, $|g_4|=200/427>9/20$, $|g_5|<1/2$. Hence $3(g_5-g_3-g_4)/8>21/160$. Also $(g_2-g_1)/8=-13/560$ and $0\le C\le (1/100+4/49+3/4)/8=1031/9800$ by $\ln\cosh z\le z^2/2$. Consequently
$$
\boxed{\Delta_+>121/6720>0.0180,\qquad
       \Delta_-<-1931/235200<-0.0082.}
$$
Any rule receiving only those common summaries and the proposed action must make the same determination in both worlds. The signs certify a failure of any universal rule of this form for the **finite, prescribed readout**. At sufficiently small step size, both tasks improve in the negative-curvature direction. An explicit fourth-order sufficient condition and a separate example covering one gradient update are given in the [companion proof](CURVATURE_LIMIT_EN.md). The 200-step empirical result is measured separately in the [recovery study](RESULT.md).
