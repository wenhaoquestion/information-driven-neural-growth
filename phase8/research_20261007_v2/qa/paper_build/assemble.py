from pathlib import Path
base = Path('phase8_research_work/manuscript')
p = base/'curvature_hierarchy.tex'
s = p.read_text()
s = s.replace('Curvature Regularity and Sharp Degree Dependence in Optimal Cardinality Hierarchies', 'Polynomial Curvature and Weight Dependence in Optimal Cardinality Hierarchies')
s = s.replace('\\usepackage{microtype,booktabs,array,longtable,enumitem}', '\\usepackage{microtype,booktabs,array,longtable,enumitem}\n\\usepackage{graphicx}')
s = s.replace('Working paper v1', 'Phase 8 v2')
a=s.index('\\begin{abstract}')
b=s.index('\\section{Distortion and hierarchy definitions}')
s=s[:a]+r'''\begin{abstract}
We study the excess Jensen risk caused by requiring finite representations at different output capacities to form a hierarchy. Three degree regimes emerge for nonnegative polynomial curvature of degree at most $r$. For four equal source masses, the optimal deterministic and stochastic two-/three-output worst-case prices have sharp order $\Theta(r/\log r)$, uniformly over posterior spacing; a fixed interior quartet gives the matching lower order. Allowing the four masses and posterior gaps to vary with degree produces prices $\Omega(r^2/(\log r)^2)$, whereas the general two-capacity upper bound remains $O(r^2)$. For arbitrary finite source counts and positive weights, we prove a simultaneous all-capacity upper bound $O(r^2\log(r+2))$, improving the earlier coarse $O(r^4)$ estimate. The proof compares each oriented Bregman divergence with squared distance in the classical curvature coordinate $h=\int\sqrt{\varphi''}$, using degree-uniform constants, and then applies an established hierarchy theorem. The weighted four-state witnesses also give an all-capacity lower bound. We retain fixed-generator sufficient conditions, including finite-order curvature zeros and analyticity across the closed interval, and give reproducible numerical diagnostics with explicit small-denominator and stochastic-certification limits. The localization, Markov, curvature-coordinate, and hierarchy-transfer tools are classical; no priority claim, optimal unrestricted-weight order, nonvanishing absolute excess loss, or neural-training guarantee is asserted.
\end{abstract}

\section{The question and the boundaries of the results}
A flat representation with output capacity $k$ partitions a finite source into at most $k$ cells. Under a strictly proper binary loss, its excess Bayes risk is a scalar Jensen distortion. Separately optimal representations can be incompatible: a three-cell optimum need not refine a two-cell optimum. The hierarchy price asks how much multiplicative excess distortion is necessary when the smaller representation must be obtained by coarsening the larger one.

We distinguish a \emph{fixed} generator from a degree-indexed \emph{class} of generators, and fixed positive weights from weights allowed to degenerate with degree. For four equal masses, both deterministic and stochastic degree envelopes have sharp order $\Theta(r/\log r)$. The upper bound permits arbitrary posterior spacing, while a fixed equally spaced interior quartet supplies the lower order. Every fixed positive four-state weight vector has the same order, with constants depending on its weight ratio, by a routine comparison of nonnegative weighted Bregman sums.

The weight-uniform problem is different. Section~\ref{sec:ext-weights} constructs four-state instances of curvature degree $r=2n$ with inner masses $d_n^2$, where $d_n=(4\log n/n)^2$, whose deterministic and stochastic prices are $\Omega(r^2/(\log r)^2)$. Their posterior gaps vary as well, so this construction does not isolate the effect of masses alone. It rules out an absolute-constant extension of the equal-mass $O(r/\log r)$ theorem to arbitrary positive weights. The remaining two-capacity upper bound is $O(r^2)$.

For one hierarchy covering \emph{all} capacities, arbitrary positive weights, and arbitrary finite source counts, Section~\ref{sec:poly-allcap-new} proves the uniform bound
\[
256r^2K_r,\qquad K_r=2\log(64r^2)+\tfrac14.
\]
It improves the earlier $O(r^4)$ estimate by comparing each oriented divergence with squared distance in the classical curvature coordinate. The four-state weighted lower bound embeds in the all-capacity problem, but leaves its optimal degree order open.

\begin{table}[ht]
\centering\small
\begin{tabular}{@{}>{\raggedright\arraybackslash}p{0.27\textwidth}>{\raggedright\arraybackslash}p{0.38\textwidth}>{\raggedright\arraybackslash}p{0.28\textwidth}@{}}
\toprule
Curvature and weight regime & Source and hierarchy scope & Proved consequence \\
\midrule
Degree at most $r$; equal masses & Four states; arbitrary posterior spacing; capacities two and three & Both prices have envelope $\Theta(r/\log r)$ \\
Degree $r=4n$; equal masses & One fixed interior quartet; varying generators & Sequence prices $\sim r/(128\log r)$ and $\sim r/(256\log r)$ \\
Degree at most $r$; fixed positive weights & Four states; capacities two and three & $\Theta_p(r/\log r)$ by weight comparison \\
Degree at most $r$; arbitrary positive weights & Four states; capacities two and three & Lower $\Omega(r^2/(\log r)^2)$; upper $1+128r^2$ \\
Degree at most $r$; arbitrary positive weights & Arbitrary finite source; all capacities & Upper $256r^2K_r$; lower $\Omega(r^2/(\log r)^2)$ \\
Finitely many finite-order curvature zeros & One fixed generator; arbitrary positive weights and finite source; all capacities & At most $32C_\varphi/c_\varphi$ \\
Adjacent-interval mass comparison & Fixed constant $A$; arbitrary finite positive weights; all capacities & At most $4Q(1+Q)$, $Q=4(A+1)^2$ \\
Monotone curvature & Every source mass at least $\alpha$; all capacities & At most $32/\alpha$ \\
Positive interior curvature; eventual endpoint monotonicity & Fixed $C^2$ generator; four equal masses; capacities two and three & Finite supremum over posterior locations \\
\bottomrule
\end{tabular}
\caption{Claim domains. Prices refer to excess distortion. Ratio statements use positive flat denominators; all-capacity upper bounds also handle zero optima through cost inequalities. Deterministic upper bounds also bound stochastic price. $r$ always denotes curvature degree.}
\label{tab:scope}
\end{table}

The earlier Phase 7 working paper \cite[Section 4]{huang7} constructs one smooth generator with positive interior curvature, bounded curvature, and finite endpoint slopes whose four-equal-mass price diverges along a sequence of posterior configurations. It places successively weaker curvature gadgets at scales accumulating at the endpoints. That fixed smooth obstruction is prior project work. Sections~\ref{sec:finiteorder}--\ref{sec:endpoints} give sufficient conditions that preclude it and necessary endpoint conditions for it; these do not form a complete classification.

The proofs combine established hierarchy transfer with scalar curvature estimates. The coordinate $h$, Markov's inequality, Chebyshev growth and needles, outer Fej\'er--Riesz factorization, and random-table revelation have classical or prior-project antecedents. The quantitative comparisons and hierarchy consequences are proved here with their exact domains; Section~\ref{sec:provenance} records attribution and access limits. The numerical section checks finite examples and reports absolute denominator scales. It does not replace any proof or certify a global stochastic optimum by numerical search.

'''+s[b:]
old='For four equal source masses, write'
s=s.replace(old,'For four source states with positive weights, write')
s=s.replace('Every deterministic hierarchy is an admissible stochastic hierarchy.',r'''A stochastic all-capacity hierarchy is a chain $X\to Z_N\to Z_{N-1}\to\cdots\to Z_1$ with $|Z_k|\le k$ and the same cost-inequality convention at zero optima. Every deterministic hierarchy is admissible in the corresponding stochastic model.''')
s=s.replace('It is the framework of Lin, Nagarajan, Rajaraman, and Williamson \\cite{lin}, as restated in Gro\\ss wendt \\cite[Theorem 2.11, p.~29]{grosswendt}.', 'It is the framework of Lin, Nagarajan, Rajaraman, and Williamson \\cite{lin}, checked through the primary restatement in Gro\\ss wendt \\cite[Theorem 2.11, p.~29]{grosswendt}; the original Lin full text was not accessible for this review.')
s=s.replace('All capacities simultaneously admit the factor $4Q(1+Q)=O(r^4)$. These bounds also hold for stochastic hierarchy price.', 'The same argument gives the coarse all-capacity factor $4Q(1+Q)=O(r^4)$, which is superseded in degree order by Theorem~\\ref{thm:poly-allcap-new}. These bounds also hold for stochastic hierarchy price.')
s=s.replace('\\input{uniform_log_upper.tex}', '\\input{uniform_log_upper.tex}\n\\input{all_capacity_bound.tex}')
# Add main theorem after the definitions and their elementary lemmas.
marker='\\section{Transferring flat approximations to a hierarchy}'
main=r'''\begin{theorem}[Polynomial degree regimes]
\label{thm:main}
Let the nonnegative nonzero polynomial curvature have degree at most $r$.
\begin{enumerate}[label=(\roman*),leftmargin=*]
\item For four equal masses, the deterministic and stochastic two-/three-output worst-case prices are $\Theta(r/\log r)$ as $r\to\infty$, uniformly over posterior locations.
\item For four arbitrary positive masses, there are absolute constants $c>0$ and $r_0$ such that their envelopes satisfy
\[
c\frac{r^2}{(\log r)^2}\le\widehat C_r^{\stp}
\le\widehat C_r^{\detp}\le1+128r^2\qquad(r\ge r_0).
\]
\item For arbitrary finite source counts and positive weights, a single deterministic hierarchy has factor at most $256r^2K_r$ at every capacity, where $K_r=2\log(64r^2)+1/4$ for $r\ge1$. The same upper bound holds stochastically. The worst-case all-capacity prices in both models are at least $cr^2/(\log r)^2$ for large $r$. Constant curvature admits factor $32$.
\end{enumerate}
All degree envelopes allow the generator to vary. In (ii) and the all-capacity lower bound, weights and posterior gaps may also vary. No sharp order is asserted for these broader regimes.
\end{theorem}
\begin{proof}
Part (i) combines Theorems~\ref{thm:logupper} and \ref{thm:lower}.
Part (ii) combines Theorems~\ref{thm:polyupper} and \ref{thm:ext-weightdegenerate}.
Theorem~\ref{thm:poly-allcap-new} proves the upper bound in (iii), and Corollary~\ref{cor:ext-allcap} embeds the four-state witnesses at all capacities.
\end{proof}

'''
s=s.replace(marker,main+marker)
a=s.index('\\section{Sharp degree order and remaining questions}')
b=s.index('\\section{Provenance and verification boundaries}')
s=s[:a]+r'''\input{unequal_weights_endpoint.tex}
\input{experiments.tex}

\section{Degree regimes and remaining questions}
\label{sec:conclusion}
The degree-uniform problem separates into the scopes stated in Theorem~\ref{thm:main}. For equal four-state masses,
\begin{equation}
c\frac{r}{\log r}\le C_r^{\stp}\le C_r^{\detp}
\le C\frac{r}{\log r},
\label{eq:mainbounds}
\end{equation}
with absolute constants for sufficiently large $r$. Arbitrarily degenerating posterior gaps are allowed in the upper bound, while the fixed quartet $(1/8,3/8,5/8,7/8)$ attains the lower order. The constructed deterministic and stochastic sequence constants differ by a factor of two; this does not determine the leading constants or their ratio for the separate worst-case envelopes. The explicit Fourier estimates $384r+1728$ and $192r+864$ remain useful finite-degree bounds.

Allowing arbitrary positive weights changes the order that is possible. Writing $\widehat C_r$ for the four-state two-/three-output envelope gives
\[
c\frac{r^2}{(\log r)^2}\le\widehat C_r^{\stp}
\le\widehat C_r^{\detp}\le1+128r^2.
\]
The squared-logarithm gap remains unresolved. Fixed positive weights retain $\Theta_p(r/\log r)$ by comparison, whereas the endpoint witnesses have smallest mass $256(\log n)^4/n^4$ and changing posterior gaps. A sharp joint degree/minimum-mass bound, and a separation of weight degeneration from location degeneration, remain open.

Let $A_r^{\detp}$ and $A_r^{\stp}$ be the corresponding all-capacity envelopes over all finite sources and positive weights. The full four-state witnesses and the uniform curvature-coordinate comparison yield
\[
c\frac{r^2}{(\log r)^2}\le A_r^{\stp}\le A_r^{\detp}
\le256r^2\bigl(2\log(64r^2)+\tfrac14\bigr).
\]
This improves the coarse $O(r^4)$ all-capacity bound to $O(r^2\log r)$. It leaves a logarithmic-cube gap between the displayed lower and upper orders, and does not establish that the upper logarithm is necessary. The coordinate and squared-distance transfer are established tools; the relevant quantitative step is the degree-only comparison for each \emph{oriented} divergence, including curvatures with zeros.

Fixed-generator regularity is a separate issue. Finite-order curvature zeros, including analyticity across the closed interval, give a finite all-capacity bound independent of source size and positive weights. Monotone curvature gives a bound depending on the smallest source mass even with infinite-order endpoint flatness. For smooth curvature positive in the interior, four-equal-mass divergence requires an endpoint that is infinitely flat and persistently nonmonotone. Those conditions are jointly insufficient, so a necessary-and-sufficient characterization remains open.

These are optimal excess-distortion existence statements. They do not guarantee the output of greedy agglomeration or a neural training procedure. Bounded proper-loss normalization preserves price ratios, while absolute distortions can become very small. Connecting the present results to learned representations requires additional statistical and optimization analysis; the experiments below supply numerical checks of finite scalar instances only.

'''+s[b:]
s=s.replace('the experiments below supply','the experiments supply')
s=s.replace('The original Lin article\'s bibliographic record was verified, but its full text was not inspected for this manuscript.', 'The original Lin article\'s bibliographic record and author-hosted pointer were verified, but its full text could not be obtained; the author-hosted PDF returned an access error. The theorem is therefore invoked through Gro\\ss wendt\'s inspected restatement, without pretending to have checked the original proof.')
s=s.replace('\\emph{From Generalized Arithmetic Means to Bregman Divergences and Back}.','\\emph{From Generalized Arithmetic Means to Geodesics to Hamilton Dynamics to Bregman Divergences}.')
s=s.replace('No directly matching theorem for the endpoint statement or the sharp degree-dependent four-state envelopes was identified in the sources examined; this bounded negative search does not establish priority.', 'The bounded source review did not identify a theorem with the same quantitative scope as the degree envelopes and oriented polynomial comparison stated here; that observation does not establish priority or an exhaustive literature result.')
s=s.replace('The four-equal-mass degree order is settled by the proofs here. Optimal leading constants, optimal broader-source degree bounds, and a complete regularity characterization remain unresolved.', 'The equal-mass degree order is settled within the stated model. The broader weighted and all-capacity orders, optimal leading constants, and a complete regularity characterization remain unresolved.')
s=s.replace('The manuscript has undergone internal, independent mathematical checking and a bounded primary-literature audit.', 'The mathematical results have undergone internal independent checking, including separate checks of the two extension proofs, together with a bounded primary-literature audit.')
# Attribution for the added quantitative step, and relevant nearby sources.
marker='\\paragraph{Prior project construction.}'
extra=r'''The endpoint construction in Section~\ref{sec:ext-weights} uses classical external-Chebyshev growth, a different localization scale from the interior squared needle. Endpoint/interior localization distinctions are classical; see Totik \cite[Section 4]{totik} for background. We prove the particular normalization and tail bounds directly, and do not import a stronger endpoint profile from that survey. Section~\ref{sec:poly-allcap-new} uses the established coordinate $h$ but proves a uniform comparison for each oriented divergence. The familiar inequality $|h(v)-h(u)|^2\le (v-u)\int_u^v g$ controls the \emph{symmetrized} divergence and follows by Cauchy--Schwarz; see also \cite[Section 5, Proposition 8]{nielsen}. It does not alone give the oriented logarithmic comparison. Gzyl's comparison theorem requires additional smoothness, nondegeneracy, and sign hypotheses, which are not silently imposed on arbitrary polynomial curvature with zeros.

'''
s=s.replace(marker,extra+marker)
s=s.replace('\\end{thebibliography}',r'''\bibitem{telgarsky}
Matus Telgarsky and Sanjoy Dasgupta.
Agglomerative Bregman clustering.
In \emph{Proceedings of the 29th International Conference on Machine Learning}, 2012.
Proposition 3.8 and Section 6 of the author manuscript.
\url{https://cseweb.ucsd.edu/~dasgupta/papers/relabreg.pdf}.

\bibitem{totik}
Vilmos Totik.
Fast decreasing and orthogonal polynomials.
\emph{Contemporary Mathematics} 578 (2012), 241--254.
Author survey, Section 4, Theorem 4.1; the underlying Totik--Varga original was not separately inspected.
\url{https://www.math.u-szeged.hu/pot/4madridpaper.pdf}.

\bibitem{nielsen}
Frank Nielsen.
Approximation and bounding techniques for the Fisher--Rao distances between parametric statistical models.
\emph{Handbook of Statistics} 51 (2024), 67--116.
Inspected arXiv version 4, 7 January 2025, Section 5, Proposition 8.
\url{https://arxiv.org/pdf/2403.10089v4}.
\end{thebibliography}''')
s=s.replace('\\paragraph{Related refinement formulations.}',r'''\paragraph{Related clustering and refinement formulations.}
Agglomerative hierarchies for Bregman costs have been studied, including the merge-cost formulation of Telgarsky and Dasgupta \cite{telgarsky}. Their greedy tree construction and the simultaneous-capacity comparison with separately optimal flat solutions studied here are distinct criteria.''')
p.write_text(s)
# Full proof inserts: only editorial headings/provenance changed at assembly.
p=base/'all_capacity_bound.tex'
s=p.read_text().replace('\\subsection{A uniform polynomial curvature-coordinate bound}', '\\section{A uniform all-capacity bound for polynomial curvature}')
s=s.replace('or show that the logarithmic factor or the\nquadratic degree factor is necessary.', 'or determine the exact optimal all-capacity order.\nThe lower construction in Section~\\ref{sec:ext-weights} shows that a\nquadratic degree order up to logarithmic factors is unavoidable, but does\nnot show that the logarithm in this upper bound is necessary.')
p.write_text(s)
p=base/'unequal_weights_endpoint.tex'
s=p.read_text().replace('\\subsection{Screening the direct weight-comparison consequence}', '\\subsection{Fixed weights: a routine comparison consequence}')
s=s.replace('The new candidate assertion is the weighted hierarchy obstruction\nproved above, not the polynomial technique; historical priority is not\nestablished by this internal derivation.', 'The weighted hierarchy obstruction is the quantitative assertion proved\nhere; the polynomial technique is classical, and no historical-priority\nclaim follows from this derivation.')
s+=r'''
\begin{corollary}[Embedding the weighted obstruction at all capacities]
\label{cor:ext-allcap}
The worst-case all-capacity deterministic and stochastic degree envelopes
over arbitrary finite sources and positive weights are both
$\Omega(r^2/(\log r)^2)$.
\end{corollary}
\begin{proof}
A full hierarchy on four states restricts to a two-/three-output hierarchy,
so its price is at least the corresponding two-level optimum. Conversely,
any two-level deterministic hierarchy or stochastic degradation chain
extends by $Z_4=X$ and a constant $Z_1$. The one-output cost equals its flat
optimum, while the four-output cost and optimum are both zero. These added
levels increase no price. Thus the four-state all-capacity and two-level
optimal prices coincide. Theorem~\ref{thm:ext-weightdegenerate} supplies the
witnesses, and the envelope over arbitrary finite sources includes them.
\end{proof}
'''
p.write_text(s)
(base/'experiments.tex').write_text('% Numerical section pending completed artifacts; not a final delivery.\n')
