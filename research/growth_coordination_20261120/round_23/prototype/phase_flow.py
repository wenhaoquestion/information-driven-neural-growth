"""Trace the issue phase of each decision to the phase where its gain was earned."""
from collections import defaultdict

import numpy as np

from analysis_common import CONDITIONS, OUT, SEEDS, estimate, rows, write

PHASE=('stable','phase_one','phase_two')
MARKS=('held','expected')
ORDERS=('G_prefix','U_prefix')


def phase(t):
    return int(t>=56)+int(t>=120)


def main():
    matrices=defaultdict(lambda:np.zeros((3,3,2,2)))
    for r in rows(OUT/'controlled_horizons.csv.gz'):
        k=r['law'],int(r['delay']),r['order'],int(r['seed'])
        source=phase(int(r['switch_issue']));target=phase(int(r['target_issue']))
        assert source<=target
        matrices[k][source,target,int(int(r['horizon'])>3)]+=[float(r[m+'_gain']) for m in MARKS]
    cases=[];group=defaultdict(list)
    for l,d in CONDITIONS:
        for o in ORDERS:
            for seed in SEEDS:
                m=matrices[l,d,o,seed]
                for i,ps in enumerate(PHASE):
                    for j,pt in enumerate(PHASE):
                        q=ps,pt;v=m[i,j]
                        case=dict(law=l,delay=d,order=o,seed=seed,switch_phase=ps,target_phase=pt)
                        for s,x in [('first3',v[0]),('later',v[1]),('total',v.sum(axis=0))]:
                            for mi,metric in enumerate(MARKS):
                                case[s+'_'+metric]=x[mi]
                                group[l,d,o,ps,pt,s,metric].append(float(x[mi]))
                        cases.append(case)
    for r in rows(OUT/'seed_windows.csv'):
        if r['window'] not in PHASE:continue
        k=r['law'],int(r['delay']),r['order'],int(r['seed']);i=PHASE.index(r['window'])
        value=matrices[k][i].sum(0) if r['axis']=='switch' else matrices[k][:,i].sum(0)
        for j,segment in enumerate(('first3','later')):
            for h,met in enumerate(MARKS):assert abs(value[j,h]-float(r[segment+'_'+met]))<1e-9
    write(OUT/'phase_flow_seeds.csv',cases)
    summary=[dict(law=k[0],delay=k[1],order=k[2],switch_phase=k[3],target_phase=k[4],segment=k[5],
                  metric=k[6],**estimate(v)) for k,v in group.items()]
    write(OUT/'phase_flow_intervals.csv',summary)
    lines=['# Which decisions affected the later subgroup phase?','',
           'Each cell sums actual switch contributions across all its origin and target blocks within a seed, then averages the 24 seeds. The two axes refer to different times. A decision made under common drift may earn most of its gain after subgroup drift begins. The intervals use paired seed standard errors.','',
           '| Original prefix | Switch decision phase | Target phase | Held contribution | Expected contribution |',
           '|---|---|---|---:|---:|']
    for o in ORDERS:
        for i,src in enumerate(PHASE):
            for dst in PHASE[i:]:
                cells=[]
                for met in MARKS:
                    e=estimate(group['common_subgroup',2,o,src,dst,'total',met])
                    cells.append(f"{e['mean']:+.2f} [{e['lo']:+.2f}, {e['hi']:+.2f}]")
                lines.append('| '+' | '.join([o,src,dst,*cells])+' |')
    lines+=['','[Seed-level contributions](phase_flow_seeds.csv) · [Both clocks, controls and near/later intervals](phase_flow_intervals.csv)']
    (OUT/'phase_flow.md').write_text('\n'.join(lines)+'\n')

if __name__=='__main__':main()
