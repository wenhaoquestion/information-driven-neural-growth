"""Reachable guard-only controls; never claim a completed fit."""
import copy
from config_guard import checked_algorithm
from journal_bridge import Bridge, reconstruct, normalized_engineering_draft
from journal_reader import Rejected, need
from scientific_validator import CONFIG, digest

def run_config_cases():
    valid={'identity':{'config':{'algorithm':copy.deepcopy(CONFIG)}}}
    actual=checked_algorithm(valid)
    need(actual is valid['identity']['config']['algorithm'], 'actual object returned')
    need(digest(actual)==digest(CONFIG), 'checked actual digest')
    results=[dict(case='valid',passed=True,scope='algorithm_guard_only',full_fit_covered=False)]
    cases=[('missing','config.algorithm.missing'),('wrong','config.algorithm.value:lr'),('type','config.algorithm.type:epochs'),('extra','config.algorithm.keys')]
    for case,label in cases:
        j=copy.deepcopy(valid); a=j['identity']['config']['algorithm']
        if case=='missing':del j['identity']['config']['algorithm']
        elif case=='wrong':a['lr']=.004
        elif case=='type':a['epochs']=120.0
        else:a['extra']=0
        paths=[]
        for name,fn in [('guard',lambda:checked_algorithm(j)),('constructor',lambda:Bridge(j,{},{})),('reconstruct',lambda:reconstruct(j,{},{})),('normalized',lambda:normalized_engineering_draft(j,{}, {},[],{}))]:
            try:fn();raise RuntimeError('invalid actual CONFIG accepted')
            except Rejected as exc:
                need(str(exc)==label,'wrong config rejection path')
                paths.append({'entry':name,'rejection':str(exc)})
        results.append(dict(case=case,rejected=True,paths=paths,full_fit_covered=False))
    return results
