"""Build the new Broadway tapes from disjoint native editions and a calendar-only issue grid."""
import csv
import gzip
import hashlib
import importlib.util
import json
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
R25 = HERE.parents[2] / 'round_25/evaluation/source'
OUT = HERE / 'broadway'
LOCK = '801e862cab4d6fd31104ef171372a9f6cf0caad01ef07ffe9015b499c6222f39'
loader = importlib.util.spec_from_file_location('r25_hourly_edition', R25/'issue_grid.py')
prior = importlib.util.module_from_spec(loader)
loader.loader.exec_module(prior)
sha, encoded, publish, old = prior.sha, prior.encoded, prior.publish, prior.old
fields = prior.SITE.fields
fresh = prior.Site('broadway', 'j4vh-b42a', fields, datetime(2019,1,1), datetime(2019,1,1),
                   datetime(2021,1,1), 'invalid_channel')


def read(path):
    return json.loads(path.read_bytes())


def registered():
    assert sha((HERE/'source_lock.json').read_bytes()) == LOCK
    reg = read(HERE/'source_lock.json')
    for k,v in reg['sha256'].items():
        with (ROOT/k).open('rb') as f:
            assert hashlib.file_digest(f,'sha256').hexdigest() == v, k
    return reg


def native_inputs():
    reg = registered()
    prev = read(R25/'broadway/source_receipt.json')
    warm = (ROOT/prev['archive']).read_bytes()
    raw = gzip.decompress(warm)
    assert sha(warm) == prev['gzip_sha256'] and sha(raw) == prev['raw_response_sha256']
    wn, wm, wt = old.index(prior.SITE, raw)
    assert wt['raw_records'] == prev['source_records']
    info = read(OUT/'source_receipt.json')
    assert info['source_lock_sha256'] == LOCK and info['evaluation_protocol_lock_sha256'] == sha((HERE.parent/'protocol_lock.json').read_bytes())
    if info['status'] == 'available':
        pack = (ROOT/info['archive']).read_bytes()
        raw = gzip.decompress(pack)
        assert sha(pack) == info['gzip_sha256'] and sha(raw) == info['raw_response_sha256']
        tn, tm, tt = old.index(fresh,raw)
        assert tt['raw_records'] == info['source_records']
    else:
        tn, tm, tt = {}, set(), {}
    return (wn, wm, wt), (tn, tm, tt), info


def write_grid():
    (wn, wm, wt), (tn, tm, tt), receipt = native_inputs()
    rows, feedback, masks, segments, current = [], [], {}, [], {}
    periods = {k:defaultdict(old.counters) for k in ('days','months','years','phases')}
    for wall, stamp, problem in old.previous.clock._wall_grid(2017,2021):
        if problem:
            continue
        ts = stamp.isoformat()
        day = ts[:10]
        target = wall >= fresh.start
        phase = 'target' if target else 'warm'
        if target and day not in masks:
            h = hashlib.sha256(f'R26-A|j4vh-b42a|{day}'.encode()).digest()
            masks[day] = (h.hex(), h[0], int(h[0] < 64))
        held = target and bool(masks[day][2])
        if target and receipt['status'] != 'available':
            numerics, error = None, 'source_unavailable'
        else:
            native, mixed = (tn, tm) if target else (wn, wm)
            numerics, error = old.previous.prior.settle(native.get(wall),wall in mixed)
        c = periods['days'][day]
        c['intended'] += 1
        c['audit_hours'] += held
        if numerics is not None:
            c['incomplete_numeric' if None in numerics else ('complete_mismatch' if error else 'complete_agree')] += 1
        values = (None,None) if error else numerics[1:]
        labels = tuple(None if v is None else int(v >= 25) for v in values)
        reasons = tuple(error or ('invalid_channel' if v is None else 'accepted') for v in values)
        visible = (None if held else labels[0], None if target else labels[1])
        rows.append((ts, *labels, *reasons, *values))
        feedback.append((ts, *visible))
        c[('both_missing','B_only','A_only','both_valid')[2*int(labels[0] is not None)+int(labels[1] is not None)]] += 1
        if held:
            c['audit_valid'] += labels[0] is not None
            c['audit_missing' if labels[0] is None else ('audit_busy' if labels[0] else 'audit_quiet')] += 1
        for j, ch in enumerate('AB'):
            y = labels[j]
            if y is None:
                c[ch+'_missing'] += 1
                c[ch+'_reason_'+reasons[j]] += 1
            else:
                c[ch+'_valid'] += 1
                c[ch+('_busy' if y else '_quiet')] += 1
                c[ch+'_zero'] += values[j] == 0
                c[ch+'_exposed'] += visible[j] is not None
                c[ch+'_exposed_busy'] += visible[j] == 1
                c[ch+'_withheld_valid'] += visible[j] is None
            for status, selected in (('missing',y is None), ('observed_zero',values[j] == 0)):
                key = (phase,fields[j+2],status)
                prev = current.get(key)
                if prev and (not selected or stamp.astimezone(timezone.utc) - prev[1].astimezone(timezone.utc) != timedelta(hours=1)):
                    segments.append((*key,prev[0].isoformat(),prev[1].isoformat(),prev[2]))
                    del current[key]
                if selected:
                    if key in current:
                        current[key][1] = stamp
                        current[key][2] += 1
                    else:
                        current[key] = [stamp,stamp,1]
    for k,v in current.items():
        segments.append((*k,v[0].isoformat(),v[1].isoformat(),v[2]))
    for day,counts in periods['days'].items():
        for level,key in (('months',day[:7]),('years',day[:4]),('phases','warm' if day<'2019-01-01' else 'target')):
            periods[level][key].update(counts)
    assert len(rows) == 35056 and len(masks) == 731
    assert (periods['phases']['warm']['intended'],periods['phases']['target']['intended']) == (17516,17540)
    header = ('timestamp',*fields[2:])
    publish(OUT/'assessment.csv.gz',old.csv_bytes((*header,'A_reason','B_reason','A_count','B_count'),rows,True))
    publish(OUT/'feedback.csv.gz',old.csv_bytes(header,feedback,True))
    publish(OUT/'day_mask.csv',old.csv_bytes(('date','sha256','first_byte','A_held_out'),((d,*m) for d,m in masks.items())))
    publish(OUT/'direction_runs.csv.gz',old.csv_bytes(old.RUN_KEYS,sorted(segments,key=lambda x:(x[3],x[1],x[2])),True))
    cover = dict(fields=fields,resource=fresh.resource,site='broadway',status=receipt['status'],target_days=len(masks),
                 audit_days=sum(m[2] for m in masks.values()),periods=periods,transport_target=tt,transport_original_warm_edition=wt)
    publish(OUT/'coverage.json.gz',gzip.compress(encoded(cover),mtime=0))


if __name__ == '__main__':
    write_grid()
