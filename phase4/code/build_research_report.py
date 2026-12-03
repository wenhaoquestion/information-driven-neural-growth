"""Assemble a distinct new-research report; never changes inherited manuscripts."""
from pathlib import Path
import shutil
root=Path(__file__).resolve().parents[2]
p4=root/'phase4'
out=p4/'new_research/evidence/manuscript';out.mkdir(parents=True,exist_ok=True)
shutil.copy2(root/'author.tex',out/'author.tex')
source=(p4/'research/independent_retained_moments.tex').read_text()
core=source[source.index(r'\section{Model,'):source.index(r'\section{Executed verification')]
refs=source[source.index(r'\begin{thebibliography}'):source.index(r'\end{document}')]
core=core.replace(
 'Thus the minimax additional testing cost for this fixed exact-moment interface has order',
 'Thus, for symmetric prediction pairs in this small-margin regime, the minimax additional testing cost for this fixed exact-moment interface has order')
core=core.replace(
 r'Write $W=r(X)(2Y-1)$ and $Z=W-\E W$. Then',
 r'If $S=0$, positivity of every $\mu_i$ implies $r=0$, so the gain is exactly known. Assume $S>0$, hence $M>0$. Write $W=r(X)(2Y-1)$ and $Z=W-\E W$. Then')
refs=refs.replace(r'\end{thebibliography}',r'''\bibitem{waudby2024} Ian Waudby-Smith and Aaditya Ramdas.
Estimating means of bounded random variables by betting.
\emph{Journal of the Royal Statistical Society Series B}, 86(1):1--27, 2024.
doi:10.1093/jrsssb/qkad009. Proof version inspected:
\href{https://arxiv.org/abs/2010.09686v7}{arXiv:2010.09686v7}, 25 August 2022.
\end{thebibliography}''')
(out/'retained_theory.tex').write_text(core)
(out/'references.tex').write_text(refs)
fig=out/'figures';fig.mkdir(exist_ok=True)
for filename in ['retention_geometry.pdf','adaptive_reuse.pdf']:
 shutil.copy2(p4/'figures'/filename,fig/filename)
for f in (p4/'experiments/figures').glob('*.pdf'):shutil.copy2(f,fig/f.name)
shutil.copy2(p4/'experiments/results/results_table.tex',out/'neural_table.tex')
print(out)
