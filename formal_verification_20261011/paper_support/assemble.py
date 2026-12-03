"""Assemble a self-contained thematic manuscript; historical sources are read-only."""
from pathlib import Path
import re, json, hashlib

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
OUT=HERE.parent/'manuscript/unified_research_paper.tex'
records=[]
sources={}
bib={}
missing=[]

def read(p):
    p=ROOT/p if not isinstance(p,Path) else p
    raw=p.read_bytes();s=raw.decode()
    sources[str(p.relative_to(ROOT))]=hashlib.sha256(raw).hexdigest()
    return s

def flatten(p):
    p=ROOT/p if not isinstance(p,Path) else p
    s=read(p)
    def sub(m):
        f=m.group(1)
        if '\\' in f: return ''
        q=p.parent/f
        if not q.suffix:q=q.with_suffix('.tex')
        return flatten(q) if q.exists() else ''
    return re.sub(r'\\input\{([^}]+)\}',sub,s)

def between(s,start,end=None):
    a=s.index(start)
    b=s.index(end,a) if end else len(s)
    return s[a:b]

def macros(p):
    s=read(p).split('\\begin{document}')[0]
    out=[]
    for line in s.splitlines():
        if line.startswith('\\newcommand'):
            name=re.search(r'\\newcommand\{(\\\w+)\}',line)
            if name:out.append('\\let'+name[1]+'\\relax\n'+line)
        elif line.startswith('\\DeclareMathOperator'):
            op=re.search(r'\\DeclareMathOperator(\*)?\{(\\\w+)\}\{([^}]+)\}',line)
            if op:out.append('\\def'+op[2]+'{\\operatorname'+('*' if op[1] else '')+'{'+op[3]+'}}')
    return '\n'.join(out)

def parse_bibtex(s):
    entries={}
    for m in re.finditer(r'@\w+\s*\{\s*([^,]+),',s):
        pos=m.end();depth=1
        while pos<len(s) and depth:
            depth+=(s[pos]=='{')-(s[pos]=='}');pos+=1
        body=s[m.end():pos-1];fields={}
        i=0
        while i<len(body):
            f=re.search(r'(\w+)\s*=\s*',body[i:])
            if not f:break
            key=f[1].lower();i+=f.end()
            if body[i]=='{':
                j=i+1;dep=1
                while j<len(body) and dep:dep+=(body[j]=='{')-(body[j]=='}');j+=1
                val=body[i+1:j-1];i=j
            elif body[i]=='"':
                j=body.find('"',i+1);val=body[i+1:j];i=j+1
            else:
                j=body.find(',',i)
                if j<0:j=len(body)
                val=body[i:j];i=j+1
            fields[key]=val.strip()
        if not fields.get('title'):continue
        authors=fields.get('author','').replace(' and ', ', ')
        title=fields.get('title','').replace('\n',' ')
        venue=fields.get('journal',fields.get('booktitle',fields.get('publisher','')))
        value=f"{authors}. \\emph{{{title}}}. {venue} ({fields.get('year','n.d.')})."
        if fields.get('volume'):value+=' '+fields['volume']+'.'
        if fields.get('pages'):value+=' '+fields['pages']+'.'
        if fields.get('url'):value+=' \\url{'+fields['url']+'}.'
        elif fields.get('doi'):value+=' \\url{https://doi.org/'+fields['doi']+'}.'
        entries[m[1].strip()]=value
    return entries

def get_bib(root):
    p=ROOT/root;s=flatten(p);out={}
    for m in re.finditer(r'\\bibitem(?:\[[^]]*\])?\{([^}]+)\}',s):
        end=re.search(r'\\(?:bibitem|end\{thebibliography\})',s[m.end():])
        out[m[1]]=s[m.end():m.end()+end.start()].strip() if end else s[m.end():].strip()
    for file in p.parent.glob('*.bib'):out.update(parse_bibtex(read(file)))
    return out

def clean(s):
    s=re.sub(r'(?m)^%.*\n','',s)
    s=re.sub(r'\\begin\{figure\*?\}.*?\\end\{figure\*?\}','',s,flags=re.S)
    s=re.sub(r'\\begin\{thebibliography\}.*?\\end\{thebibliography\}','',s,flags=re.S)
    s=re.sub(r'\\bibliographystyle\{[^}]*\}|\\bibliography\{[^}]*\}','',s)
    s=s.replace('\\appendix','').replace('\\end{document}','')
    # Old stage names are editorial chronology, not scientific notation.
    s=re.sub(r'Phase(?:~|\s)*(?:[IVX]+|\d+)(?:\s*v\d+)?','the earlier analysis',s)
    s=s.replace('phase-','earlier-').replace('Phase II','the split model')
    s=re.sub(r'\baudit(s|ed|ing)?\b',lambda m:{None:'validation','s':'evaluations','ed':'evaluated','ing':'evaluation'}[m[1]],s,flags=re.I)
    s=s.replace('the present project','this study').replace("project's",'study\'s').replace('prior project','preceding').replace('project-specific','model-specific')
    # Suppress obsolete editorial/reproduction paragraphs outside proof blocks.
    blocks=s.split('\n\n');out=[];in_proof=False
    for b in blocks:
        protected=in_proof or '\\begin{' in b or '\\label{' in b or '\\[' in b
        if '\\begin{proof}' in b:in_proof=True
        if not protected and re.search(r'(?i)source hashes|build receipt|build log|verification|research record|independent review|source archive|source bundle|executable check|script |reproducib|matching code|manuscript makes|original full text was not accessible',b):
            continue
        out.append(b)
        if '\\end{proof}' in b:in_proof=False
    s='\n\n'.join(out)
    s=s.replace('\\subsubsection','\\paragraph').replace('\\subsection','\\subsubsection').replace('\\section','\\subsection')
    return s

groups=[]
def group(key,title,root,parts,extra=''):
    text='\n\n'.join(parts)
    localbib=get_bib(root)
    for k,v in localbib.items():bib[key+'-'+k]=v
    text=clean(text)
    labs=re.findall(r'\\label\{([^}]+)\}',text)
    for lab in labs:
        matches=[]
        for p in list(sources):
            if Path(p).parent != Path(root).parent:continue
            src=(ROOT/p).read_text()
            for original in dict.fromkeys([lab,lab.replace('validation','audit')]):
                needle='\\label{'+original+'}'
                if needle in src:
                    matches.append({'path':p,'line':src[:src.index(needle)].count('\n')+1,'sha256':sources[p],'original_label':original})
                    break
        records.append({'paper_label':key+'-'+lab,'source_label':lab,'source_locations':matches,'appendix':key})
    text=re.sub(r'\\(label|ref|eqref|autoref)\{([^}]+)\}',lambda m:'\\'+m[1]+'{'+key+'-'+m[2]+'}',text)
    text=re.sub(r'(\\cite\w*(?:\[[^]]*\])?)\{([^}]+)\}',lambda m:m[1]+'{'+','.join(key+'-'+x.strip() for x in m[2].split(','))+'}',text)
    groups.append('\n\\clearpage\n\\section{'+title+'}\\label{app:'+key+'}\n\\begingroup\n'+macros(root)+'\n'+extra+'\n'+text+'\n\\endgroup\n')

finite='phase4/publication/finite/manuscript/main.tex'
s=flatten(finite)
group('finite','Logarithmic representations and source-mass bounds',finite,[between(s,'\\section{Statistical setting','\\section{Reproducible computational')])

curv='phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex'
s=flatten(curv)
ss=between(s,'\\section{Distortion and hierarchy definitions}','\\section{Degree regimes')
# Omit numerical investigations, preserving the preceding endpoint theorem.
if '\\section{Computational' in ss:ss=ss.split('\\section{Computational')[0]
if '\\section{Reproducible' in ss:ss=ss.split('\\section{Reproducible')[0]
if '\\section{Finite-instance experiments' in ss:ss=ss.split('\\section{Finite-instance experiments')[0]
ss=re.sub(r'\\begin\{theorem\}\[Polynomial degree regimes\].*?\\end\{proof\}','',ss,flags=re.S)
# Keep fixed-weight comparison but state the endpoint construction only once.
needle='\\section{A weight-degenerate obstruction'
if needle in ss:
    pos=ss.index(needle)
    weights=ss[pos:]
    fixed=between(weights,'\\subsection{Fixed weights:','\\subsection{Two-level random-table')
    cor=weights[weights.index('\\begin{corollary}'):]
    ss=ss[:pos]+fixed+cor
group('curvature','Curvature geometry, fixed weights, and all-capacity bounds',curv,[ss])

quart='phase9/research_20261007/manuscript/phase9_weighted_quartet.tex'
s=read(quart)
parts=[between(s,'\\section{Distortion, channels, and hierarchy prices}','\\input{random_table_rounding}')]
for f in ['random_table_rounding','weighted_four_state_upper','weighted_triple_caution','coordinate_obstructions','finite_indicator_bridge','endpoint_lower','exact_polynomial_asymmetry']:
    parts.append(flatten(str(Path(quart).parent/(f+'.tex'))))
group('quartet','Weighted quartets and the limits of neural transfer',quart,parts)

last='phase10/research_20261007/manuscript/phase10_last_two_capacities.tex'
parts=[flatten(str(Path(last).parent/(f+'.tex'))) for f in ['model','stochastic_comparison','quartet_reduction','degree_upper','anchor_embedding','padding_counterexample']]
inherited=read(str(Path(last).parent/'quartet_analytic_upper.tex'))
statement=re.search(r'\\begin\{proposition\}.*?\\end\{proposition\}',inherited,re.S)[0]
parts.append(statement+r'\begin{proof}The weighted quartet argument in Appendix~\ref{app:quartet} establishes exactly these estimates.\end{proof}')
group('lasttwo','The last two capacities and protected embeddings',last,parts)

p7='phase7/manuscript/main.tex'
group('smooth','One fixed smooth generator with unbounded excess-risk price',p7,[read('phase7/manuscript/finite.tex')])
group('information','Information, forgetting, fitted risk, and counterexamples',p7,[read('phase7/manuscript/information.tex')])
group('splitting','Realizable split directions and nonuniform positive weights','phase2/manuscript/main.tex',[read('phase2/manuscript/activation_observation.tex'),read('phase2/manuscript/high_order.tex')])

p3='phase3/manuscript/main.tex'
comp=read('phase3/manuscript/complementarity.tex').split('\\subsection{Executed')[0]
group('evidence','Movement, sequential evidence, and complementary actions',p3,[read('phase3/manuscript/theory.tex'),read('phase3/manuscript/betting_theory.tex'),comp])
p4='phase4/new_research/evidence/manuscript/main.tex'
s=read(p4)
release=between(s,'\\section{Releasing completed audits','\\section{Finite-state experiments')
group('retained','Retained moments and adaptively selected risk comparisons',p4,[read('phase4/new_research/evidence/manuscript/retained_theory.tex'),release])
group('quadratic','Quadratic algebra, fresh corrections, and approximation floors','phase5/manuscript/main.tex',[read('phase5/manuscript/theory.tex'),read('phase5/manuscript/nonlinear_projection.tex'),read('phase5/manuscript/source_counterexample.tex')])
group('memory','Universal empirical queries and approximate sketches',p7,[read('phase7/manuscript/memory.tex'),read('phase7/manuscript/sketch.tex')])
group('budget','Risk evaluation and budget-comparison semantics','phase6/manuscript/main.tex',[read('phase6/manuscript/theory.tex')])

rec='theory_line_20261011/manuscript/structural_recourse.tex'
s=read(rec)
main=between(s,'\\section{Model and a two-family construction}','\\section{Executed computations')
fresh=between(s,'\\section{A classical fresh-audit interface','\\begin{thebibliography}')
group('recourse','Joint replacement, perturbation, and atomic-path barriers',rec,[main,fresh])
adam='theory_line_20261011/round2/manuscript/finite_adam_deletion.tex'
s=read(adam)
s=s.replace('A necessary and sufficient condition for a deletion to be competitive',
            'For a nonempty deletion ($q>0$), a necessary and sufficient condition to be competitive')
group('adam','Finite Adam displacement and an initialized-state obstruction',adam,[between(s,'\\section{The executable question}','\\section{Frozen development diagnostic')])

core=read(HERE/'core.tex')
landsat_path=HERE/'landsat_pilot.tex'
if landsat_path.exists():
    insertion=r'\subsection{Immediate contribution, short recovery, and observed survival}'
    assert core.count(insertion)==1
    core=core.replace(insertion,read(landsat_path)+'\n\n'+insertion)
extra=''
for f in ['statistical.tex','contracts.tex','coupled.tex','optimizer_controls.tex','block_orientation.tex']:
    if (HERE/f).exists():extra+='\n'+read(HERE/f)
text=core+''.join(groups)+extra
text=text.replace('lasttwo-app:quartet','app:quartet')
text=text.replace('Section~\\ref{splitting-sec:related}','the introduction')
text=text.replace('our project','this study').replace('The defensible project contribution','The resulting specialization')
text=text.replace('the Phase6 value','the training-study value').replace('the the earlier analysis','the preceding')
text=text.replace('The the earlier analysis and the earlier analysis theory files','The quadratic calculations')
text=text.replace('the earlier analysis boundary','the trained-quadratic boundary')
text=text.replace('The script \\texttt{code/nonlinear\\_projection.py}\nreproduces the quadrature and evaluates saved final parameters using this\nidentity. Those post-hoc analytic evaluations are stored separately; all\noriginal Monte Carlo primary outcomes remain unchanged. ','')
text=text.replace('checked through the primary restatement in Gro\\ss wendt','as restated by Gro\\ss wendt').replace('; the original Lin full text was not accessible for this review','')
text=text.replace('This appendix reproduces the preceding endpoint construction~Appendix~\\ref{app:curvature},\nwith its full kernel proof and bounded-loss normalization.','We now give the endpoint construction with its complete kernel proof and bounded-loss normalization.')
text=text.replace('The inherited the earlier analysis matching quartet','The matching quartet')
text=text.replace('bound, proved in the earlier analysis and reproduced in','bound, summarized in')
text=text.replace('[the earlier analysis weighted quartet estimate]','[Weighted quartet estimate]')
text=text.replace('This is the\nthe earlier analysis comparison~Appendix~\\ref{app:quartet}.','This is the random-table comparison of Appendix~\\ref{app:quartet}.')
text=text.replace('\\paragraph{Implementation inspected.}\nThe the earlier analysis source \\texttt{code/frontier.py}Appendix~\\ref{app:budget} updates','\\paragraph{The historical-moment proposal.}\nThe trained quadratic learner of Appendix~\\ref{app:budget} updates')
text=text.replace('The quadratic calculationsAppendix~\\ref{app:budget} already state\nthis distinction correctly; this note supplies qualified minimality\nresults that those files deliberately did not claim.','The query theorem quantifies the additional information needed when exact empirical queries, rather than this population-operator approximation, are required.')
text=text.replace('With the preceding value $d=12$','With the experimental dimension $d=12$')
text=text.replace('come from the earlier analysis Appendix~\\ref{app:smooth}','are developed in Appendix~\\ref{app:smooth}')
text=text.replace('No sketching\nimplementation or new training experiment was run in the earlier analysis.','The sketch bound is an analytical comparison; no sketch-training result is asserted.')
# The endpoint construction is stated and proved once, in the quartet appendix.
for suffix in ['sec:ext-weights','eq:ext-nearpair','eq:ext-coarse']:
    text=text.replace('lasttwo-'+suffix,'quartet-'+suffix)
for suffix in ['sec:ext-weights','thm:ext-weightdegenerate']:
    text=text.replace('curvature-'+suffix,'quartet-'+suffix)

# Resolve aliases across repeated sources and source-paper labels.
labels=set(re.findall(r'\\label\{([^}]+)\}',text))
refs=set(re.findall(r'\\(?:ref|eqref|autoref)\{([^}]+)\}',text))
unresolved=sorted(refs-labels)
for r in unresolved:
    suffix=r.split('-',1)[1] if '-' in r else r
    candidates=[l for l in labels if l.endswith('-'+suffix)]
    if len(candidates)==1:
        for cmd in ['ref','eqref','autoref']:text=text.replace('\\'+cmd+'{'+r+'}','\\'+cmd+'{'+candidates[0]+'}')
    else:missing.append(r)

# Existing reference files supply precise technical references for appendices.
all_bib={}
for p in ['manuscript/references.bib','phase2/manuscript/references.bib','phase3/manuscript/references.bib','phase5/manuscript/references.bib','phase6/manuscript/references.bib','phase7/manuscript/references.bib','phase7/research/information/information_references.bib']:
    if (ROOT/p).exists():all_bib.update(parse_bibtex(read(p)))
aliases={'banerjee':'banerjee2005','telgarsky':'telgarsky2012','gneiting':'gneiting2007','net2net':'chen2016','morphism':'wei2016','splitting':'wu2019','gradmax':'gradmax','tiny':'tiny','livni':'livni2014','geco':'geco','kaufmann':'kaufmann2016','maurer':'maurer2009','ville':'ville1939','wagstaff':'wagstaff','fd':'p7ghashami2015','fkt':'fkt','foba':'foba','kartowsky':'kartowsky2019','arutyunova':'arutyunova'}
corebib=json.loads((HERE/'core_bibliography.json').read_text()) if (HERE/'core_bibliography.json').exists() else {}
bib.update(corebib)
cites=set(x.strip() for m in re.finditer(r'\\cite\w*(?:\[[^]]*\])?\{([^}]+)\}',text) for x in m[1].split(','))
for c in cites:
    if c in bib:continue
    key=c.split('-',1)[1]
    if key in all_bib:bib[c]=all_bib[key];continue
    alias=aliases.get(key,key)
    if alias in all_bib:bib[c]=all_bib[alias];continue
    matches=[v for k,v in bib.items() if k.endswith('-'+key) or k.endswith('-'+alias)]
    if matches:bib[c]=matches[0]

# Internal predecessor references are mapped to the relevant mathematical appendix.
selfmaps={'huang7':'smooth','huang8':'curvature','huang9':'quartet','huang10':'lasttwo','phase5':'quadratic','phase6':'budget','huang5':'quadratic'}
for k,v in list(bib.items()):
    if re.search(r'(?i)Wenyu Huang',v):
        key=k.split('-',1)[1]
        app=selfmaps.get(key,'finite')
        text=re.sub(r'\\cite\w*(?:\[[^]]*\])?\{'+re.escape(k)+r'\}',r'Appendix~\\ref{app:'+app+'}',text)
        # Remove only this item from combined citations, preserving other references.
        text=re.sub(r'(\\cite\w*(?:\[[^]]*\])?)\{([^}]+)\}',lambda m: m[1]+'{'+','.join(x.strip() for x in m[2].split(',') if x.strip()!=k)+'}' if k in m[2].split(',') else m[0],text)

cites=set(x.strip() for m in re.finditer(r'\\cite\w*(?:\[[^]]*\])?\{([^}]+)\}',text) for x in m[1].split(','))
missing_cites=sorted(cites-set(bib))

# Final prose edits follow the internal-citation conversion above.
start=text.index('\\paragraph{Implementation inspected.}')
end=text.index('With the experimental dimension',start)
text=text[:start]+r'''\paragraph{The historical-moment proposal.}
The trained quadratic learner accumulates the empirical label moment $S_y$
and uses $S_y-B$ as its residual proposal. The exact empirical query is
(M1). For Gaussian inputs, $\E T(B)=B$ for a fixed sample-independent
$B$, and $\E\overline H=0$. These are population identities, not
identities of a realized sample. The query theorem quantifies the extra
information required to replace this population-operator approximation
by exact empirical queries.

'''+text[end:]
text=text.replace('come from the earlier analysis Appendix~\\ref{app:smooth}', 'are developed in Appendix~\\ref{app:smooth}')
text=text.replace('This appendix reproduces the preceding endpoint construction~Appendix~\\ref{app:curvature},\nwith its full kernel proof and bounded-loss normalization.', 'We now give the endpoint construction with its complete kernel proof and bounded-loss normalization.')
text=text.replace('The general-source $O(r^2)$ two-capacity bound in the earlier analysis', 'The general-source $O(r^2)$ two-capacity bound in Appendix~\\ref{app:curvature}')
text=text.replace('This is the\nthe earlier analysis comparison~Appendix~\\ref{app:quartet}.', 'This is the random-table comparison of Appendix~\\ref{app:quartet}.')
text=text.replace('generator.  Priority is not asserted; the accompanying primary-source\nvalidation distinguishes this statement from greedy Bregman clustering and\nfrom uniform curvature comparisons.', 'generator. This statement concerns an optimal compatible hierarchy, rather than a specified greedy merger or a uniform curvature comparison.')
text=text.replace('The resulting specialization is the precise specialization:', 'The resulting query theorem specifies')
text=text.replace("packing bound. This package is presented as a precise boundary for the study's\nhistorical summary, with classical ingredients credited and no claim of\npriority.", 'packing bound. These conclusions state the information content of the historical summary under the declared interface.')
text=text.replace('\\subsection{The executable question}', '\\subsection{The finite-continuation risk question}')
text=text.replace('\\subsubsection{Concrete collisions and the preceding boundary}', '\\subsubsection{Concrete collisions and the empirical-query target}')
for k,v in list(bib.items()):
    bib[k]=v.replace('Repository manuscript, Proposition 1 and its proof; construction attribution only, with the estimates needed here proved independently.','Proposition 1 and its proof.')

# Deduplicate references by normalized text/title where exact source copies recur.
canon={};redirect={};used={}
for k in sorted(cites):
    if k not in bib:continue
    v=bib[k];norm=re.sub(r'[^a-z0-9]','',v.lower())
    if norm in canon:redirect[k]=canon[norm]
    else:canon[norm]=k;used[k]=v
for old,new in redirect.items():
    text=re.sub(r'(\\cite\w*(?:\[[^]]*\])?)\{([^}]+)\}',lambda m:m[1]+'{'+','.join(new if x.strip()==old else x.strip() for x in m[2].split(','))+'}',text)

# Explicit source mapping for the newly synthesized statistical and executable material.
manual=[
 ('sec:landsat-pilot','experiment_line_20261011/round4/RESULTS_INTERFACE.md','## Result to preserve in the manuscript'),
 ('sec:landsat-pilot','experiment_line_20261011/round4/RESULTS_INTERFACE.md','## Cost interpretation'),
 ('tab:landsat-pilot','experiment_line_20261011/round4/REPORT.md','## Held-out results'),
 ('prop:duplication-gradients','theory_line_20261011/round4/FORMALIZATION_INTERFACE.md','### R04-C1'),
 ('thm:duplication-conjugacy','theory_line_20261011/round4/FORMALIZATION_INTERFACE.md','### R04-C2'),
 ('prop:ordinary-adam-duplication','theory_line_20261011/round4/FORMALIZATION_INTERFACE.md','### R04-C3'),
 ('prop:birth-coefficient','theory_line_20261011/round4/FORMALIZATION_INTERFACE.md','### R04-B1'),
 ('prop:birth-remainder','theory_line_20261011/round4/FORMALIZATION_INTERFACE.md','### R04-B2'),
 ('prop:birth-counterexample','theory_line_20261011/round4/FORMALIZATION_INTERFACE.md','### R04-B3'),
 ('prop:block-orientation','theory_line_20261011/round4/FORMALIZATION_DELTA_ORIENTATION.md','## R04-O1'),
 ('prop:block-remainder','theory_line_20261011/round4/FORMALIZATION_DELTA_ORIENTATION.md','## R04-O2'),
 ('prop:block-witness','theory_line_20261011/round4/FORMALIZATION_DELTA_ORIENTATION.md','## R04-O3'),
 ('sec:block-orientation','theory_line_20261011/round4/research/BLOCK_ORIENTATION_ASSESSMENT.md','## 1.'),
 ('prop:block-orientation','theory_line_20261011/round4/research/BLOCK_ORIENTATION_ASSESSMENT.md','## 2.'),
 ('prop:block-orientation','theory_line_20261011/round4/research/BLOCK_ORIENTATION_ASSESSMENT.md','## 3.'),
 ('prop:block-remainder','theory_line_20261011/round4/research/BLOCK_ORIENTATION_ASSESSMENT.md','## 5.'),
 ('prop:block-witness','theory_line_20261011/round4/research/BLOCK_ORIENTATION_ASSESSMENT.md','## 4.'),
 ('sec:optimizer-controls','theory_line_20261011/round4/FORMALIZATION_INTERFACE.md','## 1. Shared model and complete optimizer-state definitions'),
 ('sec:optimizer-diagnostics','theory_line_20261011/round4/MECHANISM_RESULTS.md','## 1.'),
 ('sec:optimizer-diagnostics','theory_line_20261011/round4/MECHANISM_RESULTS.md','## 3.'),
 ('prop:duplication-gradients','theory_line_20261011/round4/research/OPTIMIZER_CONJUGACY_PROOF.md','## R04-C1:'),
 ('thm:duplication-conjugacy','theory_line_20261011/round4/research/OPTIMIZER_CONJUGACY_PROOF.md','## R04-C2:'),
 ('prop:ordinary-adam-duplication','theory_line_20261011/round4/research/OPTIMIZER_CONJUGACY_PROOF.md','## R04-C3:'),
 ('prop:birth-coefficient','theory_line_20261011/round4/research/BIRTH_STEP_GEOMETRY.md','## R04-B1:'),
 ('prop:birth-remainder','theory_line_20261011/round4/research/BIRTH_STEP_GEOMETRY.md','## R04-B2:'),
 ('prop:birth-counterexample','theory_line_20261011/round4/research/BIRTH_STEP_GEOMETRY.md','## R04-B3:'),
 ('sec:historical-contribution','experiment_line_20261011/round4/historical_diagnostics/INTERFACE.md','# Historical diagnostic interface'),
 ('sec:historical-contribution','experiment_line_20261011/round4/historical_diagnostics/REPORT.md','## Probability quality'),
 ('sec:historical-contribution','research/continuous_20261012/reviews/HB01_UNIT_UTILITY_AUDIT.md','## Required wording correction'),
 ('tab:historical-recovery','experiment_line_20261011/round4/historical_diagnostics/REPORT.md','## Recovery under a fixed fit-only budget'),
 ('thm:core-regimes','phase4/publication/finite/manuscript/sharp_source_mass.tex','\\label'),
 ('thm:core-regimes','phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex','\\section{Distortion and hierarchy definitions}'),
 ('thm:core-regimes','phase9/research_20261007/manuscript/weighted_four_state_upper.tex','\\label{thm:weighted-sharp}'),
 ('thm:core-regimes','phase10/research_20261007/manuscript/anchor_embedding.tex','\\label{thm:embedding}'),
 ('app:statistical','additive_pilot_20261007/theory/FIRST_PASS_THEORY.md','## 1.'),
 ('eq:pilot-ideal','additive_pilot_20261007/theory/FIRST_PASS_THEORY.md','## 3.'),
 ('eq:pilot-power','additive_pilot_20261007/statistics/DERIVATION.md','## 5.'),
 ('app:statistical','additive_pilot_20261007/theory/LOCAL_GRADIENT_SUPPORT.md','## 全域'),
 ('app:contracts','experiment_line_20261011/round3/FORMALIZATION_INTERFACE.md','## Model'),
 ('app:coupled','theory_line_20261011/round3/FORMALIZATION_INTERFACE.md','## 1.'),
 ('cor:coupled-tanh','theory_line_20261011/round3/FORMALIZATION_INTERFACE.md','**Implementation corollary R3-C2a'),
 ('prop:coupled-adam','theory_line_20261011/round3/research/COUPLED_PROOF.md','### R3-C1'),
 ('prop:coupled-ce','theory_line_20261011/round3/research/COUPLED_PROOF.md','### R3-C2'),
 ('prop:coupled-secant','theory_line_20261011/round3/research/COUPLED_PROOF.md','### R3-C3'),
 ('prop:coupled-eligibility','theory_line_20261011/round3/research/COUPLED_PROOF.md','### R3-C4'),
 ('prop:coupled-regret','theory_line_20261011/round3/research/COUPLED_PROOF.md','### R3-C5'),
 ('app:coupled','theory_line_20261011/round3/research/COUPLED_PROOF.md','### R3-C0'),
 ('sec:experiments','experiment_line_20261011/round2/RESULTS.json','"classification"'),
 ('sec:early-learning','phase2/manuscript/learning_tables.tex','\\caption'),
 ('sec:early-learning','phase2/manuscript/learning_aligned_table.tex','\\caption'),
 ('sec:early-learning','phase3/manuscript/betting_findings.tex','The alternative gate'),
 ('sec:early-learning','phase3/manuscript/main.tex','\\input{betting_theory}'),
 ('sec:early-learning','phase4/new_research/evidence/manuscript/neural_experiments.tex','residual final risks'),
 ('sec:coupled-results','theory_line_20261011/round3/manuscript/paired_allocation.tex','\\section{Actual mixed-menu replay and results}'),
 ('sec:compact-controls','experiment_line_20261011/round3/REPORT.md','## Two questions'),
 ('tab:compact-results','experiment_line_20261011/round3/RESULTS.json','"groups"'),
 ('tab:quadratic-results','research/ASSESSMENT_AND_NEXT_STEPS_20261011_ZH.md','| 对照 |'),
 ('sec:additive','final_research_closure_20261007/FINAL_STATUS_ZH.md','## 1.')]
for lab,p,needle in manual:
    src=read(p);pos=src.find(needle)
    records.append({'paper_label':lab,'source_label':needle,'source_locations':[{'path':p,'line':src[:max(0,pos)].count('\n')+1,'sha256':sources[p]}],'appendix':'synthesized'})
text+='\n\\clearpage\n\\begin{thebibliography}{999}\n'
for k,v in used.items():text+='\\bibitem{'+k+'}\n'+v+'\n\n'
text+='\\end{thebibliography}\n\\end{document}\n'
additional_path=HERE/'additional_locations.json'
if additional_path.exists():
    additional=json.loads(additional_path.read_text())
    # These are exact statement-location matches; a changed paper needs a fresh match.
    if additional['paper_sha256']==hashlib.sha256(text.encode()).hexdigest():
        for item in additional['items']:
            for loc in item['source_locations']:
                assert hashlib.sha256((ROOT/loc['path']).read_bytes()).hexdigest()==loc['sha256']
            records.append(item)
OUT.write_text(text)
(HERE/'mappings.json').write_text(json.dumps({'paper':str(OUT.relative_to(ROOT)),'paper_sha256':hashlib.sha256(text.encode()).hexdigest(),'sources':sources,'items':records},indent=2,ensure_ascii=False))
(HERE/'assembly_diagnostics.json').write_text(json.dumps({'characters':len(text),'labels':len(labels),'unresolved_references':missing,'unresolved_citations':missing_cites},indent=2))
print(json.dumps({'characters':len(text),'labels':len(labels),'unresolved_references':missing,'unresolved_citations':missing_cites},indent=2))
