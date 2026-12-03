"""Rebuild the evidence package without replacing original experimental outputs.

Default: audits, one full-training main replay, figures, manuscript.
--full: replay every main and betting batch to results/replayed/ and compare.
Auxiliary synthetic diagnostics can be regenerated with --diagnostics.
"""
from pathlib import Path
import argparse,json,os,subprocess,sys,time
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
PHASE=ROOT/'phase3'
os.environ.setdefault('MPLCONFIGDIR',str(PHASE/'tmp'/'mpl'))
os.environ.setdefault('XDG_CACHE_HOME',str(PHASE/'tmp'/'cache'))
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
os.environ.setdefault('VECLIB_MAXIMUM_THREADS','1')
sys.path.insert(0,str(PHASE/'code'))

def command(args):
    print('RUN',*map(str,args),flush=True)
    subprocess.run(list(map(str,args)),cwd=ROOT,env=os.environ,check=True)
def compare(a,b,path='root'):
    # Timings are measurements, not deterministic numerical outputs.
    if isinstance(a,dict):
        assert set(a)==set(b),(path,set(a)^set(b))
        for k in a:
            if k not in ['elapsed_seconds','config']:compare(a[k],b[k],path+'.'+k)
    elif isinstance(a,list):
        assert len(a)==len(b),path
        for i,(x,y) in enumerate(zip(a,b)):compare(x,y,f'{path}[{i}]')
    elif isinstance(a,(float,int)) and not isinstance(a,bool):
        assert np.isclose(a,b,rtol=1e-9,atol=1e-11),(path,a,b)
    else:assert a==b,(path,a,b)
def main():
    p=argparse.ArgumentParser();p.add_argument('--full',action='store_true');p.add_argument('--diagnostics',action='store_true');p.add_argument('--no-build',action='store_true');args=p.parse_args()
    start=time.perf_counter();report={'full':args.full,'diagnostics':args.diagnostics,'replays':[]}
    for script in ['audit_sequential.py','audit_results.py','audit_betting.py']:
        command([sys.executable,PHASE/'code'/script]+(['--require-complete'] if script=='audit_results.py' else []))
    names=['confirm_eb4096.json','confirm_eb16384.json','confirm_mean16384.json']
    # Optional follow-ups are included if delivered; no invented filenames.
    names += [f.name for f in sorted((PHASE/'results').glob('betting_followup*.json')) if 'summary' not in f.name and 'audit' not in f.name]
    names += [f.name for f in sorted((PHASE/'results').glob('eb_followup*.json')) if 'summary' not in f.name and 'audit' not in f.name]
    if args.full:
        (PHASE/'results'/'replayed').mkdir(exist_ok=True)
        for name in names:
            original=json.loads((PHASE/'results'/name).read_text())
            cmd=original['command'].copy()
            cmd[0]=str(PHASE/'code'/Path(cmd[0]).name)
            cmd[cmd.index('--output')+1]='replayed/'+name
            command([sys.executable]+cmd)
            replay=json.loads((PHASE/'results'/'replayed'/name).read_text())
            compare(original['runs'],replay['runs'],name)
            report['replays'].append({'file':name,'runs':len(replay['runs']),'matched':True})
    else:
        from sequential_growth import run
        data=json.loads((PHASE/'results'/'confirm_eb16384.json').read_text())
        # Entire nonlinear history, five methods, all branches/controls.
        old=next(r for r in data['runs'] if r['task']=='interaction' and r['seed']==61000)
        new=run(old['seed'],old['task'],data['config'])
        compare(old,new)
        report['replays'].append({'file':'confirm_eb16384.json','task':'interaction','seed':61000,'matched':True})
        from betting_growth import run as betting_run
        data=json.loads((PHASE/'results'/'betting_followup4096.json').read_text())
        old=next(r for r in data['runs'] if r['task']=='interaction' and r['seed']==63000)
        new=betting_run(old['seed'],old['task'],data['config'])
        compare(old,new)
        report['replays'].append({'file':'betting_followup4096.json','task':'interaction','seed':63000,'matched':True})
    if args.diagnostics:
        for script in ['evidence_diagnostic.py','complementarity_diagnostic.py']:
            command([sys.executable,PHASE/'code'/script])
    for script in ['summarize.py','plot_evidence_diagnostic.py','plot_complementarity.py',
                   'summarize_betting_followup.py','plot_betting_followup.py']:
        command([sys.executable,PHASE/'code'/script])
    if not args.no_build:
        command(['latexmk','-cd','-pdf','-interaction=nonstopmode','-halt-on-error',PHASE/'manuscript'/'main.tex'])
        import shutil
        (PHASE/'output').mkdir(exist_ok=True)
        shutil.copy2(PHASE/'manuscript'/'main.pdf',PHASE/'output'/'repeated_neural_growth.pdf')
    manifest=json.loads((PHASE/'results'/'prior_manifest.json').read_text())
    import hashlib
    changed=[p for p,h in manifest.items() if not (ROOT/p).exists() or hashlib.sha256((ROOT/p).read_bytes()).hexdigest()!=h]
    assert not changed,changed
    report.update(prior_files_unchanged=len(manifest),wall_seconds=time.perf_counter()-start)
    (PHASE/'results'/'reproduction_audit.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
