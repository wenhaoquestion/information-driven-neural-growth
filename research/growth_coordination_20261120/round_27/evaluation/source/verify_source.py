"""Independently check archived editions, every original forecast signature, masks and both schedules."""
import csv
from collections import Counter,defaultdict
from datetime import datetime, timedelta, timezone
import gzip
import hashlib
from itertools import groupby
import json
from pathlib import Path
from zoneinfo import ZoneInfo
import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
LOCK='a6d03c7323b0f6eea31edb6f9e404692b19abc8b78154733d51ba05b5bd6b8c4'
CLOCKS=('delayed','prompt')
ORIGINAL=('domain_direct','direct','domain_staged','staged','domain_fixed_pair','fixed_pair','band','fixed_stump','global','bank','guarded','unguarded','root','immediate','base','pooled','month','rolling')
PROTECTED=('casewise','uniform','subset_common','hourly_common')
COMBO=(*ORIGINAL,*PROTECTED)
STATES=('00','10','01','11')


def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def tape(path):
    with gzip.open(path,'rt',newline='') as f:
        yield from csv.DictReader(f)


def jsons(path):
    with gzip.open(path,'rt') as f:
        yield from map(json.loads,f)


def grouped(path):
    for (clock,block),items in groupby(tape(path),lambda r:(r['clock'],int(r['block']))):
        yield (clock, block),list(items)


def clockgrid(year):
    tz=ZoneInfo('America/Los_Angeles')
    u=datetime(year,1,1,tzinfo=tz).astimezone(timezone.utc)
    end=datetime(year+4,1,1,tzinfo=tz).astimezone(timezone.utc)
    wall=defaultdict(list)
    while u<end:
        local=u.astimezone(tz)
        wall[local.replace(tzinfo=None)].append(local.isoformat())
        u+=timedelta(hours=1)
    return [v[0] for _,v in sorted(wall.items()) if len(v)==1]


def signature(joint, marginal):
    h=hashlib.sha256()
    for values in (joint,marginal):
        h.update(np.ascontiguousarray(values,dtype='>f8').tobytes())
    return h.hexdigest()


def cohort(meta,name):
    archive=meta['originals'];prot=meta['prior_protected_and_assessor'];source=meta['source']
    for edition in meta['raw_editions']:
        assert hashlib.sha256(gzip.decompress((ROOT/edition['raw_archive']).read_bytes())).hexdigest()==edition['decoded_sha256']
    intended=clockgrid(meta['initial_year'])
    first=meta['score_start_year']
    fields=meta['fields']
    with (ROOT/source['day_mask.csv']).open() as f:
        held={}
        for r in csv.DictReader(f):
            d=r['date'];h=hashlib.sha256(f"{meta['date_key']}|{meta['resource']}|{d}".encode()).digest()
            assert d not in held and (h.hex(),h[0],int(h[0]<64))==(r['sha256'],int(r['first_byte']),int(r['A_held_out']))
            held[d]=h[0]<64
    split=[s for s in intended if int(s[:4])>=first]
    assert set(held)=={s[:10] for s in split}
    assert len(split)==meta['intended_hours']['scored']
    released={}
    immutable={}
    source_totals=Counter()
    for stamp,a,f in zip(intended,tape(ROOT/source['assessment.csv.gz']),tape(ROOT/source['feedback.csv.gz']),strict=True):
        assert stamp==a['timestamp']==f['timestamp']
        scored=stamp[:10] in held
        labels=[]
        for j,k in enumerate(fields):
            prefix='AB'[j]
            v=a[k]
            if a[prefix+'_reason']=='accepted':
                assert v==str(int(int(a[prefix+'_count'])>=25))
            else:
                assert v==a[prefix+'_count']==''
            assert f[k]==('' if scored and (j==1 or held[stamp[:10]]) else v)
            labels.append(int(v) if v else -1)
        immutable[stamp]=tuple(labels)
        released[stamp]=[int(f[k]) if f[k] else -1 for k in fields]
        if scored and held[stamp[:10]]:
            source_totals['audit_hours']+=1
            source_totals['missing' if labels[0]==-1 else ('busy' if labels[0] else 'quiet')]+=1
    assert source_totals['audit_hours']==sum(source_totals[k] for k in ('missing','quiet','busy'))
    by_month=[list(items) for _,items in groupby(intended,lambda s:s[:7])]
    oldsig={};relsig={}
    for r in jsons(ROOT/archive['commitments.jsonl.gz']):
        key=(r['clock'],r['block']);d=oldsig if r['kind']=='issue' else relsig
        assert key not in d
        d[key]=r
    boundsig={}
    for r in jsons(ROOT/prot['transform_issues.jsonl.gz']):
        key=(r['clock'],r['block'],r['arm']);assert key not in boundsig
        boundsig[key]=r
    targets=defaultdict(list)
    for r in tape(ROOT/prot['schedules.csv.gz']):
        targets[r['clock'],r['month'],r['arm'],r['design']].append((r['timestamp'],r['direction'],r['tie_sha256'],float(r['objective_p']),int(r['rank'])))
    ties={(r['clock'],r['month'],r['arm'],r['design']):r for r in tape(ROOT/prot['schedule_ties.csv.gz'])}
    totals=Counter()
    reached={c:defaultdict(Counter) for c in CLOCKS}; witness={c:hashlib.sha256() for c in CLOCKS}
    for ordinal,(ng,pg) in enumerate(zip(grouped(ROOT/archive['panels.csv.gz']),grouped(ROOT/prot['transformed.csv.gz']),strict=True)):
        ix,nrows=ng;jx,prows=pg;c,b=ix
        assert ix==jx==(CLOCKS[ordinal//48],ordinal%48)
        stamps=by_month[b]
        assert [r['timestamp'] for r in nrows]==stamps==[r['timestamp'] for r in prows]
        manifest=oldsig.pop(ix);rel=relsig.pop(ix)
        fb=np.asarray([released[t] for t in stamps],dtype='i1')
        assert hashlib.sha256(fb.tobytes()).hexdigest()==rel['feedback_sha256'] and len(stamps)==manifest['rows']
        assert set(manifest['sha256'])==set(ORIGINAL)
        arrays={}
        for group,arms in ((nrows,ORIGINAL),(prows,PROTECTED)):
            keys=[key for arm in arms for key in (*('p_'+arm+'_'+s for s in STATES),'m_'+arm)]
            values=np.asarray([[r[k] for k in keys] for r in group],dtype=float).reshape(len(stamps),len(arms),5)
            for j,arm in enumerate(arms):
                mat=values[:,j]
                expected=manifest['sha256'][arm] if arm in ORIGINAL else boundsig.pop((c,b,arm))['sha256']
                assert signature(mat[:,:4],mat[:,4])==expected,(name,c,b,arm)
                arrays[arm]=mat;totals['forecast_signatures']+=1
        if b<24:continue
        m=stamps[0][:7]
        keys=[[hashlib.sha256(f'BGT-R15-allocation-v1|{t}|{field}'.encode()).hexdigest() for field in fields] for t in stamps]
        diff=arrays['bank'][:,4]!=arrays['domain_direct'][:,4]
        for t,changed in zip(stamps,diff,strict=True):
            if changed and held[t[:10]]:
                y=immutable[t][0];reached[c][m]['missing' if y<0 else ('busy' if y else 'quiet')]+=1
                if y<0:witness[c].update((t+'\n').encode())
        for arm,mat in arrays.items():
            for design in ('a','exclusive'):
                key=(c,m,arm,design)
                budget=len(stamps)//10
                cand=[]
                for i,t in enumerate(stamps):
                    f=0
                    if design=='exclusive':
                        if mat[i,2]>mat[i,1] or (mat[i,2]==mat[i,1] and (keys[i][1],fields[1])<(keys[i][0],fields[0])):f=1
                    cost=mat[i,4] if design=='a' else mat[i,1+f]
                    cand.append((-cost,keys[i][f],t,fields[f]))
                cand.sort()
                top=[(t,field,h,-q,n) for n,(q,h,t,field) in enumerate(cand[:budget],start=1)]
                assert top==targets.pop(key),(name,key)
                rec=ties.pop(key);assert int(rec['budget'])==budget and int(rec['ranked_hours'])==len(stamps)
                totals['schedule_sets_verified']+=1;totals['schedule_assignments_verified']+=budget
    assert not oldsig and not relsig and not boundsig and not targets and not ties
    assert totals['forecast_signatures']==96*len(COMBO)
    if name=='broadway_2019':
        for c in CLOCKS:
            assert {m:g['missing'] for m,g in reached[c].items() if g['missing']}=={'2020-09':96,'2020-10':144,'2020-11':215}
            assert reached[c]['2020-12']==Counter(quiet=96)
        assert witness['delayed'].hexdigest()==witness['prompt'].hexdigest()
    return dict(verified=True,intended_warm=meta['intended_hours']['warm'],intended_scored=len(split),
                audit_dates=sum(held.values()),source_counts=source_totals,clocks=CLOCKS,**totals,
                reached_audit_raw_q_unequal_g_by_month=reached,
                missing_reached_stamps_sha256={c:w.hexdigest() for c,w in witness.items()})


def verify():
    lock=HERE/'source_lock.json'
    assert sha(lock)==LOCK
    contract=json.loads(lock.read_bytes())
    for ref,digest in contract['sha256'].items():
        assert sha(ROOT/ref)==digest,ref
    return dict(source_lock_sha256=LOCK,project_file_digests_verified=len(contract['sha256']),
                check='Original field archives, physical hours, source labels and releases, 18 native plus 4 protected signatures, two original monthly top-budget schedules, prior raw-growth missing support. No R27 outputs.',
                cohorts={name:cohort(meta,name) for name,meta in contract['cohorts'].items()})


if __name__=='__main__':
    data=(json.dumps(verify(),indent=2,sort_keys=True)+'\n').encode()
    out=HERE/'verification.json'
    if out.exists():assert out.read_bytes()==data
    else:
        with out.open('xb') as f:f.write(data)
    print(sha(out),flush=True)
