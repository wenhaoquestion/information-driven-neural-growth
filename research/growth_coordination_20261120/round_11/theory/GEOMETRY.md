# Which interaction directions does a singleton open?

On the full signed cube an added factor preserves every forecast exactly when its vector has at most one nonzero coordinate. A singleton at \(k\) opens only pairs containing \(k\) to first order. Some of these directions may already be available to the incumbent. A disjoint target can still give a downhill direction at second order, and two stochastic updates can already move its mean coefficient toward the target. [Preliminary birth calculation](../../round_10/checks/factor_birth.md) · [Executable checks](check_geometry.py)

## Preserving predictions and counting directions

Hold the existing parameters fixed and take a finite parent logit. Since the logistic function is strictly increasing, the condition for preservation is \(Q_v(z)=0\) on the forecast support. Write \(X_2\) for the matrix with entries \(z_i z_j\) on the supported inputs and \(\beta(v)=(v_i v_j)_{i<j}\). The exact condition on any finite support is \(X_2\beta(v)=0\). On the full signed cube the columns are orthogonal, so all products \(v_i v_j\) must vanish. A zero vector satisfies this and has zero Jacobian. At a nonzero singleton \(v=ce_k\),

\[
 DQ_v[d](z)=c\sum_{j\ne k}d_jz_kz_j .
\]

There are \(J-1\) independent functions in this tangent space on the full cube. On a restricted support the tangent dimension is the rank of the matrix of the remaining \(J-1\) signs, since multiplying its rows by \(cz_k\) is invertible. In a route with \(z=(a,a,b,b)\) the singleton at index zero has derivatives proportional to \(1,ab,ab\). One duplicates the intercept and two describe the same direction. The dense vector \((1,-1,1,1)\) also gives zero \(Q_v\) on this support. For a nonuniform feature law the leaf Jacobian's second moment matrix is \(c^2\mathbb E[z_{-k}z_{-k}^{\mathsf T}]\). Its trace stays one with the registered seed even when its rank falls or one direction receives most of its weight.

The joint model's dimension can grow by less than the newborn tangent rank. If \(u\) is the incumbent factor, symmetry of the quadratic gives \(DQ_u[v]=DQ_v[u]\). When the incumbent represents only \(AB\) using two nonzero coordinates, its tangent is spanned by the single product \(AB\) and the \(J-2\) functions \(u_A z_Az_j+u_B z_Bz_j\), \(j\notin\{A,B\}\). The intersection with a singleton's tangent has dimension one. For \(k=A\) or \(B\), the shared direction is \(AB\); for \(k\) outside the pair, it is the indicated coupled function at \(j=k\). Thus the newborn adds **\(J-2\) locally new directions** beyond the incumbent factor. If the incumbent is itself a singleton on \(k\), the two tangents coincide. Two factors with free supports can eventually represent \(AB\) and \(CD\) separately. [Capacity bounds for the registered laws](../checks/capacity.md)

## How much information from confirmation survives installation?

The selected arm records one endpoint of the confirmed pair in its initial vector. Conditional on the same parent state, installation time and chosen endpoint, changing the other endpoint leaves the new factor and its optimizer identical. The confirmation establishes evidence about the *product* on earlier rows. No signed coefficient or evidence from those rows initializes the added factor. If selected and blind choose the same coordinate, their entire subsequent trajectories agree on a shared stream, by induction on forecast and update. [Intervention and endpoint generators](../prototype/API.md)

Write \(m_{ij}=\mathbb E[(Y-p)z_i z_j\mid\text{pre-birth history}]\) for the forecast error on a fresh input, conditional on the route. At a fixed singleton the squared norm of the **mean likelihood gradient** is \(c^2\sum_{j\ne k}m_{kj}^2\). This differs from the expectation of the per-example squared norm. For a true isolated residual edge and a uniformly drawn endpoint from the \(D\) distinct eligible coordinates, the blind anchor touches the edge with probability \(2/D\) if both endpoints are in that set. With a confirmed true edge the selected anchor touches it with certainty. These probabilities average over an independent endpoint assignment. Once the route's reproducible seeds and pair are given, the installed coordinate is known. The expected parameter motion after the coordinatewise optimizer also involves the conditional residual distribution. [Optimizer calculation](OPTIMIZER.md)

Different coordinate IDs can also learn exactly the same function. Suppose \(z_b=\tau z_a\) on every future route visit, with \(\tau\in\{-1,+1\}\). Let \(P\) swap \(a,b\) with both swap entries equal to \(\tau\), leaving other coordinates fixed, so \(Pz=z\). The two newborns satisfy \(v^{(b)}=\tau P v^{(a)}\) initially. This relation preserves \(Q\), and their likelihood-plus-ridge gradients obey the same transformation. The clip is odd, and squared gradients and accumulators undergo the corresponding unsigned permutation. The simultaneous update preserves the relation and every issued forecast on this route in exact arithmetic. Permuting a floating-point dot product can change the rounding of its sum. The checker exercises both signs for 128 updates and then queries an input outside the restricted support, where the predictions separate.

## What happens at a disjoint anchor

Consider an independent fair cube, parent probability \(1/2\) and truth \(q=1/2+m z_i z_j\), with \(k\notin\{i,j\}\) and \(0<|m|<1/2\). The newborn likelihood gradient has mean zero at \(ce_k\). If the fair incumbent is held fixed and the newborn trains on the exact population gradient, all leaves stay zero, even as ridge shrinks the anchor. To inspect the loss near this point hold the incumbent and \(v_k=c\) fixed and give the two target leaves coordinates \(t, st\) for \(s=\pm1\). The added logit is \(ct z_k(z_i+s z_j)+st^2 z_i z_j\). Its second moment under the uniform cube is \(2c^2t^2+t^4\). The directional change in expected regularized log loss satisfies

\[
 L(t)-L(0)=(c^2/4+\lambda-sm)t^2+O(t^4),\qquad
 L(t)-L(0)\le(c^2/4+\lambda-sm)t^2+t^4/8 .
\]

For the bound, the linear term in log loss averages to \(-smt^2\), added factor ridge costs \(\lambda t^2\), and the log-partition function has curvature at most \(1/4\). At the origin its curvature equals \(1/4\) and its third derivative is zero, giving the expansion. When \(|m|>c^2/4+\lambda\) the aligned direction lowers expected loss for small enough \(t\), while the opposite direction increases it. With \(J=5,\ c=1/2,\ |m|=1/4\), the coefficients of \(t^2\) are \(-0.1874\) and \(+0.3126\). This is a statement about curvature in the two-leaf slice, with a fixed anchor value; ridge gives the anchor itself a slope.

For a stochastic example take \(J=4\), newly seeded coordinate 0, incumbent factor \((0,0.3,0,0)\), zero main effects and baseline logit zero. Use unit initial accumulators and the registered rates, ridge and clip. The missing pair is (2,3), disjoint from both singletons. Each training row draws four independent signs and a label with probability \(1/2+mz_2z_3\). The incumbent and main effects update from the same pre-label forecast as the newborn. Enumerating all \(32^2=1{,}024\) two-row paths gives the following newborn coefficients averaged over both rows.

| \(m\) | Mean coefficient after one update | RMS coefficient after one update | Mean coefficient after two updates |
|---:|---:|---:|---:|
| +0.25 | 0 | 0.000769231 | +0.00003194447 |
| 0 | 0 | 0.000769231 | 0 |
| −0.25 | 0 | 0.000769231 | −0.00003194447 |

The first update already gives the disjoint pair a random coefficient whose mean is zero. The second update makes its mean sensitive to the signal's sign. This example starts from a specified incumbent state to isolate learning after installation. The [forward-confirmed example](FAILURE.md) reaches its opening through the actual gate.

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_11/theory/check_geometry.py --prototype
~~~
