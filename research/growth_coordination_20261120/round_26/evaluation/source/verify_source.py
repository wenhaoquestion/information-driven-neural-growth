"""Independently reconstruct both editions with a UTC clock and original decimal tokens."""
import csv
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
import gzip
import hashlib
import io
from itertools import groupby
import json
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
OUT = HERE/'broadway'
TZ = ZoneInfo('America/Los_Angeles')
HOUR = timedelta(hours=1)
FIELDS = ('date','broadway_cycle_track_north_of_e_union_st_total','nb','sb')


def dfile(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def data(path):
    return json.loads(path.read_bytes())


def raw_rows(receipt,start,stop):
    path=ROOT/receipt['archive']
    raw=gzip.decompress(path.read_bytes())
    assert dfile(path)==receipt['gzip_sha256'] and hashlib.sha256(raw).hexdigest()==receipt['raw_response_sha256']
    assert (path.stat().st_size,len(raw))==(receipt['gzip_bytes'],receipt['raw_response_bytes'])
    if receipt['status']!='available':
        return None,{},[]
    stream=csv.DictReader(io.StringIO(raw.decode('utf-8-sig'),newline=''))
    assert tuple(stream.fieldnames)==FIELDS
    groups=defaultdict(list)
    unique_times=set()
    ordered=[]
    for r in stream:
        assert set(r)==set(FIELDS)
        stamp=r['date']
        dt=datetime.fromisoformat(stamp)
        assert start<=dt.year<stop and dt.tzinfo is None
        off=bool(dt.minute or dt.second or any(c!='0' for c in stamp.partition('.')[2]))
        groups[dt.date(),dt.hour].append((off,tuple(r[k] for k in FIELDS[1:])))
        ordered.append(dt)
        unique_times.add(stamp)
    assert len(ordered)==receipt['source_records']<100000
    assert sorted(ordered)==ordered
    mixed={hour for hour,rg in groups.items() if any(off for off,counts in rg)}
    good=[[counts for _,counts in rg] for hour,rg in groups.items() if hour not in mixed]
    transport=dict(raw_records=len(ordered),distinct_timestamp_tokens=len(unique_times),distinct_wall_hours=len(groups),
          unsupported_wall_hours=len(mixed),native_repeated_wall_hours=sum(len(g)>1 for g in good),
          exact_duplicate_native_rows=sum(len(g)-len(set(g)) for g in good),conflicting_native_wall_hours=sum(len(set(g))>1 for g in good))
    return groups,transport,[ordered[0].isoformat(),ordered[-1].isoformat()] if ordered else []


def numeric(token):
    try:
        q=Decimal(token)
        if q.is_finite() and q>=0 and q==q.to_integral_value():
            return int(q)
    except (InvalidOperation,ValueError):
        pass
    return None


def resolve(native, k):
    if native is None:
        return [None,None],['source_unavailable']*2,None
    group=native.get(k,[])
    if not group:
        return [None,None],['absent']*2,None
    if any(off for off,values in group):
        return [None,None],['unsupported_resolution']*2,None
    unique={values for _,values in group}
    if len(unique)!=1:
        return [None,None],['conflict']*2,None
    total,n,s=map(numeric,unique.pop())
    complete=all(v is not None for v in (total,n,s))
    if complete and total!=n+s:
        return [None,None],['combined_mismatch']*2,'complete_mismatch'
    return [n,s],['accepted' if v is not None else 'invalid_channel' for v in (n,s)],'complete_agree' if complete else 'incomplete_numeric'


def check():
    reg=data(HERE/'source_lock.json')
    for k,h in reg['sha256'].items():
        assert dfile(ROOT/k)==h,k
    transfer=data(HERE/'transfers.json')
    for site,manifest in transfer.items():
        for category in ('source','model_and_evaluation'):
            for name,entry in manifest[category].items():
                assert dfile(ROOT/entry['path'])==entry['sha256']
        assert hashlib.sha256(gzip.decompress((ROOT/manifest['raw_archive']['path']).read_bytes())).hexdigest()==manifest['decoded_sha256']
    warmrec=data(ROOT/transfer['broadway']['source']['source_receipt.json']['path'])
    receipt=data(OUT/'source_receipt.json')
    assert receipt['evaluation_protocol_lock_sha256']==dfile(HERE.parent/'protocol_lock.json')
    assert receipt['source_lock_sha256']==dfile(HERE/'source_lock.json')
    assert receipt['query_url']==reg['fallback_uri' if receipt['fallback_used'] else 'primary_uri']
    for path in sorted(OUT.glob('attempt_*.json')):
        att=data(path)
        assert dfile(ROOT/att['headers'])==att['response_header_sha256']
        assert dfile(ROOT/att['archive'])==att['gzip_sha256']
        assert hashlib.sha256(gzip.decompress((ROOT/att['archive']).read_bytes())).hexdigest()==att['raw_response_sha256']
    if receipt['status']=='available':
        assert 200<=receipt['response_http']<300 and b'text/csv' in (ROOT/receipt['headers']).read_bytes().lower()
    old,wt,_=raw_rows(warmrec,2015,2019)
    target,tt,span=raw_rows(receipt,2019,2021)
    cov=json.loads(gzip.decompress((OUT/'coverage.json.gz').read_bytes()))
    assert cov['transport_target']==tt and cov['transport_original_warm_edition']==wt
    by_wall=defaultdict(list)
    u=datetime(2017,1,1,tzinfo=TZ).astimezone(timezone.utc)
    stop=datetime(2021,1,1,tzinfo=TZ).astimezone(timezone.utc)
    while u<stop:
        local=u.astimezone(TZ)
        by_wall[local.date(),local.hour].append((u,local))
        u+=HOUR
    intended=sorted((items[0][0],items[0][1],k) for k,items in by_wall.items() if len(items)==1)
    assert len(intended)==35056 and sum(len(items)==2 for items in by_wall.values())==4
    assert (stop-intended[0][0])//HOUR==35064 and 35064-len(by_wall)==4
    with gzip.open(ROOT/transfer['broadway']['source']['assessment.csv.gz']['path'],'rt') as f:
        old_assessment={r['timestamp']:r for r in csv.DictReader(f) if r['timestamp'][:4] in ('2017','2018')}
    with (OUT/'day_mask.csv').open() as f:
        masks={}
        for r in csv.DictReader(f):
            date=r['date']
            assert date not in masks
            digest=hashlib.sha256(('R26-A|j4vh-b42a|'+date).encode()).digest()
            masks[date]=digest[0]<64
            assert (r['sha256'],r['first_byte'],r['A_held_out'])==(digest.hex(),str(digest[0]),str(int(masks[date])))
    assert len(masks)==cov['target_days']==731 and sum(masks.values())==cov['audit_days']
    detailed={name:defaultdict(Counter) for name in ('days','months','years','phases')}
    runs=defaultdict(list)
    valid_bounds=defaultdict(list)
    with gzip.open(OUT/'assessment.csv.gz','rt') as left,gzip.open(OUT/'feedback.csv.gz','rt') as right:
        a=csv.DictReader(left);f=csv.DictReader(right)
        assert a.fieldnames==['timestamp','nb','sb','A_reason','B_reason','A_count','B_count']
        assert f.fieldnames==['timestamp','nb','sb']
        for (utc,wall,k),assessment,feedback in zip(intended,a,f,strict=True):
            t=wall.isoformat();date=t[:10];warm=wall.year<2019
            phase='warm' if warm else 'target'
            assert assessment['timestamp']==feedback['timestamp']==t and (date in masks)==(not warm)
            if warm:assert old_assessment.pop(t)==assessment
            counts,reasons,check_type=resolve(old if warm else target,k)
            labels=[None if n is None else int(n>=25) for n in counts]
            held=masks.get(date,False);stats=Counter(intended=1,audit_hours=int(held))
            known=[v is not None for v in labels]
            stats[{(True,True):'both_valid',(False,False):'both_missing',(True,False):'A_only',(False,True):'B_only'}[tuple(known)]]+=1
            if check_type:stats[check_type]+=1
            if held:
                stats['audit_valid']+=known[0]
                stats['audit_busy' if labels[0]==1 else ('audit_quiet' if known[0] else 'audit_missing')]+=1
            for side,key,val,y,reason in zip(('A','B'),('nb','sb'),counts,labels,reasons,strict=True):
                vis=y is not None and (warm or (side=='A' and not held))
                assert assessment[key]==('' if y is None else str(y)) and assessment[side+'_reason']==reason
                assert assessment[side+'_count']==('' if val is None else str(val)) and feedback[key]==(str(y) if vis else '')
                if y is None:
                    stats[side+'_missing']+=1;stats[side+'_reason_'+reason]+=1
                else:
                    stats[side+'_valid']+=1;stats[side+('_busy' if y else '_quiet')]+=1
                    stats[side+'_zero']+=val==0;stats[side+'_exposed']+=vis
                    stats[side+'_exposed_busy']+=vis and y==1;stats[side+'_withheld_valid']+=not vis
                    if not warm:valid_bounds[key].append(t)
                if val is None or val==0:
                    runs[phase,key,'missing' if val is None else 'observed_zero'].append((utc,t))
            for g,id in (('phases',phase),('years',t[:4]),('months',t[:7]),('days',date)):
                detailed[g][id].update(stats)
    assert not old_assessment
    for g,period in detailed.items():
        assert set(period)==set(cov['periods'][g])
        for id,v in period.items():assert v==Counter(cov['periods'][g][id]),(g,id)
    run_rows=[]
    for key,items in runs.items():
        for _,sequence in groupby(enumerate(items),lambda pair:pair[1][0]-pair[0]*HOUR):
            sequence=list(sequence)
            run_rows.append((*key,sequence[0][1][1],sequence[-1][1][1],len(sequence)))
    with gzip.open(OUT/'direction_runs.csv.gz','rt') as f:
        actual=[(r['phase'],r['field'],r['status'],r['start'],r['end'],int(r['hours'])) for r in csv.DictReader(f)]
    assert sorted(run_rows)==sorted(actual)
    return dict(verified=True,project_input_pins=len(reg['sha256']),source_lock_sha256=dfile(HERE/'source_lock.json'),
               joint_protocol_sha256=dfile(HERE.parent/'protocol_lock.json'),intended_hours=len(intended),native_directions_checked=2*len(intended),
               warm_rows_equal_frozen_assessment=17516,calendar_dates=len(detailed['days']),calendar_months=len(detailed['months']),
               verified_target_date_hashes=len(masks),verified_zero_and_missing_runs=len(run_rows),source_edition_target_time_span=span,
               valid_target_time_spans={k:[v[0],v[-1]] for k,v in valid_bounds.items()},target_transport=tt,source_http=receipt['response_http'],
               raw_target_sha256=receipt['raw_response_sha256'],raw_warm_sha256=warmrec['raw_response_sha256'],
               tape_sha256={n:dfile(OUT/n) for n in ('assessment.csv.gz','feedback.csv.gz','day_mask.csv','direction_runs.csv.gz','coverage.json.gz','source_receipt.json')},
               transfer_manifest_sha256=dfile(HERE/'transfers.json'))


if __name__=='__main__':
    result=(json.dumps(check(),indent=2,sort_keys=True)+'\n').encode()
    out=HERE/'source_verification.json'
    if out.exists():assert out.read_bytes()==result
    else:
        with out.open('xb') as f:f.write(result)
    print(dfile(out))
