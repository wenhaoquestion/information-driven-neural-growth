"""Reprice original direct-A field forecasts and verify every monthly switch sum."""
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
EVAL = HERE.parent / 'evaluation'
SITES = {'fremont':('65db-xm6k','fremont_bridge_sb',2015), 'thomas':('t8i6-tipf','pedestrian_northbound',2024)}
ARMS = ('guarded','unguarded','bank','root','immediate','base','pooled','month','rolling')


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def field(site, resource, column, year):
    source = EVAL/'source'/site/'assessment.csv.gz'
    native = EVAL/site
    panel = native/'panels.csv.gz'
    reference = json.loads((native/'results.json').read_bytes())
    assert sha(panel) == json.loads((native/'execution_receipt.json').read_bytes())['sha256'][panel.name]
    assert sha(panel) == reference['original_panel_sha256']
    rows = {}
    with gzip.open(source,'rt') as f:
        for r in csv.DictReader(f):
            t = r['timestamp']
            if not year <= int(t[:4]) < year + 2:
                continue
            assert t not in rows
            held = hashlib.sha256(f'R23-A|{resource}|{t[:10]}'.encode()).digest()[0] < 64
            a = r[column]
            rows[t] = held, int(a) if a else -1
    assert len(rows) == 17540
    clocks = ('delayed','prompt')
    seen = {c:set() for c in clocks}
    scores = {c:np.zeros((24, 2, 2, len(ARMS))) for c in clocks}
    counts = np.zeros((24,2,3),int)
    unknown = {c:np.zeros((2,2)) for c in clocks}
    months = {m:i for i,m in enumerate(sorted({t[:7] for t in rows}))}
    assert len(months) == 24
    for t,(held,a) in rows.items():
        counts[months[t[:7]], 0, a] += 1
        if held:
            counts[months[t[:7]], 1, a] += 1
    with gzip.open(panel,'rt') as f:
        for r in csv.DictReader(f):
            if r['phase'] != 'scored':
                continue
            t, c = r['timestamp'], r['clock']
            assert t not in seen[c]
            seen[c].add(t)
            held, a = rows[t]
            j = months[t[:7]]
            assert int(r['block']) == j + 24
            p = np.array([float(r['m_'+arm]) for arm in ARMS])
            assert np.all((p > 0) & (p < 1))
            if a < 0:
                z = [math.log(p[0]/p[1]), math.log((1-p[0])/(1-p[1]))]
                limits = np.array([min(z), max(z)])
                unknown[c][0] += limits
                if held:
                    unknown[c][1] += limits
            else:
                loss = -np.log(p) if a else -np.log1p(-p)
                scores[c][j,0,a] += loss
                if held:
                    scores[c][j,1,a] += loss
    result = dict(source_sha256=sha(source), panels_sha256=sha(panel), order=ARMS, clocks={})
    for c in clocks:
        assert seen[c] == rows.keys()
        sections = {}
        for idx, name in enumerate(('all','withheld')):
            class_loss = scores[c][:,idx].sum(axis=0)
            n = counts[:,idx].sum(axis=0)
            absolute = class_loss.sum(axis=0)
            official = reference['scenarios']['permanent']['clocks'][c]['all']
            for i, arm in enumerate(ARMS):
                np.testing.assert_allclose(absolute[i],official['arms'][arm]['a'][name]['observed_nats'],rtol=0,atol=1e-8)
            gains = class_loss[:,1] - class_loss[:,0]
            bounds = float(gains.sum()) + unknown[c][idx]
            comp = official['comparisons']['guarded_vs_unguarded']['a'][name]
            np.testing.assert_allclose(bounds,[comp['lower_nats'],comp['upper_nats']],rtol=0,atol=1e-8)
            sections[name] = dict(absolute_losses=dict(zip(ARMS,absolute.tolist())), quiet=int(n[0]), busy=int(n[1]),
                     missing=int(n[2]), quiet_gain=gains[0], busy_gain=gains[1], gain=float(gains.sum()),
                     gain_per_measured=float(gains.sum()/(n[0]+n[1])), full_bounds=bounds.tolist(),
                     best_arm=ARMS[int(np.argmin(absolute))])
        contrasts = scores[c][...,1] - scores[c][...,0]
        order_report = {}
        folder = native/'switches'/c
        file = folder/'horizons.csv'
        assert sha(file) == json.loads((folder/'summary.json').read_bytes())['sha256']['horizons.csv']
        for order in ('G_prefix','U_prefix'):
            terms = np.zeros((2,24,2,2))
            visited = set()
            with file.open() as f:
                for r in csv.DictReader(f):
                    if r['order'] != order:
                        continue
                    s,t = [int(r[k])-24 for k in ('switch','target')]
                    assert 0 <= s <= t < 24 and (s,t) not in visited
                    visited.add((s,t))
                    assert int(r['horizon']) == t-s+1
                    for scope,prefix in enumerate(('all','held')):
                        for a,k in enumerate(('zero','one')):
                            assert counts[t,scope,a] == int(r[f'{prefix}_{k}'])
                            terms[int(t-s>=3),t,scope,a] += float(r[f'{prefix}_{k}_gain'])
            assert len(visited) == 24*25//2
            np.testing.assert_allclose(terms.sum(axis=0),contrasts,rtol=0,atol=1e-8)
            order_report[order] = dict(first3=float(terms[0,:,1].sum()),later=float(terms[1,:,1].sum()),
                      max_monthly_class_telescoping_error=float(np.abs(terms.sum(axis=0)-contrasts).max()))
        result['clocks'][c] = dict(sections=sections, attribution=order_report, horizon_sha256=sha(file))
    return result


if __name__ == '__main__':
    result = {site:field(site,*params) for site,params in SITES.items()}
    (HERE/'primary_field.json').write_text(json.dumps(result,indent=2)+'\n')
    print({k:{c:r['sections']['withheld']['gain'] for c,r in v['clocks'].items()} for k,v in result.items()})
