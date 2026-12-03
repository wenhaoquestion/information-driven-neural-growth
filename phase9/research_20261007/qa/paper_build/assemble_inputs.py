from pathlib import Path
import hashlib
import json

root = Path(__file__).resolve().parents[3]
p9 = root / 'phase9_research_work'
out = p9 / 'manuscript'
sources = {}

def read(path):
    data = path.read_bytes()
    sources[str(path.relative_to(root))] = hashlib.sha256(data).hexdigest()
    return data.decode()

upper = read(p9 / 'research/degree_gap/weighted_four_state_upper.tex')
upper = upper.replace('The logarithmic gap in the four-state arbitrary-weight problem can be\nclosed on the upper-bound side.', 'The four-state arbitrary-weight degree envelope has the sharp order\nannounced in the introduction.')
upper = upper.replace('The already proved\nendpoint lower construction', 'The endpoint lower construction in Appendix~\\ref{sec:ext-weights}')
upper = upper.replace('The matching lower bounds are the endpoint construction of', 'The matching lower bounds follow from the endpoint construction, reproduced in')
upper = upper.replace('the classical Chebyshev extremal inequality gives', 'the classical Chebyshev extremal inequality gives')
upper = upper.replace('the rescaled Markov inequality gives', 'the rescaled Markov inequality~\\cite{shadrin} gives')
(out / 'weighted_four_state_upper.tex').write_text(upper)

lower = read(root / 'phase8_research_work/research/extensions/unequal_weights_endpoint.tex')
rounding = lower[lower.index('\\begin{lemma}[Two-level deterministic comparison]'):lower.index('\\subsection{An endpoint-localized polynomial curvature}')]
(out / 'random_table_rounding.tex').write_text(rounding)
lower = '\\section{The matching endpoint lower construction}\n\\label{sec:ext-weights}\nThis appendix reproduces the Phase~8 endpoint construction~\\cite{huang8},\nwith its full kernel proof and bounded-loss normalization. Combined with\nTheorem~\\ref{thm:weighted-sharp}, it proves the matching sharp lower order.\nThe source weights and posterior gaps are both allowed to vary with degree.\n\n' + lower[lower.index('\\subsection{An endpoint-localized polynomial curvature}'):lower.index('\\paragraph{What is and is not settled.}')]
lower = lower.replace('None of that polynomial technology is claimed as\noriginal here.', 'Squared-Chebyshev endpoint needles and their exponential tail mechanisms\nalso appear explicitly in Slot--Laurent~\\cite[Section~4.1]{slot2019};\nsee also~\\cite{slot2020}. None of this polynomial technology is claimed\nas original here. The kernel estimates below are supplied in full.')
lower = lower.replace('\\begin{theorem}[Failure of a weight-uniform four-state logarithmic bound]', '\\begin{theorem}[Matching arbitrary-weight four-state lower bound]')
lower += '\nThe smallest mass in this family is $d_n^2=256(\\log n)^4/n^4$.\nThe generators, weights, and posterior gaps all vary with $n$. This does\nnot determine a sharp joint minimum-mass/degree envelope. The normalization\npreserves price, not absolute excess cost; explicit vanishing flat-cost\nbounds appear after Theorem~\\ref{thm:weighted-sharp}.\n'
(out / 'endpoint_lower.tex').write_text(lower)

triple = read(p9 / 'research/adversarial/weighted_triple_obstruction.tex')
triple = '\\subsection{Why a triple must be selected using all four states}\n\\label{sec:triple-caution}\nThe preceding proof selects its triple according to the middle masses.\nThe following constant-curvature example explains why that step cannot\nbe discarded. Write $P_{UV}$ for a two-point Jensen distortion and\n$T_{UVW}$ for the three-point distortion, always with the original weights.\n\n' + triple[triple.index('\\begin{proposition}[The two three-point inequalities alone give no bound]'):triple.index('\\paragraph{Consequence for a proposed sharp weighted upper bound.}')]
triple += '\nHere $R$ is only a formal parameter, not the price of a four-state\nhierarchy. The example obstructs the isolated three-point inference.\nThe proof of Theorem~\\ref{thm:weighted-sharp} instead uses both triples\nthrough the common denominator $Q$ and selects one with $u\\le v$.\n'
(out / 'weighted_triple_caution.tex').write_text(triple)

comparison = read(root / 'phase8_research_work/manuscript/all_capacity_bound.tex')
comparison = comparison[comparison.index('\\begin{lemma}[Polynomial curvature-coordinate comparison]'):comparison.index('\\begin{theorem}[Polynomial all-capacity hierarchy bound]')]
coord = read(p9 / 'research/adversarial/coordinate_obstructions.tex')
coord = coord[coord.index('\\section{'):]
coord = coord.replace('\\section{Sharp separate losses in the classical curvature coordinate}', '\\section{Sharp limitations of the curvature-coordinate comparison}\n\\label{sec:coordinate}\nThe coordinate $h=\\int\\sqrt g$ is classical in separable Bregman\ngeometry~\\cite{gomes,gzyl}. The next uniform estimate is the Phase~8\ncomparison~\\cite{huang8}, reproduced to make the obstruction self-contained.\nLet $g$ be a nonzero nonnegative polynomial on $[0,1]$\nof degree at most $r\\ge1$. Put $K_r=2\\log(64r^2)+1/4$ and\n$h(x)=\\int_0^x\\sqrt{g(t)}\\,dt$.\n\n' + comparison + '\nFor later use, define the transformed partition variance by\n\\[\n V_h(P)=\\sum_{C\\in P}\\sum_{i\\in C}p_i\n \\bigl(h(x_i)-\\overline h_C\\bigr)^2,\\qquad\n \\overline h_C=p_C^{-1}\\sum_{i\\in C}p_i h(x_i).\n\\]\nMinimizing the two sides of~\\eqref{eq:poly-h-new} over a center in\neach cell gives $K_r^{-1}V_h(P)\\le D_\\varphi(P)\\le8r^2V_h(P)$.\nThis uses that $h([0,1])$ is an interval, and does not assume\n$h(m_C)=\\overline h_C$.\n\n\\subsection{Separate and simultaneous obstructions}')
coord = coord.replace('when combined with the Phase 8\nuniform upper estimate', 'by Lemma~\\ref{lem:poly-h-new}')
coord = coord.replace('The separate orders of the Phase 8 comparison constants are sharp', 'The separate orders of the comparison constants are sharp')
coord = coord.replace('\\begin{proposition}[Both losses occur for one generator and one source]', '\\begin{proposition}[Both losses occur for one generator and one source]\n\\label{prop:coordinate-same-source}')
(out / 'coordinate_obstructions.tex').write_text(coord)

bridge = read(p9 / 'research/bridge/finite_indicator_bridge.tex')
bridge = bridge[bridge.index('\\section{'):]
start = bridge.index('There is an additional direct boundary in the Phase~6 quadratic model.')
end = bridge.index('\\paragraph{Absolute normalization and the prior empirical interface.}')
bridge = bridge[:start] + bridge[end:]
bridge = bridge.replace('\\paragraph{Absolute normalization and the prior empirical interface.}', '\\paragraph{Absolute normalization.}')
bridge = bridge[:bridge.index('The Phase~8 endpoint experiment reports')]
bridge += 'A stochastic degradation chain is a different representation class: the\ndeterministic indicator theorem does not identify its price with that of\nphysical randomized neuron growth. The theorem requires the population\nposterior oracle and exact refits; it supplies no empirical memory,\nsplit-search, sample, or optimizer guarantee.\n'
(out / 'finite_indicator_bridge.tex').write_text(bridge)

asym = read(p9 / 'research/prior_art/exact_polynomial_asymmetry.tex')
asym = asym[asym.index('\\section{'):]
asym = asym.replace("arXiv:1804.05524, Theorem~3.1 and Corollary~3.2.", "\\cite[Theorem~3.1 and Corollary~3.2]{deklerk}.")
asym = asym.replace('de Klerk--Laurent, Corollary~2.3', 'de Klerk--Laurent~\\cite[Corollary~2.3]{deklerk}')
asym = asym.replace('\\paragraph{Why this does not close the weighted hierarchy gap.}', '\\paragraph{Why oriented asymmetry is not a hierarchy lower bound.}')
asym = asym.replace('The $O(r^2)$ two-capacity bound in the main paper uses an anchor\nquasi-triangle inequality, a different optimization from the endpoint\norientation ratio solved here.', 'The general-source $O(r^2)$ two-capacity bound in Phase~8 uses an anchor\nquasi-triangle inequality, a different optimization from the endpoint\norientation ratio solved here. The sharp four-state result in\nTheorem~\\ref{thm:weighted-sharp} instead uses a direct kernel argument.')
asym = asym.replace('For even degree, take the $m+1$-node Gauss--Legendre rule on $[0,1]$.', 'For even degree, take the $m+1$-node Gauss--Legendre rule on $[0,1]$\n\\cite[Section~3.5(v)]{dlmf}.')
(out / 'exact_polynomial_asymmetry.tex').write_text(asym)

(p9 / 'qa/paper_build/input_hashes.json').write_text(json.dumps(sources, indent=2) + '\n')
print(json.dumps({'inputs':len(sources),'output_dir':str(out)},indent=2))
