"""Verify native role evidence, domain support, alternative nominees on matched histories, and original service."""
import argparse
from collections import Counter,defaultdict
import csv
from datetime import datetime
import gzip
import hashlib
import importlib.util
import io
from itertools import groupby
import json
import math
from pathlib import Path
import sys
import numpy as np
HERE=Path(__file__).resolve().parent
SOURCE=HERE/"source"
SITES={"broadway":("j4vh-b42a","nb"),"fremont":("65db-xm6k","fremont_bridge_sb")}
KEYS={"broadway":"R25-A","fremont":"R23-A"}
spec=importlib.util.spec_from_file_location("original_service",HERE.parents[1]/"round_24/evaluation/mechanism.py")
old=importlib.util.module_from_spec(spec);sys.modules[spec.name]=old;spec.loader.exec_module(old)
GATED=("domain_direct","direct","domain_staged","staged","global")
FIXED=("domain_fixed_pair","fixed_pair","band","fixed_stump")
ARMS=(*GATED,*FIXED);old.GATED=GATED;old.FIXED=FIXED
CLOCKS,Block=old.CLOCKS,old.Block
state,tag,near,sha,scores,predict,cells,label=old.state,old.tag,old.near,old.sha,old.scores,old.predict,old.cells,old.label
GRID=old.GRID
CERT=np.array([tuple(int(h>=cut) for cut in range(1,24))+tuple(int(day==d) for day in range(3)) for d in range(3) for h in range(24)],dtype="i1")
PAIRS=(("domain_direct","direct"),("domain_staged","staged"),("domain_fixed_pair","fixed_pair"))

def join_inputs(site,folder,source):
    sid,afield=SITES[site]
    labels={}
    for k,fn in (("feedback",source/site/"feedback.csv.gz"),("assessment",source/site/"assessment.csv.gz")):
        with gzip.open(fn,"rt") as f:
            labels[k]={r["timestamp"]:int(r[afield]) if r[afield] else -1 for r in csv.DictReader(f)}
    originals=defaultdict(dict);recs=defaultdict(list);shadows={}
    with gzip.open(folder/"bases.csv.gz","rt") as f:
        ref={(c,t):[(r["timestamp"],float(r["b"])) for r in rr] for (c,t),rr in groupby(csv.DictReader(f),lambda r:(r["clock"],int(r["block"])))}
    with gzip.open(folder/"panels.csv.gz","rt") as f:
        for (c,t),grp in groupby(csv.DictReader(f),lambda r:(r['clock'],int(r['block']))):
            rows=list(grp);stamps=[r['timestamp'] for r in rows]
            pairs=ref.pop((c,t));assert [ts for ts,_ in pairs]==stamps
            b=np.array([float(r['m_bank']) for r in rows]);assert np.array_equal(b,[v for _,v in pairs])
            moments=list(map(datetime.fromisoformat,stamps));h=np.array([s.hour for s in moments]);w=np.array([s.weekday() for s in moments])
            features=np.column_stack((h[:,None]>=np.arange(1,24),w<5,w==5,w==6)).astype("i1")
            assert all(int(r["cell"])==3*s.hour+max(0,s.weekday()-4) for r,s in zip(rows,moments,strict=True))
            ps={k:np.array([float(r['m_'+k]) for r in rows]) for k in ARMS}
            y,z=[np.array([col[u] for u in stamps],dtype="i1") for col in labels.values()]
            held=np.array([hashlib.sha256(f"{KEYS[site]}|{sid}|{u[:10]}".encode()).digest()[0]<64 for u in stamps])
            if t>=24:np.testing.assert_array_equal(y,np.where(held,-1,z))
            assert t not in originals[c]
            originals[c][t]=Block(rows[0]['month'],stamps,b,features,y,z,held,ps)
    with gzip.open(folder/"issues.jsonl.gz","rt") as f:
        for line in f:
            r=json.loads(line);recs[r['clock']].append(r)
    with gzip.open(folder/"confirmations.csv.gz","rt") as f:
        for (c,t,a,o,role),grp in groupby(csv.DictReader(f),lambda r:(r['clock'],int(r['block']),r['arm'],int(r['review_origin']),r['role'])):
            rows=list(grp);key=(c,t,a,o,role);assert key not in shadows
            assert [r['timestamp'] for r in rows]==originals[c][t].stamps
            shadows[key]=np.array([float(r['m']) for r in rows])
    assert not ref
    return originals,recs,shadows


def geometry(axes,domain):
    idx=cells(domain,axes)
    codes=tuple(map(int,np.unique(idx)))
    mapping={};signature=tuple(mapping.setdefault(int(v),len(mapping)) for v in idx)
    return codes,signature


def check_rank(t,arm,clock,blocks,rank,domain=CERT):
    history=rank['history_block_ids'];assert list(history)==list(range(max(0,t-CLOCKS[clock]-3),t-CLOCKS[clock]+1))
    x=np.concatenate([blocks[j].x for j in history]);y=np.concatenate([blocks[j].feedback for j in history]);b=np.concatenate([blocks[j].b for j in history])
    assert rank['history_rows']==len(y) and rank['known_a_count']==int((y>=0).sum())
    costs=rank['candidates'];decorated='comparison' in rank
    eligible=[];distinct=set();distinct_ok=set();counts=Counter();part_ids={};width=x.shape[1]
    for e in costs:
        ax=tuple(e['features']);reach,phys=geometry(ax,domain);arity=len(reach);nominal=2**len(ax)
        measured=np.bincount(cells(x[y>=0],ax),minlength=nominal)
        assert measured.tolist()==list(e['cell_counts'])
        if decorated:
            assert list(reach)==list(e['reachable_cells']) and arity==e['reachable_leaves'] and e['reachable_mask']==sum(1<<i for i in reach)
            if phys in part_ids:assert part_ids[phys]==e['partition_id']
            part_ids[phys]=e['partition_id']
            expected=(arity==nominal if len(ax)<2 else arity==3 if arm=='band' else arity>=3) and min(measured[list(reach)])>=8
        else:expected=min(measured)>=8
        assert bool(expected)==e['eligible']
        counts['raw_'+str(arity)]+=1
        distinct.add(phys)
        if expected:
            eligible.append(e);distinct_ok.add(phys);counts['eligible_'+str(arity)]+=1
            st=state(e['state']);assert st[0]==ax
            if decorated:
                assert all(st[1][i]==5 for i in range(nominal) if i not in reach)
                assert e['nonneutral_leaves']==sum(st[1][i]!=5 for i in reach)
        else:assert e['state'] is None
    assert rank['attempted_candidates']==len(costs) and rank['eligible_candidates']==len(eligible) and rank['ineligible_candidates']==len(costs)-len(eligible)
    if decorated:
        assert len(set(part_ids.values()))==len(part_ids)==rank['distinct_partitions']==len(distinct)
        assert rank['eligible_distinct_partitions']==len(distinct_ok)
    def choose(options):
        return min(options,key=lambda e:(e['objective'],len(geometry(e['features'],domain)[0]) if decorated else 2**len(e['features']),tuple(e['features'])),default=None)
    winner=choose(eligible);win=state(winner['state']) if winner else None
    assert state(rank['challenger_state'])==win
    prior_candidates=[e for e in eligible if len(e['features'])<2 or len(geometry(e['features'],domain)[0])==4]
    base=choose(prior_candidates);prior=state(base['state']) if base else None
    if decorated:
        q=rank['comparison'];assert state(q['four_cell_state'])==prior and state(q['domain_state'])==win
        near(q['four_cell_objective'],base['objective'] if base else None);near(q['domain_objective'],winner['objective'] if winner else None)
    for e in [v for v in (rank['refit'],winner,base,*rank['nested'].values()) if v]:
        st=state(e['state']);ll=scores(y,predict(b,x,st))[0];penalty=float((GRID[list(st[1])]**2).sum()/2)
        near(ll,e['data_loss']);near(penalty,e['penalty']);near(ll+penalty,e['objective'])
    return dict(arm=arm,clock=clock,origin=t,month=blocks[t].month,history=tag(history),history_rows=len(y),known=int((y>=0).sum()),
        incumbent=tag(rank['incumbent_state']),refit=tag(rank['refit_state']),nominee=tag(win),selected=tag(rank['selected_state']),
        nominee_features=label(win) if win else None,nominee_reachable=len(geometry(win[0],domain)[0]) if win else None,
        nominee_nonneutral_leaves=sum(k!=5 for k in win[1]) if win else None,nominee_counts=tag(winner['cell_counts']) if winner else None,
        attempted=len(costs),eligible=len(eligible),unsupported=len(costs)-len(eligible),distinct_physical_partitions=len(distinct),
        eligible_distinct_partitions=len(distinct_ok),raw_three_region=counts['raw_3'],eligible_three_region=counts['eligible_3'],
        raw_four_region=counts['raw_4'],eligible_four_region=counts['eligible_4'],prior_four_winner=tag(prior),
        prior_objective=base['objective'] if base else None,winner_objective=winner['objective'] if winner else None)


def checked_open(t,arm,clock,blocks,meta,warm):
    return check_rank(t,arm,clock,blocks,meta['ranking'])


def oneds(states,block,y):
    return {k:scores(y,predict(block.b,block.x,v))[0] for k,v in states.items()}


def roles(rank,which):
    nominee=state(rank['comparison'][which+'_state']);current=state(rank['incumbent_state'])
    rr={'I':current}
    if rank['refit']:rr['R']=state(rank['refit_state'])
    if nominee:
        rr['T']=nominee
        if len(nominee[0])==2 and not current[0]:
            for i,j in enumerate(nominee[0]):
                e=next((v for v in rank['candidates'] if list(v['features'])==[j] and v['eligible']),None)
                if e:rr['S'+str(i)]=state(e['state'])
    return rr


def displacement(arm,clock,origin,rank,blocks,receipt,domain=CERT):
    a,b=[roles(rank,k) for k in ('four_cell','domain')]
    ta,tb=a.get('T'),b.get('T')
    changed=ta!=tb
    who=dict(arm=arm,clock=clock,origin=origin,month=blocks[origin].month,changes_nominee=changed,
        prior_four_nominee=tag(ta),domain_nominee=tag(tb),prior_features=label(ta) if ta else None,domain_features=label(tb) if tb else None,
        domain_regions=len(geometry(tb[0],domain)[0]) if tb else None,is_new_three_region=bool(tb and len(tb[0])==2 and len(geometry(tb[0],domain)[0])==3),
        different_on_opening_grid=None,entire_grid_max_forecast_difference=None,prior_confirmation_choice=None,domain_confirmation_choice=None,
        changes_role_on_same_history=None,changes_selected_state_on_same_history=None,actually_installed=None)
    if ta and tb:
        u=blocks[origin];left,right=predict(u.b,u.x,ta),predict(u.b,u.x,tb)
        who.update(different_on_opening_grid=int((left!=right).sum()),entire_grid_max_forecast_difference=float(np.max(abs(left-right))))
    if receipt:
        full=receipt['reason']=='four_releases';n=receipt['stages'];who['actually_installed']=receipt['installed'];who['terminal']=receipt['terminal']
        choice={};states={};out={}
        for title,r in (('prior',a),('domain',b)):
            loss=Counter()
            for t in range(origin,origin+n):loss.update(oneds(r,blocks[t],blocks[t].feedback))
            gains=old.gain_values(loss);k,_=old.role_and_veto(gains,full);choice[title]=k
            states[title]=r.get(k,r['I'])
            who[title+'_confirmation_choice']=k
            out.update({title+'_confirmation_gain_'+k:v for k,v in gains.items()})
        who.update(out);who['changes_role_on_same_history']=choice['prior']!=choice['domain'];who['changes_selected_state_on_same_history']=states['prior']!=states['domain']
        actual='domain' if arm.startswith('domain_') else 'prior'
        assert choice[actual]==receipt['decision']
        for k in old.DIFFERENCES:near(receipt['gain_'+k],who[actual+'_confirmation_gain_'+k])
    return who


def read_cost(work,c,a):
    z=work['clocks'][c]['arms'][a];v=z.get('scored',{})
    keys=('openings','history_rows_read','structural_candidates','eligible_candidates','ineligible_candidates','raw_partition_attempts','distinct_partitions',
          'eligible_distinct_partitions','duplicate_eligible_raw_fits','nominal_candidate_cells','reachable_candidate_cells','scored_leaf_offset_options',
          'grouped_loss_row_offsets','candidate_objective_rows','review_loss_slots','distinct_shadow_score_rows','structural_installs','refit_installs',
          'certificate_validation_rows','certificate_validation_values','certificate_packed_bytes')
    return {k:v.get(k) for k in keys}|{k:z.get(k) for k in ('peak_state_array_bytes','peak_group_workspace_bytes','peak_returned_ranking_metadata_bytes','domain_errors','certificate_array_bytes','certificate_lookup_metadata_bytes','catalog_metadata_bytes','peak_state_with_certificate_bytes','peak_catalog_build_workspace_estimate_bytes','peak_validation_workspace_estimate_bytes','catalog_work','diagnostic_work')}


FILES=('review_openings.csv','review_stages.csv','review_decisions.csv','state_service.csv','nominee_displacement.csv','matched_paths.csv')


def run(site,directory,source=SOURCE):
    folder=Path(directory);blocks,records,shadows=join_inputs(site,folder,source)
    work=json.loads((folder/'work.json').read_bytes())
    rows={k:[] for k in FILES};summary={}
    old.openings=checked_open
    for c in CLOCKS:
        summary[c]={};bb=blocks[c];issued={r['block']:r for r in records[c] if r['kind']=='issue'}
        for t,b in bb.items():assert {bytes(row) for row in b.x}.issubset({bytes(row) for row in CERT})
        for a in ARMS:
            tables,info=old.analyze(a,c,bb,records[c],shadows);summary[c][a]=dict(**info,operational=read_cost(work,c,a))
            for n,table in zip(FILES[:4],tables,strict=True):rows[n].extend(dict(site=site,**r) for r in table)
            reviews={r['origin']:r for r in tables[2]}
            if a not in ('domain_direct','domain_staged','domain_fixed_pair','direct','staged','fixed_pair','band'):continue
            for r in tables[0]:
                t=r['origin'];native=issued[t]['arms'][a]['ranking']
                if a in ('direct','staged','fixed_pair'):
                    detached=issued[t]['audit_openings'][a];rank=detached['ranking'];alt=check_rank(t,a,c,bb,rank)
                    assert state(rank['incumbent_state'])==state(native['incumbent_state'])
                    assert state(rank['comparison']['four_cell_state'])==state(native['challenger_state'])
                    assert tuple(rank['history_block_ids'])==tuple(native['history_block_ids'])
                    source='detached_on_original_history';extra=tag(detached['work'])
                else:rank=native;source='within_native_domain_ranking';extra=None
                row=displacement(a,c,t,rank,bb,reviews.get(t))
                rows['nominee_displacement.csv'].append(dict(site=site,source=source,detached_work=extra,**row))
        for ext,base in PAIRS:
            for t in sorted(issued):
                if t<24:continue
                meta=issued[t]['arms'];b=bb[t];r0=meta[base]['ranking'];r1=meta[ext]['ranking']
                f=state(meta[base]['state']);g=state(meta[ext]['state'])
                p=b.original[base];q=b.original[ext];selected=meta[ext]['state'];s0=scores(np.where(b.held,b.assessment,-1),p);s1=scores(np.where(b.held,b.assessment,-1),q)
                rows['matched_paths.csv'].append(dict(site=site,clock=c,original=base,extended=ext,block=t,month=b.month,opening=r0 is not None,
                    same_served_state=f==g,original_state=tag(f),domain_state=tag(g),different_issued_hours=int((p!=q).sum()),
                    different_held_known=int(((p!=q)&b.held&(b.assessment>=0)).sum()),domain_reachable=len(geometry(g[0],CERT)[0]),
                    domain_nonneutral=sum(v!=5 for v in g[1]),same_historical_incumbent=None if r0 is None else state(r0['incumbent_state'])==state(r1['incumbent_state']),
                    same_nominee=None if r0 is None else state(r0['challenger_state'])==state(r1['challenger_state']),held_gain_original_minus_extended=s0[0]-s1[0],
                    held_quiet_gain=s0[1]-s1[1],held_busy_gain=s0[2]-s1[2]))
    assert not shadows
    hashes={}
    def put(k,v):
        p=folder/k
        if p.exists():assert p.read_bytes()==v
        else:
            with p.open('xb') as f:f.write(v)
        return sha(v)
    for k,table in rows.items():
        headers=list(dict.fromkeys(name for row in table for name in row))
        buf=io.StringIO(newline='');w=csv.DictWriter(buf,headers,lineterminator='\n');w.writeheader();w.writerows(table)
        hashes[k]=put(k,buf.getvalue().encode())
    result=dict(site=site,clocks=summary,rows={k:len(v) for k,v in rows.items()},output_sha256=hashes,
        source_sha256={k:sha((folder/k).read_bytes()) for k in ('panels.csv.gz','bases.csv.gz','confirmations.csv.gz','issues.jsonl.gz','work.json')},
        scope='Native original issue-time scores and evidence. Detached alternative nominees use their same original incumbent/history and signed bank sequence; their four-block diagnostic does not generate an alternative deployment.')
    put('mechanism.json',(json.dumps(result,indent=2,allow_nan=False)+'\n').encode())
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--site',choices=SITES,required=True);p.add_argument('--directory',type=Path)
    a=p.parse_args();run(a.site,a.directory or HERE/a.site)
