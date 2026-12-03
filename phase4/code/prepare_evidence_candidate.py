"""Editorial preparation of inherited P3; no new experimental claims inserted."""
from pathlib import Path
import shutil,re
root=Path(__file__).resolve().parents[2]
out=root/'phase4/publication/evidence'
tex=out/'manuscript'; tex.mkdir(parents=True,exist_ok=True)
fig=tex/'figures';fig.mkdir(exist_ok=True)
source=root/'phase3/manuscript'
for name in ['theory.tex','betting_theory.tex','findings.tex','betting_findings.tex','results_table.tex','paired_table.tex','betting_followup_table.tex']:
 shutil.copy2(source/name,tex/name)
shutil.copy2(root/'author.tex',tex/'author.tex')
s=(source/'main.tex').read_text()
s=s.replace('pdftitle={The Cost of Evidence in Repeated Neural Growth},pdfauthor={}', 'pdftitle={Evidence Interfaces in Repeated Neural Growth},pdfauthor={Wenyu Huang}')
s=s.replace(r'\title{The Cost of Evidence in Repeated Neural Growth}',r'\title{Evidence Interfaces in Repeated Neural Growth}')
s=s.replace(r'\author{}\date{}',r'\input{author.tex}')
s=s.replace(r'\graphicspath{{../figures/}}',r'\graphicspath{{figures/}}')
a=s.index(r'\begin{abstract}'); b=s.index(r'\tableofcontents')
s=s[:a]+r'''\begin{abstract}
Structural learning requires both useful fitted proposals and reliable decisions
about committing them. We study these components separately in repeated neural
growth. Standard paired-loss identities express Brier comparison variance in
terms of prediction movement; a classical testing argument gives a matching
worst-case pairwise sample order. A supplied sequence of local ReLU modules
then exhibits a factor-$K$ difference, up to logarithmic terms, between a
restricted interface that discards off-action labels and precommitted shared
inference. The difference is caused by information access, not neural width.
Fresh independent comparisons protect accepted checkpoints through repeated
fitting and selection. Experiments train all parameters of shallow networks,
record rejected branch work, and compare informative and random proposals,
continued training, fixed capacities, and retrospective full-label-pool controls.
An established betting test permits more growth than a conservative empirical
Bernstein gate at the same audit budget, with greater subsequent training work.
Random proposals remain competitive, and offline controls limit efficiency
claims. The contribution is a self-contained restricted-interface analysis and
an empirical attribution study. It does not establish a new general inference
method, a universal lower bound for neural learning, or a superior information
score for structural adaptation.
\end{abstract}
''' + s[b:]
a=s.index(r'\section{The question after the earlier phases}');b=s.index(r'\section{Nearest results')
s=s[:a]+r'''\section{Learning actions and the evidence to commit them}
A structural learner chooses operations using observations, fits the resulting
predictors, and decides which predictor to retain. These are different tasks.
A statistic may describe a representation accurately while omitting information
needed to choose an operation. A useful operation may fail after finite
optimization. Conversely, a useful fitted branch may be rejected because its
evidence is inconclusive. We study the last two distinctions in stationary
binary prediction with bounded loss.

Our mathematical examples specify the observations supplied to a decision
rule. Removing those restrictions changes the problem. In particular, historical
training labels and labels at inputs unaffected by the current candidate can
already distinguish environments that a current-loss-only interface cannot.
The main neural experiment retains historical fitting data and therefore is
not subject to the example's fresh-label lower bound. It tests an implementable
process, with separately measured proposal, fitting, audit, and capacity costs.

The central question is when an apparent cost of repeated growth is instead a
cost of the selected evidence interface. We give complete proofs for the
restricted construction and measure the limitations of the actual controller.
The paired-risk algebra, concentration inequalities, sequential testing tools,
and conditional fresh-audit argument are established foundations. The local
ReLU representation makes the example concrete without making its statistical
mechanism specifically neural. There is no assumed link between neuron count
and the alphabet size of a finite encoder.

''' + s[b:]
# Replace inherited retrospective source-audit rhetoric with explicit current boundaries.
a=s.index('A recent representation-adequacy study');b=s.index(r'\input{theory}',a)
s=s[:a]+r'''Representation-adequacy certification already has a cost-weighted
sequential-testing formulation: Huang's version 2 \cite[Theorems 8--9 and 12]{huang2026selfcertification}
separates fixed-kernel certification from representation repair. We do not
use its upper theorem as a proof dependency. Amoukou, Mishra, and Veloso
\cite[Theorem 4.1 and Appendix A.5.4]{amoukou2026} already apply anytime-valid
comparisons to online structural changes; their Lemma A.13 also evaluates
current predictions over a confidence region of retained label probabilities.
Consequently neither valid growth decisions nor historical confidence-region
reuse is new here. Nakatani and Hashimoto \cite[Proposition 1 and Section 2.10]{nakatani2026}
give observable paired Brier decompositions and inference; the algebraic
movement identities below are likewise standard specializations.

The surviving theoretical unit is an explicit sequence contrasting specified
information interfaces, with full accounting of the data deliberately
withheld by one interface. Its proof uses classical change of measure and
simultaneous testing. Repeated residual growth, no-grow stopping, and a
statistical gate alone are not originality claims. The empirical unit asks
which component limits a trained process and retains negative proposal and
fixed-model comparisons. Broader novelty or practical superiority is not
established by this manuscript.

''' + s[b:]
s=s.replace('This is a concrete step beyond\nPhase II\'s one-event evidence. Yet the experiment does not establish a', 'The experiment does not establish a')
a=s.index('No-growth has a further boundary');b=s.index('The important open version',a)
s=s[:a]+'''A declined candidate also leaves open a different action, a joint change, or a
better optimizer. No-growth is relative to the supplied operations and evidence;
it is not a certificate of architectural optimality.

'''+s[b:]
s=s.replace('The important open version of the original question remains a learner that','The broader open question is a learner that')
a=s.index(r'\section{Reproducibility and claim status}');b=s.index(r'\bibliographystyle',a)
s=s[:a]+r'''\section{Reproducibility and limitations of this preparation}
The accompanying research record preserves source code, configurations,
seed ranges, raw fitted parameters, gate values, rejected candidates, and
resource ledgers. The inherited experiments are described by their original
protocols. They are not silently upgraded to preregistered or externally
replicated studies. A local audit reconstructs a representative complete
betting trajectory and checks it against saved values; the current preparation
does not rerun every inherited trajectory. All plots here use the preserved
results. Complete replay commands and the exact inspection scope are supplied
in the accompanying reproducibility and review records.

This manuscript is the existing-results candidate. New experiments releasing
completed audits into future fitting, and new retained-moment analyses, are
kept in a separate research report until their scope and contribution have
been reviewed. Permanently withholding old audit labels in the experiment
above is a protocol choice: the conditional fresh-data proof does not require
that permanent exclusion. A future candidate can use those labels, provided
its current comparison is fixed before genuinely new audit data and the
committed predictor is changed only through the audited decision.

''' + s[b:]
(tex/'main.tex').write_text(s)
t=(tex/'theory.tex').read_text()
t=t.replace('Our additional\nresult is their explicit repeated neural realization and the comparison of\nfresh and shared evidence, with a deliberately bounded novelty claim.', 'The explicit module construction illustrates the consequences of retaining\nor discarding off-action observations; its statistical mechanism is classical.')
(tex/'theory.tex').write_text(t)
# Bibliographic identity and external authors remain intact.
bib=(source/'references.bib').read_text()
bib=bib.replace('url = {https://arxiv.org/abs/2608.02267}', 'url = {https://arxiv.org/abs/2608.02267v2}')
bib=bib.replace('Inspected version 1, submitted 3 August 2026; preprint','Inspected version 2, revised 12 September 2026; first submitted 3 August 2026; preprint')
bib+=r'''
@misc{amoukou2026,
 author={Salim I. Amoukou and Saumitra Mishra and Manuela Veloso},
 title={Correcting Split Selection in Online Decision Trees via Anytime-Valid Inference},
 year={2026}, eprint={2605.31239}, archivePrefix={arXiv},
 url={https://arxiv.org/abs/2605.31239v1}, note={Inspected version 1, 29 May 2026}}
@misc{nakatani2026,
 author={Eiji Nakatani and Hiroya Hashimoto},
 title={{Brier-UDAM} for Paired Prediction-Rule Comparisons: Latent-Risk Interpretation, Observable Contrasts, and Inference},
 year={2026}, eprint={2609.06945}, archivePrefix={arXiv},
 url={https://arxiv.org/abs/2609.06945v1}, note={Inspected version 1, 7 September 2026}}
'''
(tex/'references.bib').write_text(bib)
for f in (root/'phase3/figures').glob('*.pdf'):
 if f.name!='complementarity_diagnostic.pdf':shutil.copy2(f,fig/f.name)
print(tex)

# Post-review replacements are stored separately; apply after reconstruction.
import runpy
runpy.run_path(str(root/'phase4/code/evidence_postreview.py'),run_name='__main__')
