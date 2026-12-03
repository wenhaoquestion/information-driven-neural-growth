"""Price model-rate uncertainty on issued forecasts. Field mode reads no outcome labels."""
import argparse
import csv
import gzip
import hashlib
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.optimize import brentq
from scipy.special import expit, kl_div, logit

HERE = Path(__file__).resolve().parent
ROUND = HERE.parent
PROGRAM = ROUND.parent


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def endpoint_gains(a, m):
    delta = a-m
    z = np.log1p(-a)-np.log1p(-m)
    o = np.log(a)-np.log(m)
    near = np.abs(delta) <= .5*(1-m)
    z[near] = np.log1p(-delta[near]/(1-m[near]))
    near = np.abs(delta) <= .5*m
    o[near] = np.log1p(delta[near]/m[near])
    return z, o


def radius(g, allocator, menu):
    g, a, m = (np.asarray(x, dtype=float) for x in (g, allocator, menu))
    assert g.ndim == 1 and g.shape == a.shape == m.shape
    assert all(np.all(np.isfinite(v) & (v > 0) & (v < 1)) for v in (g, a, m))
    changed = a != m
    result = dict(hours=len(g), changed=int(changed.sum()))
    if not changed.any():
        return dict(**result, status='identical', proxy_gain=0., strict_reversal_possible=False,
                    kl_to_tie=0., uniform_to_tie=0.)
    g, a, m = (v[changed] for v in (g, a, m))
    zero, one = endpoint_gains(a,m)
    w = one-zero

    def gain(r):
        return math.fsum((1-r)*zero + r*one)

    proxy = gain(g)
    worst = math.fsum(np.minimum(zero, one))
    assert worst < 0 < math.fsum(np.maximum(zero, one))
    result.update(proxy_gain=proxy, worst_gain=worst, strict_reversal_possible=True)
    if proxy <= 0:
        return dict(**result, status='tie_or_loss_at_center', kl_to_tie=0., uniform_to_tie=0.)
    # Normalize the slope so an almost identical pair of forecasts has a well-scaled dual.
    scale = max(abs(w))
    normalized = w/scale
    center = logit(g)

    def tilt(multiplier):
        return expit(center - multiplier*normalized)

    high = 1.
    while gain(tilt(high)) > 0:
        high *= 2
    root_kw = dict(xtol=5e-324, rtol=1e-15)
    lam = brentq(lambda z: gain(tilt(z)), 0., high, **root_kw)
    r = tilt(lam)
    kl = math.fsum(kl_div(r, g) + kl_div(1-r, 1-g))
    certificate = -math.fsum(np.logaddexp(np.log1p(-g)-lam*zero/scale,
                                           np.log(g)-lam*one/scale))
    assert abs(certificate-kl) <= 2e-11*max(1., len(r)/100, kl)

    def clipped(delta):
        return np.clip(g - delta*np.sign(w), 0., 1.)
    delta = brentq(lambda z: gain(clipped(z)), 0., 1., **root_kw)
    assert abs(gain(r)) + abs(gain(clipped(delta))) < 1e-11*max(1., abs(worst))
    return dict(**result, status='strict_positive_at_center', kl_to_tie=kl,
                kl_dual_float=certificate, kl_per_changed=kl/len(r),
                kl_per_intended=kl/result['hours'], uniform_to_tie=delta,
                kl_witness_max_abs_shift=float(max(abs(g-r))), kl_boundary_gain=gain(r),
                uniform_boundary_gain=gain(clipped(delta)))


def bank_path(g, a, m, q, proxy):
    g, a, m, q = (np.asarray(v) for v in (g, a, m, q))
    zero, one = endpoint_gains(a,m)
    bank_gain = math.fsum((1-q)*zero+q*one)
    fraction = None
    if proxy <= 0:
        fraction = 0.
    elif bank_gain <= 0:
        fraction = proxy/(proxy-bank_gain)
        r = (1-fraction)*g+fraction*q
        assert abs(math.fsum((1-r)*zero+r*one)) < 1e-12*max(1.,abs(proxy))
    return dict(gain_at_bank_rates=bank_gain, first_tie_or_loss_fraction=fraction,
                identical_forecasts=bool(np.array_equal(a,m)))


def self_check():
    g, a, m = .8, .65, .45
    result = radius([g], [a], [m])
    tie = math.log((1-m)/(1-a))/(logit(a)-logit(m))
    truth_kl = tie*math.log(tie/g)+(1-tie)*math.log((1-tie)/(1-g))
    assert abs(result['kl_to_tie']-truth_kl) < 1e-14
    assert abs(result['uniform_to_tie']-(g-tie)) < 1e-14
    mirror = radius([g,1-g], [a,1-a], [m,1-m])
    assert abs(mirror['kl_to_tie']-2*truth_kl) < 1e-14
    assert abs(mirror['uniform_to_tie']-(g-tie)) < 1e-14
    assert not radius([g], [a], [a])['strict_reversal_possible']
    assert radius([1-g], [a], [m])['status']=='tie_or_loss_at_center'
    left = np.array([np.nextafter(0.,1.), np.nextafter(1.,0.)])
    assert np.isfinite(np.asarray(endpoint_gains(left,left[::-1]))).all()


def fixtures():
    proto = ROUND/'prototype'
    sys.path.insert(0, str(proto))
    from allocator import allocate, menu
    path = proto/'allocator_fixture.json'
    prices = json.loads((proto/'stress.json').read_bytes())
    output = {}
    for issue in json.loads(path.read_bytes())['stress']:
        name = issue['id']
        q, g = (np.array(issue[k]) for k in ('q','g'))
        a, m = allocate(q,g).a_probabilities, menu(q,g).a_probabilities
        obj = radius(g, a, m)
        obj['toward_bank'] = bank_path(g,a,m,q,obj['proxy_gain'])
        nominal = prices[name]['menu']['objective_under_g']-prices[name]['allocator']['objective_under_g']
        assert abs(obj['proxy_gain']-nominal) < 1e-12
        truth = np.asarray(issue['truth'])
        zero, one = endpoint_gains(a,m)
        d = (1-truth)*zero+truth*one
        obj['registered_truth_gain'] = math.fsum(d)
        obj['menu_allocator_digest'] = hashlib.sha256(np.asarray([m,a],dtype='>f8').tobytes()).hexdigest()
        output[name] = obj
    assert output['rare_aligned']['menu_allocator_digest']==output['rare_reversed']['menu_allocator_digest']
    return dict(input_sha256=sha(path), solver_sha256=sha(proto/'allocator.py'), cases=output)


def broadway():
    site = ROUND/'evaluation/broadway_2019'
    native = PROGRAM/'round_26/evaluation/broadway_2019/native/panels.csv.gz'
    mask = PROGRAM/'round_26/evaluation/source/broadway/day_mask.csv'
    receipt = json.loads((site/'allocation_receipt.json').read_bytes())
    assert receipt['status']=='passed' and sha(native)==receipt['native_panel_sha256']
    assert sha(site/'allocated.csv.gz')==receipt['sha256']['allocated.csv.gz']
    with mask.open() as f:
        held = {r['date'] for r in csv.DictReader(f) if int(r['A_held_out'])}
    groups = defaultdict(list)
    with gzip.open(native,'rt') as left, gzip.open(site/'allocated.csv.gz','rt') as right:
        for old, new in zip(csv.DictReader(left), csv.DictReader(right), strict=True):
            assert all(old[k]==new[k] for k in ('clock','block','timestamp','cell'))
            if int(old['block']) < 24:
                continue
            row = tuple(float(r[k]) for r,k in ((old,'m_domain_direct'),(new,'m_allocator'),(new,'m_menu'),(old,'m_bank')))
            for key in ('pooled', old['timestamp'][:7]):
                groups[old['clock'],key,'intended'].append(row)
                if old['timestamp'][:10] in held:
                    groups[old['clock'],key,'audit'].append(row)
    answer = {}
    for (clock,month,frame), rows in sorted(groups.items()):
        g, a, m, q = zip(*rows)
        result = radius(g,a,m)
        result['toward_bank'] = bank_path(g,a,m,q,result['proxy_gain'])
        if month=='pooled' or result['changed']:
            answer[f'{clock}/{month}/{frame}'] = result
    assert all(answer[f'{clock}/pooled/intended']['hours']==17540 and
               answer[f'{clock}/pooled/audit']['hours']==4175 for clock in ('delayed','prompt'))
    return dict(allocation_receipt_sha256=sha(site/'allocation_receipt.json'),
                day_mask_sha256=sha(mask), panels=answer)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('target',choices=['fixture','broadway'])
    target = parser.parse_args().target
    self_check()
    result = fixtures() if target=='fixture' else broadway()
    serialized = json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+'\n'
    (HERE/f'valuation_radius_{target}.json').write_text(serialized)
    print(serialized)
