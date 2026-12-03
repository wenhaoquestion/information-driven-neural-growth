"""Prospectively specified development selection; preserve all trial records."""
import argparse,json,pathlib,numpy as np
ROOT=pathlib.Path(__file__).resolve().parents[1]
def load(path):return json.loads(path.read_text())
def screen():
    rows=load(ROOT/'results/development/summary.json');cached=[r for r in rows if r['arm']=='cached'];base_ce=np.mean([r['ce'] for r in cached]);base_work=np.mean([r['structural_work'] for r in cached]);scores=[]
    for q in [1,2]:
        r=[r for r in rows if r['arm']==f'q{q}'];diff=float(np.mean([x['ce'] for x in r])-base_ce);ratio=float(np.mean([x['structural_work'] for x in r])/base_work)
        scores.append({'q':q,'mean_development_ce_increase':diff,'structural_ratio_of_means':ratio,'passes':bool(diff<=.005 and ratio<=.85)})
    passed=[r for r in scores if r['passes']];chosen=min(passed,key=lambda r:r['q']) if passed else min(scores,key=lambda r:(r['mean_development_ce_increase'],r['q']))
    out={'q':chosen['q'],'development_success':bool(passed),'candidates':scores,'ce_margin':.005,'structural_ratio_target':.85,'status':'frozen before transfer outcomes; no pristine Optical test claim'}
    target=ROOT/'configs/selected_screen.json'
    with target.open('x') as f:json.dump(out,f,indent=2)
    print(json.dumps(out,indent=2))
def rates(stages,write):
    rows=[]
    for s in stages:rows+=load(ROOT/'results'/s/'summary.json')
    out={};grid=sorted(set(r['lr'] for r in rows))
    for arm in sorted(set(r['arm'] for r in rows)):
        values=[]
        for lr in grid:
            subgroup=[r['ce'] for r in rows if r['arm']==arm and r['lr']==lr];assert len(subgroup)==2
            values.append((float(np.mean(subgroup)),lr))
        mean,lr=min(values);out[arm]={'lr':lr,'mean_development_ce':mean,'grid':[{'lr':l,'mean_ce':m} for m,l in values]}
    if write:
        with (ROOT/'configs/selected_transfer_rates.json').open('x') as f:json.dump(out,f,indent=2)
    else:
        lower=any(v['lr']==min(grid) for v in out.values());upper=any(v['lr']==max(grid) for v in out.values())
        print('Prospective boundary extension needed:',{'lower':lower,'upper':upper,'additional_rates':([.0003] if lower else [])+([.03] if upper else [])})
    print(json.dumps({k:v['lr'] for k,v in out.items()},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('kind',choices=['screen','rates']);p.add_argument('--stages',nargs='+',default=['transfer_development']);p.add_argument('--write',action='store_true');a=p.parse_args()
    if a.kind=='screen':screen()
    else:rates(a.stages,a.write)
