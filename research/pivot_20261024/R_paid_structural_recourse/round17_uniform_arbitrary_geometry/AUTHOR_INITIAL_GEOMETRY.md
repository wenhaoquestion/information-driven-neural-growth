# R17 root author: a small-entropy separator and a universal discrete coefficient

Participating author derivation, not formal review. This is the first stable write. The live STOP file was absent before work and before this write. Only the R17 directory is written. The all-source-in-the-uniform-domain quarter-power endpoint remains unresolved.

## 1. Statements on the original finite source

Let \(N\ge5\), \(m_i=1/N\), and \(0<x_1<\cdots<x_N<1\). Keep the original TOTAL \(H_0=N^{-1}\sum h(x_i)\), unrestricted at-most-\(k\) \(U_k\), and \(0<\varepsilon\le1/2\). Put
\[
 \theta_i=\arcsin\sqrt{x_i},\quad \Delta_i=\theta_{i+1}-\theta_i.
\]
When both posterior halves are occupied, let \(r=\max\{i:x_i\le1/2\}\); the one exceptional gap is r. If only one half is occupied, there is no exceptional gap.

**A. Small-entropy original-quality separator.** If both halves are occupied and
\[
 H_0<\frac1{16N^3},
 \tag{1}
\]
then every actual qualifying output at every required capacity contains the original gap r. In particular, the free qualifying two-cell state has exactly this cut. Every original exact optimum has a representative containing it; indeed no partition with a cell mixing the two halves can attain any \(U_k\), \(k\ge2\).

**B. A finite coefficient after the actual output cuts.** For every qualifying output \(P_k\), define its internal-gap sum by omitting every gap that is already a physical boundary:
\[
 E(P_k)=N^{-3/5}\sum_{i\notin\operatorname{cuts}(P_k)}\Delta_i^{2/5}.
\]
Then
\[
 \boxed{E(P_k)\le C_{\rm gap}H_0^{1/5},\qquad
 C_{\rm gap}=(2+16^{1/5})(\pi/2)^{2/5}.}
 \tag{2}
\]
The bound has no endpoint distance, entropy floor, spacing, shape, smoothness, or divisibility premise. It holds at every qualified output, including every eligible once-free P2. It does not claim a physical cost bound and does not constrain allowed transient states.

The same-half interpolation proof below was independently obtained by the finite-transfer and lower authors during author collaboration. This root contribution adds the original-quality separator and the all-qualified-output treatment of the missing central gap. No author-level cross-check is a formal independent review.

## 2. Pooling one near-endpoint half

First, concavity gives
\[
 h(x)\ge2(\log2)\min(x,1-x)\ge\min(x,1-x).
\]
Because each summand \(h(x_i)\le NH_0\), under (1) every reflected posterior is at most
\[
 \delta=NH_0<1/(16N^2).
 \tag{3}
\]
Thus every left-half posterior is at most delta and every right-half posterior is at least \(1-\delta\).

Consider any nonempty group of n left-half atoms and let \(\mu=n^{-1}\sum x_i\). Write \(h=f+g\), where \(f(x)=-x\log x\) and \(g(x)=-(1-x)\log(1-x)\). Since \(x_i\le n\mu\),
\[
 f(\mu)-\frac1n\sum_i f(x_i)
 =\frac1n\sum_i x_i\log(x_i/\mu)
 \le\mu\log n.
\]
Also \(0\le g(x)\le x\), because \(-\log(1-x)\le x/(1-x)\). Hence the Jensen gap of g is at most \(\mu\). The group's unnormalized gap and intrinsic risk therefore obey
\[
 G_{\rm group}\le\frac nN\mu(\log n+1),\qquad
 H_{\rm group}\ge\frac nN\mu\log(1/\delta).
\]
The same formulas apply to a right-half group after reflection. For n≤N, (3) and \(\log16=4\log2>2\) give
\[
 \frac{G_{\rm group}}{H_{\rm group}}
 \le\frac{\log N+1}{2\log N+\log16}<\frac12.
 \tag{4}
\]
All inequalities involve actual finite atoms; no source compression or free physical merging has occurred.

Apply (4) to the two entire halves as an offline feasible two-cell comparator. Its actual risk is below \(3H_0/2\). Therefore the original unrestricted optima satisfy
\[
 U_k\le U_2\le\frac32H_0,\qquad k\ge2.
 \tag{5}
\]
Every output qualifying at accuracy at most one half thus has risk at most \(9H_0/4\).

## 3. A crossing cell is too costly

A cell mixing the two halves contains some \(u\le\delta\) and \(v\ge1-\delta\). Its pair alone has risk
\[
 \frac2N h((u+v)/2).
\]
Since \(\delta<1/(16N^2)\le1/400\), this pair mean belongs to \([2/5,3/5]\). The inequality \(-\log z\ge1-z\) gives
\(h(z)\ge2z(1-z)\ge12/25>2/5\) there. Thus the pair risk exceeds \(4/(5N)\).

Merging additional atoms into this pair cannot reduce TOTAL risk below its pair risk: concavity yields risk of a union at least the sum of the subset risks, and all subset risks are nonnegative. The full partition consequently has
\[
 R(P)>\frac4{5N}.
 \tag{6}
\]
But by (1) and (5), every qualifying output would have
\[
 R(P)\le\frac94H_0<\frac9{64N^3}<\frac4{5N},
\]
a contradiction. This excludes a mixing cell even for a noncontinuous candidate partition, and proves Statement A for the physical continuous outputs.

The original optimum has an exact continuous representative: fixed-report binary cross-entropies are affine with ordered slopes, reassignment and refitting yield intervals, and strict concavity ensures exactly k cells. Its risk is at most U2, so the same argument forces the separator in each such optimum. This observation may justify a constrained-risk equality in this particular small-entropy regime. It does not force the separator in general sources.

No token has been added by this proof. Statement A refers to a cut already required in each qualifying output. It does not require the same token to occupy that cut throughout every allowed history, and does not impose a transient restriction.

## 4. Same-half discrete Fisher interpolation

Let G be the set of all adjacent gaps except r when an exceptional gap exists. Define a subprobability density on the actual Fisher intervals:
\[
 \rho(\theta)=\frac1{N\Delta_i}\quad
       \text{on }(\theta_i,\theta_{i+1}),\ i\in G,
\]
and zero elsewhere. Its total mass is \(|G|/N\le1\), and
\[
 \int\rho^{3/5}\,d\theta
 =N^{-3/5}\sum_{i\in G}\Delta_i^{2/5}.
 \tag{7}
\]
This is an analytic comparison density; it does not divide, move, or replace an original atom.

On the left half the function \(h(\sin^2\theta)\) is increasing, so a retained interval's average entropy is at most the entropy of its right endpoint. On the right half it is decreasing, so use its left endpoint. Those chosen endpoints are distinct: the left choices have indices at most r and the right choices at least r+1. This convention also handles an atom exactly at \(x=1/2\). If only one half is occupied, the same one-sided argument uses distinct endpoints. Hence
\[
 H_\rho=\int h(\sin^2\theta)\rho(\theta)\,d\theta\le H_0.
 \tag{8}
\]

The accepted R16 continuous density inequality, applied only under its stated density conditions, says that a probability density f satisfies
\[
 \int f^{3/5}\le2(\pi/2)^{2/5}
 \left(\int h(\sin^2\theta)f\right)^{1/5}.
\]
For the present subprobability density of mass m>0, normalize by m. Homogeneity gives the extra factor \(m^{2/5}\le1\). The zero-mass case is immediate. Therefore
\[
 N^{-3/5}\sum_{i\in G}\Delta_i^{2/5}
 \le2(\pi/2)^{2/5}H_0^{1/5}.
 \tag{9}
\]
This uses a proved continuous inequality to derive a finite gap-sum inequality; it does not infer a physical history from the density.

## 5. Absorbing or removing the central gap

If there is no exceptional gap, (9) already implies (2) for any output. If (1) holds and an exceptional gap exists, Statement A guarantees that gap is a physical output cut, so it is absent from \(E(P_k)\); again (9) suffices.

In the remaining case \(H_0\ge1/(16N^3)\), the sole exceptional term has the bound
\[
 N^{-3/5}\Delta_r^{2/5}
 \le16^{1/5}(\pi/2)^{2/5}H_0^{1/5},
\]
because \(\Delta_r<\pi/2\). Adding (9) proves (2). Omitting any further output cuts only decreases the positive sum. This covers every N and every original geometry in the frozen question.

## 6. What is still missing

Equation (2) controls a geometry coefficient that appears in local fourth-root budget heuristics. It does not turn an arbitrary cell into a Fisher-flat source, bound forced-boundary regret against original \(U_k\), schedule cell counts, or pay an E route. A single cell can contain many internal gaps, and a partition-level transport estimate cannot be substituted for an actual stage schedule.

Fixing the central cut without (1) can consume valuable capacity; Statement A is deliberately limited to a regime in which original quality itself forces it. Installing band or interpolation endpoints freely is not permitted. The main quarter-power upper and divergent all-history lower endpoints are both unresolved by this note.

Scientific numerical/source/candidate evaluations, enumeration, scans, sampling, simulation, training, external search, installation, payment, and upload are all zero. Source reads, prefix information, original optimum or candidate comparisons, precision, route selection, refitting, risk reports, token/log storage, and actual routing remain separate costs. No efficiency or training benefit is asserted.

Source content read for this contribution: the five frozen R17 inputs; R16 COORDINATOR_ACCEPTANCE.md and the already-read accepted AUTHOR_MULTISCALE_DYNAMICS.md density statement; author messages reporting the discrete interpolation. The author first-write bytes must be preserved before any later edit.
