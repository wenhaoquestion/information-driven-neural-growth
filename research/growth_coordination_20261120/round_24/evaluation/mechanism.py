"""Read the original residual panels and first-release receipts, price frozen review roles and trace service."""
import argparse
from collections import Counter,defaultdict
import csv
from dataclasses import dataclass
import gzip
import hashlib
import io
from itertools import groupby
import json
import math
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
SOURCE=HERE/"source"
OLD=HERE.parents[1]/"round_23/evaluation/source"
SITES={"fremont":("65db-xm6k","fremont_bridge_sb"),"thomas":("t8i6-tipf","pedestrian_northbound")}
CLOCKS={"delayed":2,"prompt":1};GATED=("direct","global","staged");FIXED=("fixed_stump","fixed_pair")
ARMS=(*GATED,*FIXED)
GRID=np.array([-1.5,-1.,-.5,-.25,-.125,0.,.125,.25,.5,1.,1.5])
ZERO=((),(5,))
NAMES=tuple(f"hour>={i}" for i in range(1,24))+("weekday","Saturday","Sunday")
THRESHOLDS={"ti":math.log(20),"tr":math.log(10),"ts0":math.log(10),"ts1":math.log(10),"ri":math.log(20)}
DIFFERENCES={"ti":("I","T"),"tr":("R","T"),"ts0":("S0","T"),"ts1":("S1","T"),"ri":("I","R")}
sha=lambda data:hashlib.sha256(data).hexdigest()
tag=lambda x:json.dumps(x,separators=(",",":")) if x is not None else None


def state(x):
    if x is None:return None
    j,k=map(tuple,x)
    assert j==tuple(sorted(set(j))) and len(j)<=2 and len(k)==2**len(j) and all(0<=i<len(GRID) for i in k)
    return j,k


def cells(x,axes):
    ix=np.zeros(len(x),dtype=np.int8)
    for j in axes:ix=2*ix+x[:,j]
    return ix


def predict(b,x,v):
    j,offset=v;d=GRID[np.array(offset)[cells(x,j)]]
    return np.where(d==0,b,b/(b+(1.-b)*np.exp(-d)))


def label(v):return ",".join(NAMES[x] for x in v[0]) if v[0] else "global"


def near(x,y):
    if x is None or y is None:assert x is y
    else:assert abs(x-y)<2e-8,(x,y)


def scores(y,p):
    quiet=float(-np.log1p(-p[y==0]).sum())
    busy=float(-np.log(p[y==1]).sum())
    return quiet+busy,quiet,busy


def gain_values(losses):
    return {k:losses[l]-losses[r] if l in losses and r in losses else None for k,(l,r) in DIFFERENCES.items()}


def count_fields(y):
    return dict(known_a_count=int((y>=0).sum()),a_zero_count=int((y==0).sum()),a_one_count=int((y==1).sum()))


def role_and_veto(g,complete):
    if not complete:return "censored",[]
    failed=[k for k in ("ti","tr","ts0","ts1") if g[k] is not None and g[k]<THRESHOLDS[k]]
    if g["ti"] is not None and not failed:return "T",failed
    return ("R" if g["ri"]>=THRESHOLDS["ri"] else "I"),failed


@dataclass
class Block:
    month:str
    stamps:list
    b:np.ndarray
    x:np.ndarray
    feedback:np.ndarray
    assessment:np.ndarray
    held:np.ndarray
    original:dict


def join_inputs(site,folder,source):
    sid,afield=SITES[site]
    labels={}
    for k,fn in (("feedback",source/site/"feedback.csv.gz"),("assessment",OLD/site/"assessment.csv.gz")):
        with gzip.open(fn,"rt") as f:
            labels[k]={r["timestamp"]:int(r[afield]) if r[afield] else -1 for r in csv.DictReader(f)}
    originals=defaultdict(dict);recs=defaultdict(list);shadows={}
    arrays={c:dict(np.load(source/site/(c+".npz"),allow_pickle=False)) for c in CLOCKS}
    with gzip.open(folder/"panels.csv.gz","rt") as f:
        for (c,t),grp in groupby(csv.DictReader(f),lambda r:(r['clock'],int(r['block']))):
            rows=list(grp);stamps=[r['timestamp'] for r in rows]
            a=arrays[c];beg,end=a['start'][t:t+2];s=slice(beg,end)
            assert list(a['timestamp'][s].astype(str))==stamps
            b=np.array([float(r['m_bank']) for r in rows]);assert np.array_equal(b,a['b'][s])
            ps={k:np.array([float(r['m_'+k]) for r in rows]) for k in ARMS}
            y,z=[np.array([col[u] for u in stamps],dtype="i1") for col in labels.values()]
            held=np.array([hashlib.sha256(f"R23-A|{sid}|{u[:10]}".encode()).digest()[0]<64 for u in stamps])
            if t>=24:np.testing.assert_array_equal(y,np.where(held,-1,z))
            assert t not in originals[c]
            originals[c][t]=Block(rows[0]['month'],stamps,b,a['x'][s],y,z,held,ps)
    with gzip.open(folder/"issues.jsonl.gz","rt") as f:
        for line in f:
            r=json.loads(line);recs[r['clock']].append(r)
    with gzip.open(folder/"confirmations.csv.gz","rt") as f:
        for (c,t,a,o,role),grp in groupby(csv.DictReader(f),lambda r:(r['clock'],int(r['block']),r['arm'],int(r['review_origin']),r['role'])):
            rows=list(grp);key=(c,t,a,o,role);assert key not in shadows
            assert [r['timestamp'] for r in rows]==originals[c][t].stamps
            shadows[key]=np.array([float(r['m']) for r in rows])
    return originals,recs,shadows


def openings(t,arm,clock,blocks,meta,warm):
    rank=meta["ranking"];hist=rank["history_block_ids"];delay=CLOCKS[clock]
    assert list(hist)==list(range(max(0,t-delay-3),t-delay+1))
    y=np.concatenate([blocks[u].feedback for u in hist]);x=np.concatenate([blocks[u].x for u in hist]);b=np.concatenate([blocks[u].b for u in hist])
    costs=rank["candidates"]
    assert all(int(rank[k])==v for k,v in count_fields(y).items())
    assert len(y)==rank["history_rows"] and len(costs)==rank["attempted_candidates"]
    supported=[];hist_counts={}
    for i,entry in enumerate([*costs,*([rank['refit']] if rank['refit'] else []),*rank['nested'].values()]):
        axes=tuple(entry["features"])
        if axes not in hist_counts:
            hist_counts[axes]=np.bincount(cells(x[y>=0],axes),minlength=2**len(axes)).tolist()
        counts=hist_counts[axes];assert counts==list(entry["cell_counts"])
        if i<len(costs):
            assert bool(min(counts)>=8)==bool(entry["eligible"])
            if entry["eligible"]:supported.append(entry)
    assert (len(supported),len(costs)-len(supported))==(rank["eligible_candidates"],rank["ineligible_candidates"])
    selected=min(supported,key=lambda e:(e["objective"],len(e["features"]),tuple(e["features"])),default=None)
    assert state(selected["state"] if selected else None)==state(rank["challenger_state"])
    roles=meta['role_states'];assert state(roles["I"])==state(meta["state"])
    receipt=dict(arm=arm,clock=clock,origin=t,month=blocks[t].month,history=tag(hist),history_rows=len(y),**count_fields(y),
            attempted=len(costs),eligible=len(supported),unsupported=len(costs)-len(supported),
            eligible_stumps=sum(len(e["features"])==1 for e in supported),eligible_pairs=sum(len(e["features"])==2 for e in supported),
            historical_incumbent=tag(rank["incumbent_state"]),historical_refit=tag(rank["refit_state"]),nominee=tag(rank["challenger_state"]),
            selected=tag(rank["selected_state"]),selected_feature_names=label(state(rank["selected_state"])),
            nominee_feature_names=label(state(selected["state"])) if selected else None,nominee_support=tag(selected["cell_counts"]) if selected else None,
            nominee_objective=selected["objective"] if selected else None,refit_objective=rank['refit']['objective'] if rank['refit'] else None)
    for entry in [*([rank['refit']] if rank['refit'] else []),*rank['nested'].values(),*([selected] if selected else [])]:
        v=state(entry["state"])
        p=predict(b,x,v);ll=scores(y,p)[0];penalty=float((GRID[list(v[1])]**2).sum()/2)
        near(ll,entry["data_loss"]);near(penalty,entry["penalty"]);near(ll+penalty,entry["objective"])
    return receipt


def analyze(arm,c,blocks,records,shadows,warm=24):
    issues={r['block']:r['arms'][arm] for r in records if r['kind']=='issue'}
    releases={r['block']:(r['terminal'],r['arms'][arm]) for r in records if r['kind']=='release'}
    ids=list(range(warm,len(blocks)));hi=len(blocks);delay=CLOCKS[c]
    open_ids=set(range(warm,hi,3+delay)); open_rows=[];stage_rows=[];review_rows=[];runs=[]
    active={};verified_states={};changes={}
    for t,pan in issues.items():
        b=blocks[t];v=state(pan['state']);verified_states[t]=v
        p=predict(b.b,b.x,v);np.testing.assert_allclose(p,b.original[arm],rtol=0,atol=3e-15)
        zero=GRID[np.array(v[1])[cells(b.x,v[0])]]==0
        assert np.array_equal(b.b[zero],b.original[arm][zero])
        if t<warm:assert v==ZERO
        terminal,rel=releases[t];assert terminal==(t+delay>=hi)
        cnt=count_fields(b.feedback);assert all(rel[k]==n for k,n in cnt.items())
        assert rel['feedback_sha256']==sha(np.asarray(b.feedback,dtype='i1').tobytes())
        near(scores(b.feedback,b.original[arm])[0],rel['served_scores']['a_loss'])
        if t in open_ids:
            assert pan['ranking'] is not None
            info=openings(t,arm,c,blocks,pan,warm);open_rows.append(info)
            if arm in FIXED:
                prev=state(pan['ranking']['incumbent_state'])
                assert prev==(verified_states[t-1] if t else ZERO)
                if prev!=v:changes[t]=(prev,v,t,"immediate")
        else:assert pan['ranking'] is None
        if pan['shadow_index'] is None:assert rel['progress'] is None;continue
        org=pan["review_origin"];role_states={k:state(v) for k,v in pan['role_states'].items()}
        assert org in open_ids and arm in GATED and pan['shadow_index']==1+t-org <=4
        r=active.setdefault(org,dict(states=role_states,loss=Counter(),counts=Counter(),stages=[]));assert r['states']==role_states
        progress=rel['progress'];assert (progress['origin'],progress['block_id'],progress['shadow_index'])==(org,t,pan['shadow_index'])
        loss={};held={}
        for role,st in role_states.items():
            signed=shadows.pop((c,t,arm,org,role))
            np.testing.assert_allclose(signed,predict(b.b,b.x,st),rtol=0,atol=3e-15)
            if role=="I":np.testing.assert_array_equal(signed,b.original[arm])
            loss[role]=scores(b.feedback,signed)[0];held[role]=scores(np.where(b.held,b.assessment,-1),signed)[0]
            near(loss[role],progress['role_losses'][role]);r['loss'][role]+=loss[role]
            near(r['loss'][role],progress['cumulative_role_losses'][role])
        r['counts'].update(cnt);r['stages'].append(t)
        assert progress['panels_used']==len(r['stages']) and progress['terminal']==terminal
        for nk,pkey in [('known_a_count','cumulative_known_a'),('a_zero_count','cumulative_a_zero'),('a_one_count','cumulative_a_one')]:assert progress[pkey]==r['counts'][nk]
        sums=gain_values(r['loss']);g=gain_values(loss);hg=gain_values(held)
        for k in DIFFERENCES:near(g[k],progress['gains'][k]);near(sums[k],progress['cumulative_gains'][k])
        stage_rows.append(dict(arm=arm,clock=c,origin=org,block=t,month=b.month,stage=pan['shadow_index'],terminal=terminal,**cnt,held_known=int((b.held&(b.assessment>=0)).sum()),
                               **{'gain_'+k:v for k,v in g.items()},**{'held_gain_'+k:v for k,v in hg.items()},**{'cumulative_'+k:v for k,v in sums.items()}))
        rev=rel['review']
        if rev is None:continue
        full=len(r['stages'])==4;role,fail=role_and_veto(sums,full)
        assert rel['block_id']==t and rev['origin']==org and t==rev['block_id'] and rev['terminal']==terminal
        assert list(rev['issued_issue_ids'])==r['stages'] and len(r['stages'])==rev['panels_used']
        assert (rev['reason'],rev['decision_role'])==("four_releases" if full else "terminal_censored",role)
        for k in DIFFERENCES:near(sums[k],rev['gains'][k])
        for k in r['loss']:near(r['loss'][k],rev['role_losses'][k])
        if full:assert list(rev['vetoes'])==fail
        eff=rev['effective_issue_id'];installed=rev['installed']
        if installed:
            assert not terminal and eff==t+delay and rev['installed_role']==role and role in ('R','T')
            changes[eff]=(role_states['I'],role_states[role],org,role)
        else:assert eff is None
        assert state(rev['post_state'])==(role_states[role] if installed else role_states['I'])
        assert rev['qualified']==(role in ('T','R'))
        review_rows.append(dict(arm=arm,clock=c,origin=org,origin_month=blocks[org].month,last_review_stage=t,last_stage_month=b.month,
                        close_before_issue=None if terminal else t+delay,terminal=terminal,stages=len(r['stages']),reason=rev['reason'],decision=role,installed=installed,
                        installed_issue=eff,selected_features=label(role_states[role]) if role in role_states else None,
                        old_state=tag(role_states['I']),refit_state=tag(role_states['R']),nominee_state=tag(role_states.get('T')),component0_state=tag(role_states.get('S0')),component1_state=tag(role_states.get('S1')),
                        known=r['counts']['known_a_count'],quiet=r['counts']['a_zero_count'],busy=r['counts']['a_one_count'],vetoes=tag(fail) if full else None,
                        **{'gain_'+k:v for k,v in sums.items()},**{'clears_'+k:(None if v is None or not full else v>=THRESHOLDS[k]) for k,v in sums.items()}))
        del active[org]
    assert not active
    for t in ids:
        old=verified_states[t-1] if t>0 else ZERO
        if old!=verified_states[t]:assert t in changes
        if t in changes:assert changes[t][:2]==(old,verified_states[t])
    starts=sorted({warm,*changes}); telescoped=Counter()
    for index,t in enumerate(starts):
        end=starts[index+1] if index+1<len(starts) else hi
        old,new,o,why=changes.get(t,(ZERO,verified_states[t],None,"initial_zero"))
        z=dict(arm=arm,clock=c,origin=o,source=why,first_issue=t,first_month=blocks[t].month,last_issue=end-1,last_month=blocks[end-1].month,
               service_months=end-t,from_state=tag(old),served_state=tag(new),feature_names=label(new))
        for scope,terms in (('first',[t]),('service',range(t,end)),('suffix',range(t,hi))):
            for sample in ('released','held','all'):
                total=Counter()
                for u in terms:
                    b=blocks[u];y=b.feedback if sample=='released' else np.where(b.held,b.assessment,-1) if sample=='held' else b.assessment
                    before=scores(y,predict(b.b,b.x,old));after=scores(y,predict(b.b,b.x,new))
                    total.update(n=int((y>=0).sum()),gain=before[0]-after[0],quiet=before[1]-after[1],busy=before[2]-after[2])
                for k,v in total.items():z[scope+'_'+sample+'_'+k]=v
                if scope=='suffix':telescoped[sample]+=total['gain']
        runs.append(z)
    for sample in ('released','held','all'):
        expected=[]
        for u in ids:
            b=blocks[u];y=b.feedback if sample=='released' else np.where(b.held,b.assessment,-1) if sample=='held' else b.assessment
            expected.append(scores(y,b.b)[0]-scores(y,b.original[arm])[0])
        near(telescoped[sample],math.fsum(expected))
    for row in review_rows:
        actual=next((v for v in runs if row['installed'] and v['first_issue']==row['installed_issue']),None)
        row['service_months']=actual['service_months'] if actual else 0
        for s in ('released','held','all'):
            row['first_'+s+'_n']=actual['first_'+s+'_n'] if actual else 0
            row['first_'+s+'_gain']=actual['first_'+s+'_gain'] if actual else None
    return (open_rows,stage_rows,review_rows,runs),dict(verified_openings=len(open_rows),fresh_stages=len(stage_rows),closures=len(review_rows),
        issued_months=len(ids),effective_edits=len(changes),terminal_closures=sum(r['terminal'] for r in review_rows),
        service_topologies=dict(Counter(len(verified_states[t][0]) for t in ids)),native_vs_bank_gain=dict(telescoped))


FILES=('review_openings.csv','review_stages.csv','review_decisions.csv','state_service.csv')


def run(site,directory,source=SOURCE):
    d=Path(directory);blocks,records,shadows=join_inputs(site,d,source)
    info={};rows={n:[] for n in FILES}
    for c in CLOCKS:
        info[c]={}
        for a in ARMS:
            tables,info[c][a]=analyze(a,c,blocks[c],records[c],shadows)
            for n,v in zip(FILES,tables,strict=True):rows[n].extend(dict(site=site,**z) for z in v)
    assert not shadows
    outputs={}
    def save(n,data):
        p=d/n
        if p.exists():assert p.read_bytes()==data
        else:
            with p.open('xb') as f:f.write(data)
        return sha(data)
    for n,items in rows.items():
        f=io.StringIO(newline='');w=csv.DictWriter(f,items[0],lineterminator='\n');w.writeheader();w.writerows(items)
        outputs[n]=save(n,f.getvalue().encode())
    result=dict(site=site,clocks=info,rows={k:len(v) for k,v in rows.items()},output_sha256=outputs,
          evidence_sha256={k:sha((d/k).read_bytes()) for k in ('panels.csv.gz','issues.jsonl.gz','confirmations.csv.gz','work.json')},
          scope='Original unpenalized first-release gains decide. Held/all service comparisons use the original bank at each future issue and fixed old vs selected offsets. Each inserted edit has a common-suffix diagnostic, including zero after terminal.')
    save('mechanism.json',(json.dumps(result,indent=2,allow_nan=False)+'\n').encode())
    return result


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__);cli.add_argument('--site',choices=SITES,required=True);cli.add_argument('--directory',type=Path)
    a=cli.parse_args();run(a.site,a.directory or HERE/a.site)
