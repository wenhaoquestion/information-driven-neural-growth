"""Verify the first stopping release for originally nominated Thomas St H=8 insertions."""
from collections import Counter
import csv
from datetime import datetime
import gzip
import hashlib
from itertools import groupby
import json
import math
from pathlib import Path

from first_crossing import reachable

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / 'evaluation'
ARMS = ('fit8','coarse8')
CLOCKS = {'delayed':2,'prompt':1}
H = 8
BARRIER = math.log(10)


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def signed_product(entry, stamp, direction):
    if not entry:
        return 0
    hour, day = stamp.hour, max(0,stamp.weekday()-4)
    indicators = [hour>=h for h in range(1,24)] + [day==d for d in range(3)] + [direction=='northbound']
    return math.prod(1 if indicators[j] else -1 for j in entry)


def main():
    seal = json.loads((DATA/'execution_receipt.json').read_bytes())
    assert seal['identical_passes']==3
    files = {n:sha(DATA/n) for n in ('panels.csv.gz','issues.jsonl.gz','domain.json')}
    for f,v in files.items(): assert v == seal['sha256'][f]
    for n in ('implementation_lock','protocol_lock'):
        files[n+'.json'] = sha(DATA/(n+'.json'))
        assert files[n+'.json'] == seal[n+'_sha256']
    files['execution_receipt.json'] = sha(DATA/'execution_receipt.json')
    domain = json.loads((DATA/'domain.json').read_bytes())
    issues, evidence, final, reviews = {}, {}, {}, {}
    with gzip.open(DATA/'issues.jsonl.gz','rt') as stream:
        for line in stream:
            event = json.loads(line)
            c,t = event['clock'],event['block']
            if event['kind']=='issue' and t>=24:
                issues[c,t] = event
                for arm in ARMS:
                    state = event['arms'][arm]
                    if state['nominee_id'] and state['incumbent_id']==0:
                        key = c,arm,t
                        assert state['incumbent_coef']==0 and state['nominee_coef']!=0
                        assert state['review_origin']==t and state['shadow_index']==1
                        reviews[key] = state
            for arm in ARMS:
                release = event['release'][arm]
                if not release: continue
                p,r = release['progress'],release['review']
                if p is not None and p['incumbent_id']==0 and p['nominee_id']:
                    key = c,arm,p['origin']
                    assert key in reviews and event['due']==p['block_id']
                    evidence[key,p['block_id']] = p
                if r is not None and r['incumbent_id']==0 and r['nominee_id']:
                    key = c,arm,r['origin']
                    assert key in reviews and key not in final
                    final[key] = r
    assert set(reviews)==set(final)
    assert len(issues)==len(CLOCKS)*24
    counts = {c:Counter() for c in CLOCKS}
    fingerprints = {c:hashlib.sha256() for c in CLOCKS}
    metrics = {}
    max_error = 0.
    with gzip.open(DATA/'panels.csv.gz','rt',newline='') as stream:
        for (c,t), rows in groupby(csv.DictReader(stream),lambda x:(x['clock'],int(x['block']))):
            if t<24: continue
            month = issues[c,t]
            rlist = list(rows)
            assert len(rlist)%2==0
            rows_in_month = len(rlist)
            counts[c][t]=rows_in_month
            for i,row in enumerate(rlist):
                assert row['y'] in ('0','1') and row['direction']==('northbound','southbound')[i%2]
                if i%2: assert row['timestamp']==rlist[i-1]['timestamp']
                fingerprints[c].update(f"{row['timestamp']}|{row['direction']}|{row['y']}\n".encode())
            for arm in ARMS:
                state = month['arms'][arm]
                key = c,arm,state['review_origin']
                if key not in reviews: continue
                start = reviews[key]
                assert state['incumbent_id']==0 and state['incumbent_coef']==0
                assert (state['shadow_id'],state['shadow_coef'])==(start['nominee_id'],start['nominee_coef'])
                assert t-key[2]+1==state['shadow_index']
                anchor = domain['entries'][start['anchor_id']]
                term = domain['physical_terms'][state['shadow_id']]
                gain = []
                for row in rlist:
                    dt = datetime.fromisoformat(row['timestamp'])
                    pr = float(row['p_base'])
                    eta = math.log(pr)-math.log1p(-pr)
                    if anchor:
                        eta += anchor[-1]*signed_product(anchor[:-1],dt,row['direction'])
                    delta = state['shadow_coef']*signed_product(term,dt,row['direction'])
                    pi,pj = float(row['shadow_inc_'+arm]),float(row['shadow_'+arm])
                    assert pi == float(row['p_'+arm])
                    error = max(abs(pi-1/(1+math.exp(-eta))),abs(pj-1/(1+math.exp(-(eta+delta)))))
                    assert error < 2e-15
                    max_error = max(max_error,error)
                    gain.append((math.log(pj)-math.log(pi)) if row['y']=='1' else (math.log1p(-pj)-math.log1p(-pi)))
                metrics[key,t] = (math.fsum(gain),rows_in_month)
    assert all(sum(item.values())==35080 for item in counts.values())
    assert fingerprints['prompt'].digest()==fingerprints['delayed'].digest()
    answers = []
    max_gain_error = 0.
    for key,initial in sorted(reviews.items()):
        c,arm,origin = key
        raw = final[key]
        shadow_ids = sorted(t for k,t in metrics if k==key)
        assert shadow_ids == list(range(origin,origin+len(shadow_ids))) == raw['issued_issue_ids']
        assert len(shadow_ids)<=H
        blocks = [(metrics[key,t][0],0.,0) for t in shadow_ids]
        flags = reachable(blocks,abs(initial['nominee_coef']),horizon=H,threshold=BARRIER)
        stop_index = next((i for i,x in enumerate(flags) if x['upper'] or x['lower']), None)
        if stop_index is None:
            stop_index=len(flags)-1
            reason='horizon' if len(flags)==H else 'terminal_censored'
        else:
            reason='upper' if flags[stop_index]['upper'] else 'lower'
        block = shadow_ids[stop_index]
        release_issue = block+CLOCKS[c]
        terminal = release_issue > max(t for cc,t in issues if cc==c)
        installed = reason=='upper' and not terminal
        assert bool(raw['terminal'])==terminal and raw['reason']==reason and raw['installed']==installed
        assert raw['effective_issue_id']==(release_issue if installed else None)
        assert (raw['block_id'],raw['panels_used'],raw['discarded_issue_ids'])==(block,stop_index+1,shadow_ids[stop_index+1:])
        release_records = []
        for i,t in enumerate(shadow_ids):
            p = evidence[key,t]
            gain,valid = metrics[key,t]
            used = i<=stop_index
            assert p['used']==used and p['discarded']!=used
            if used:
                cum = math.fsum(blocks[j][0] for j in range(i+1))
                assert p['cumulative_valid']==sum(metrics[key,h][1] for h in shadow_ids[:i+1])
                err = max(abs(gain-p['gain']),abs(cum-p['cumulative_gain']))
                max_gain_error = max(max_gain_error,err)
                assert err<1e-8
            release_records.append(dict(shadow_origin=t,month=issues[c,t]['month'],valid=valid,missing=0,
                                        used=used,stop_possibilities=flags[i],used_gain=gain if used else None))
        service = []
        if installed:
            for t in range(release_issue,48):
                s=issues[c,t]['arms'][arm]
                if (s['incumbent_id'],s['incumbent_coef']) != (initial['nominee_id'],initial['nominee_coef']):
                    break
                service.append(t)
            assert service and service[0]==release_issue
        answers.append(dict(clock=c,arm=arm,nomination=issues[c,origin]['month'],origin=origin,anchor=initial['anchor_id'],
                            tuple_id=initial['nominee_id'],tuple_features=domain['physical_terms'][initial['nominee_id']],
                            coefficient=initial['nominee_coef'],stopping_panel=issues[c,block]['month'],
                            reason=reason,first_release=stop_index+1,terminal=terminal,qualified=reason=='upper',
                            installed=installed,first_service=issues[c,release_issue]['month'] if installed else None,
                            continuous_service_months=[issues[c,t]['month'] for t in service],
                            continuous_service_direction_hours=sum(counts[c][t] for t in service),
                            terminal_service_direction_hours=0 if terminal else None,release_records=release_records))
    result=dict(inputs=files,solver_sha256=sha(HERE/'first_crossing.py'),code_sha256=sha(Path(__file__)),
                paired_2024_2025_timestamp_direction_label_sha256=fingerprints['prompt'].hexdigest(),
                intended_and_settled_per_clock=35080,missing_per_clock=0,
                review_count={c:{arm:sum(r['clock']==c and r['arm']==arm for r in answers) for arm in ARMS} for c in CLOCKS},
                terminal_insertion_closures=sum(r['terminal'] for r in answers),terminal_service_direction_hours=0,
                insertion_reviews=answers,max_probability_error=max_error,max_gain_error_nats=max_gain_error)
    (HERE/'first_crossing_thomas.json').write_text(json.dumps(result,indent=2)+'\n')
    for r in answers:
        print(r['clock'],r['arm'],r['reason'],r['first_release'],r['first_service'],r['continuous_service_direction_hours'])
    print(result['review_count'],result['max_gain_error_nats'])


if __name__=='__main__':
    main()
