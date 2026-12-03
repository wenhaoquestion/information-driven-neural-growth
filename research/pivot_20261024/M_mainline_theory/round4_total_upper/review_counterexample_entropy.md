# Independent entropy check of the M4 symmetric counterexample

Analytical review, 2026-10-25. No numerical experiment, parameter search, or change to the model. This verifies the fixed family proposed by the parent task.

## 1. Source and conclusion

Let \(L\to\infty\), \(t=\log L\), and define

\[
w=e^{-L},\quad \gamma=w,\quad \varepsilon=w^2,\quad
v=wL,\quad \eta=L^{-2},\quad
\delta=(L\log L)^{-1/2},\quad
a=\frac{1-2v-2w}{2},\quad
r=\sqrt{\frac{\log L}{L}}.
\]

The six masses and ordered posterior probabilities are

\[
(p_1,\ldots,p_6)=(a,v,w,w,v,a),
\qquad
(x_1,\ldots,x_6)=(\varepsilon,\eta,\delta,1-\delta,1-\eta,1-\varepsilon).
\]

For sufficiently large \(L\), all posterior probabilities are distinct and in \((0,1)\), all masses are at least \(\gamma\), and their sum is exactly one. Thus this is an admissible six-state source for the actual floor \(\gamma\), with \(L=\log(1/\gamma)\).

Write \(R_k^*\) for optimal **total** risk at capacity \(k\), and let \(\tau\) denote the minimum, over unrestricted deterministic nested capacities at most \(3/4\), of the worse total-risk ratio. The verified conclusion is

\[
\boxed{\displaystyle
\tau\sim\frac{1}{2+2\log2}\sqrt{\frac{L}{\log L}}.}
\]

In particular this disproves the candidate uniform \(O(L^{1/4})\) upper bound. It yields the uniform-envelope lower bound

\[
T_6(\gamma)\ge
\left(\frac1{2+2\log2}+o(1)\right)
\sqrt{\frac{\log(1/\gamma)}{\log\log(1/\gamma)}}.
\]

## 2. Entropy expansion using the actual cell masses

For a cell of total mass \(m\) and positive-label mass \(z\), define

\[
\Phi(m,z)=m h(z/m).
\]

Uniformly for \(0\le z/m\le1/2\),

\[
\Phi(m,z)=z\log(m/z)+z+O(z^2/m).
\tag{E}
\]

This follows directly from
\(-(1-u)\log(1-u)=u+O(u^2)\) on \([0,1/2]\). Every expansion below retains the actual, unnormalized cell masses before applying (E).

Put

\[
s=v+w=w(L+1),\qquad
k=v\eta+w\delta=w(\delta+L^{-1})=w\delta(1+r),
\qquad q=k/s.
\]

Then

\[
\log(s/k)=\tfrac32 t+\tfrac12\log t+O(r+L^{-1}),
\qquad
\delta t=r.
\tag{1}
\]

For the fine partition

\[
Q=\{1\}\mid\{2,3\}\mid\{4,5\}\mid\{6\},
\]

the means are \((\varepsilon,q,1-q,1-\varepsilon)\), and therefore

\[
R(Q)=2a h(\varepsilon)+2\Phi(s,k)
=3wr\left[1+O\!\left(\frac{\log t+1}{t}+r\right)\right]
\sim3wr.
\tag{2}
\]

Here \(a h(\varepsilon)=O(w^2L)=o(wr)\), and the remainder \(k^2/s=O(w\delta^2/L)=o(wr)\). In particular the coefficient is **3**, including the fine-cell Jensen cost.

The Bayes baseline is

\[
\begin{aligned}
H_0
&=2a h(\varepsilon)+2v h(\eta)+2w h(\delta)\\
&=O(w^2L)+\frac{4wt+2w}{L}+O(w/L^3)
 +w\delta(t+\log t+2)+O(w\delta^2)\\
&\sim wr.
\end{aligned}
\tag{3}
\]

Thus the baseline is included and is one third of the leading fine total risk. It does not remove the obstruction.

For the coarse partition

\[
P=\{1,2\}\mid\{3,4\}\mid\{5,6\},
\]

the middle cell has mean exactly \(1/2\). The positive mass of the left cell is \(a\varepsilon+v\eta=a w^2+w/L\), so (E) gives

\[
\Phi(a+v,a\varepsilon+v\eta)=w+O(wt/L)+O(w^2L).
\]

Consequently

\[
R(P)=2\Phi(a+v,a\varepsilon+v\eta)+2w\log2
=(2+2\log2+o(1))w.
\tag{4}
\]

## 3. All forbidden original-state pair costs

Let \(J_{ij}\) be the Jensen merge excess of original states \(i,j\). Reflection \(i\mapsto7-i\), together with complementing posterior probabilities, preserves all pair costs. The following table lists every symmetry class except the two intended pairs \(23,45\):

| Representative pair | Reflected pair | Asymptotic merge excess |
|---|---|---|
| 12 | 56 | \(w\) |
| 13 | 46 | \(w\delta L=w/r\) |
| 14 | 36 | \(wL\) |
| 15 | 26 | \(wL^2\) |
| 16 | 16 | \(\log2\) |
| 24 | 35 | \(w\log L\) |
| 25 | 25 | \(2wL\log2\) |
| 34 | 34 | \(2w\log2\) |

Each entry means that the ratio to the displayed expression tends to one. Here are the direct calculations supporting the table:

* \(J_{12}=\Phi(a+v,a\varepsilon+v\eta)-a h(\varepsilon)-v h(\eta)\sim w\), by the preceding outer-cell calculation and \(v h(\eta)=O(wt/L)=o(w)\).
* For \(J_{13}\), positive mass is \(a\varepsilon+w\delta\sim w\delta\). Formula (E), followed by subtracting \(w h(\delta)\), cancels the \(w\delta\log(1/\delta)\) term and leaves \(w\delta L(1+o(1))\). The endpoint contribution is \(O(w^2L)=o(w\delta L)\).
* For \(J_{14}\), positive mass is \(a\varepsilon+w(1-\delta)\sim w\); (E) gives \(\Phi\sim wL\), and both individual entropy terms are \(o(wL)\).
* For \(J_{15}\), positive mass is \(a\varepsilon+v(1-\eta)\sim wL\); its logarithm is \(L-\log L+O(1)\), so \(\Phi\sim wL^2\). The subtracted entropies are smaller.
* \(J_{16}=2a[\log2-h(\varepsilon)]\sim\log2\).
* For \(J_{24}\), total mass is \(s=w(L+1)\) and positive mass is \(w(1-\delta+L^{-1})\sim w\). Hence \(\log(m/z)\sim\log L\), giving \(\Phi\sim w\log L\). The subtracted entropy is \(v h(\eta)+w h(\delta)=o(w\log L)\).
* \(J_{25}=2v[\log2-h(\eta)]\sim2wL\log2\).
* \(J_{34}=2w[\log2-h(\delta)]\sim2w\log2\).

Because there are finitely many pairs, these asymptotics imply the uniform statements

\[
\min_{\{i,j\}\notin\{\{2,3\},\{4,5\}\}}J_{ij}\sim w,
\qquad
\min_{j-i\ge2}J_{ij}/w\longrightarrow\infty.
\tag{5}
\]

## 4. Exact flat optimality, with no interval assumption

For any cell containing original states \(i,j\), the cell's Jensen excess is at least \(J_{ij}\). This follows by first merging \(i,j\), then merging any remaining members: every subsequent Jensen increment is nonnegative. Therefore its total risk is also at least \(J_{ij}\).

Any partition into at most four cells, other than \(Q\), must contain a within-cell pair other than \(23\) or \(45\). Indeed, if those are the only permitted within-cell pairs, all cells are singletons or these two disjoint pairs; reducing six states to at most four cells then forces exactly \(Q\). By (5), every other fine partition has total risk at least \((1+o(1))w\), whereas \(R(Q)\sim3wr=o(w)\). Thus \(Q\) is the unique flat-four optimum for all sufficiently large \(L\), and

\[
R_4^*=R(Q)\sim3wr.
\tag{6}
\]

Similarly, a partition into at most three cells containing no nonadjacent original pair can only have singleton cells or adjacent two-state cells. Covering six states with at most three such cells forces three disjoint adjacent pairs. The six-vertex path has a unique perfect matching, namely \(12,34,56\), so the partition is \(P\). Every other coarse partition contains a nonadjacent pair, and hence has total risk \(\gg w\) by (5), while \(R(P)=O(w)\). Therefore \(P\) is the unique flat-three optimum for all sufficiently large \(L\), and, with \(c=2+2\log2\),

\[
R_3^*=R(P)\sim cw.
\tag{7}
\]

These arguments apply to all deterministic partitions, including noncontiguous cells and capacities strictly below three or four.

## 5. All six coarsenings of the optimal fine partition

Label the four cells of \(Q\) from left to right. Their weights are \((a,s,s,a)\) and means are \((\varepsilon,q,1-q,1-\varepsilon)\). Let \(\Delta_{ij}\) be their pair merge excess. Reflection leaves four classes:

| Aggregate-cell pair | Asymptotic merge excess |
|---|---|
| 12 or 34 | \(w\delta L=w/r\) |
| 23 | \(2wL\log2\) |
| 13 or 24 | \(wL^2\) |
| 14 | \(\log2\) |

For the potentially cheapest pair, expansion with actual masses gives

\[
\begin{aligned}
\Delta_{12}
&=\Phi(a+s,a\varepsilon+k)-a h(\varepsilon)-\Phi(s,k)\\
&=k\log\frac{a+s}{s}
 +O\!\left(\frac{k^2}{s}+k^2+w^2L\right)\\
&\sim w\delta L=w/r.
\end{aligned}
\tag{8}
\]

Here \(k=w\delta(1+r)\), \(\log((a+s)/s)=L-\log(L+1)+\log(a+s)\sim L\), and each displayed remainder is \(o(w\delta L)\). The endpoint perturbation in the first line is \(O(w^2L)\), because the derivative \(\partial_z\Phi(m,z)=\log((m-z)/z)\) is \(O(L)\) between \(k\) and \(k+a\varepsilon\).

The other three classes follow directly:

\[
\Delta_{23}=2s\log2-2\Phi(s,k)\sim2wL\log2,
\qquad
\Delta_{14}=2a[\log2-h(\varepsilon)]\sim\log2,
\]

while \(\Delta_{13}\) has positive mass \(a\varepsilon+s-k\sim s=w(L+1)\) in a cell of mass \(a+s\sim1/2\), giving \(\Delta_{13}\sim wL^2\). Therefore

\[
\min_{i<j}\Delta_{ij}\sim w/r.
\tag{9}
\]

Any coarsening to at most three cells merges at least one pair, and its total risk is at least \(R(Q)+\min\Delta_{ij}\). A single cheapest-pair merge attains this lower bound. Thus (9) controls every permitted coarse level above \(Q\).

## 6. Exhaustion of all hierarchies and the leading constant

If a hierarchy keeps \(Q\) at capacity four, its best coarse ratio is

\[
\frac{R(Q)+\min\Delta_{ij}}{R_3^*}
\sim\frac{1}{cr},\qquad c=2+2\log2.
\tag{10}
\]

Its fine ratio is exactly one. Such a hierarchy exists by merging either same-pole adjacent pair of \(Q\).

If the hierarchy uses any other fine partition, (5)–(6) force its fine ratio to be at least

\[
\frac{(1+o(1))w}{R_4^*}
=\frac{1+o(1)}{3r}.
\tag{11}
\]

Since \(c=2+2\log2>3\), the lower bound in (11) is strictly larger, for sufficiently large \(L\), than the achievable value in (10). Hence every optimal hierarchy eventually retains \(Q\), and

\[
\tau\sim\frac{1}{cr}
=\frac{1}{2+2\log2}\sqrt{\frac{L}{\log L}}.
\]

The proof requires neither contiguity of hierarchy cells nor a numerical identification of the flat optima. Every fine partition and every coarsening is covered by the pair arguments above.
