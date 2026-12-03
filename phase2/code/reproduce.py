"""Verify and rebuild Phase II without modifying the Phase I baseline.
--full also replays principal neural ensembles into separate result files.
"""
from pathlib import Path
import argparse,json,subprocess,sys,os,hashlib,platform,time,shutil,re,math,importlib.metadata
ROOT=Path(__file__).resolve().parents[1];PROJECT=ROOT.parent

def compare(old,new,path='runs'):
    if isinstance(old,dict):
        for k,v in old.items():
            assert k in new,f'{path}/{k} missing'
            compare(v,new[k],path+'/'+k)
    elif isinstance(old,list):
        assert len(old)==len(new),(path,len(old),len(new))
        for i,(a,b) in enumerate(zip(old,new)):compare(a,b,f'{path}/{i}')
    elif isinstance(old,(int,float)) and not isinstance(old,bool):
        assert math.isclose(old,new,rel_tol=1e-9,abs_tol=1e-11),(path,old,new)
    else:assert old==new,(path,old,new)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--full',action='store_true');args=ap.parse_args()
    env=os.environ.copy();env.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MPLCONFIGDIR=str(PROJECT/'tmp/matplotlib'))
    logs=ROOT/'results/reproduction_logs';logs.mkdir(parents=True,exist_ok=True)
    records=[];start=time.time()
    def run(cmd):
        print('Running', ' '.join(str(x) for x in cmd),flush=True);t=time.time()
        r=subprocess.run([str(x) for x in cmd],cwd=PROJECT,env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        log=logs/f'{len(records):02d}.log';log.write_text(r.stdout)
        records.append({'command':[str(x) for x in cmd],'returncode':r.returncode,'seconds':time.time()-t,'log':str(log.relative_to(ROOT))})
        if r.returncode:print(r.stdout[-8000:]);raise RuntimeError('Reproduction command failed')
    manifest=json.loads((ROOT/'baseline/sha256.json').read_text())
    changed=[name for name,sha in manifest.items() if hashlib.sha256((PROJECT/name).read_bytes()).hexdigest()!=sha]
    assert not changed,('Phase I files changed',changed)
    if args.full:
        tasks=[('learning_neural_probe.py','learning_neural_probe32.json',['--seeds','32','--seed-base','17000']),
               ('learning_neural_probe.py','learning_neural_aligned32.json',['--seeds','32','--seed-base','41000']),
               ('learning_curvature_bridge.py','learning_curvature_bridge64.json',['--seeds','64'])]
        for script,name,extra in tasks:
            run([sys.executable,ROOT/'code'/script,*extra,'--output','replayed/'+name])
            compare(json.loads((ROOT/'results'/name).read_text())['runs'],json.loads((ROOT/'results/replayed'/name).read_text())['runs'])
    for script in ['code/audit_quartet.py','code/audit_controller_witness.py','code/learning_check.py','code/audit_learning.py',
                   'research/theory_checks.py','code/high_order.py','research/high_order_independent.py',
                   'code/score_sampling.py','research/score_sampling_checks.py','code/learning_summarize.py','code/plot_learning.py','code/plot_theory.py']:
        run([sys.executable,ROOT/script])
    run(['latexmk','-cd','-pdf','-interaction=nonstopmode','-halt-on-error',ROOT/'manuscript/main.tex'])
    log=(ROOT/'manuscript/main.log').read_text()
    issues=[line for line in log.splitlines() if re.search(r'Overfull|undefined|Missing character|LaTeX Error',line,re.I)]
    assert not issues,issues
    out=ROOT/'output';out.mkdir(exist_ok=True)
    shutil.copyfile(ROOT/'manuscript/main.pdf',out/'realizable_neural_growth.pdf')
    deps=['numpy','scipy','mpmath','matplotlib']
    (ROOT/'results/environment.json').write_text(json.dumps({'python':sys.version,'platform':platform.platform(),'cpu_count':os.cpu_count(),
        'packages':{d:importlib.metadata.version(d) for d in deps},'thread_limits_used':{k:env[k] for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS']},
        'latexmk':shutil.which('latexmk'),'pdftoppm':shutil.which('pdftoppm'),'gpu':'Not used; no accessible accelerator assumed'},indent=2))
    changed=[name for name,sha in manifest.items() if hashlib.sha256((PROJECT/name).read_bytes()).hexdigest()!=sha]
    assert not changed,changed
    report={'status':'passed','full_neural_replay':args.full,'neural_comparison_tolerance':{'relative':1e-9,'absolute':1e-11},
        'baseline_files_checked':len(manifest),'phase1_changed_files':changed,'latex_issues':issues,'commands':records,'wall_seconds':time.time()-start}
    (ROOT/'results/reproduction.json').write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k!='commands'},indent=2))
if __name__=='__main__':main()
