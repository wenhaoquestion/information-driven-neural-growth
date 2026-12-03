"""Verify Round 13 CSV exports, reported intervals and rendered tables independently."""

from collections import Counter, defaultdict
import csv
import hashlib
import json
import math
from pathlib import Path
import re
import statistics

import numpy as np


HERE=Path(__file__).resolve().parent
OUT=HERE/'results'
LAWS={'add_cd':'Add −CD','replace_cd':'Replace with −CD','reverse_ab':'Reverse AB','remove_ab':'Remove AB','stationary':'Keep +AB'}
POLICIES=('base','warm_anchor','warm_two','immediate','bank','single','protected')
DELAYS=(2,1)
SEEDS=tuple(range(91300,91324))
WINDOWS={'full':('all',24,216),'before_change':('pre',24,56),'after_change':('post',56,216)}
MAX_ERROR=2e-9


def digest(path):
    with path.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()


class Audit:
    def __init__(self):
        self.checked=Counter(); self.max_diff=Counter(); self.row_counts={}

    def close(self,a,b,field):
        d=abs(float(a)-float(b))
        if not math.isfinite(d) or d>MAX_ERROR: raise AssertionError((field,a,b,d))
        self.max_diff[field]=max(self.max_diff[field],d); self.checked[field]+=1

    def match(self,a,b,field):
        if a!=b: raise AssertionError((field,a,b))
        self.checked[field]+=1


def load_index(filename,fields):
    with (OUT/filename).open(newline='') as f:
        rows=list(csv.DictReader(f))
    result={tuple(row[k] for k in fields):row for row in rows}
    if len(result)!=len(rows): raise AssertionError(f'duplicate row key in {filename}')
    return result


def require_row(index,key,expected,audit,label):
    row=index.pop(tuple(map(str,key)))
    audit.match(set(row),set(expected),label+'.columns')
    for name,value in expected.items():
        if isinstance(value,(float,np.floating)):
            audit.close(row[name],value,label+'.float')
        else:
            audit.match(row[name],'' if value is None else str(value),label+'.exact')


def check_tables(published,occ,audit):
    delay=metric=kind=None; counts=Counter(); seen=set(); reverse={v:k for k,v in LAWS.items()}
    text=(OUT/'tables.md').read_text()
    assert '192 blocks (12,288 valid cases)' in text and '24 seeds' in text
    for line in text.splitlines():
        if line.startswith('## '):
            delay={'## Delayed release':'2','## Prompt release':'1'}[line]; continue
        if line.startswith('### '):
            metric={'### Observed loss':'observed','### Conditional expected loss':'expected','### Exact post-change law in service':'occupancy'}[line];continue
        if not line.startswith('|'): continue
        c=[s.strip() for s in line.strip('|').split('|')]
        if c[0]=='---':continue
        if c[0]=='Arm' or c[0]=='Protected minus':
            kind=c[0];audit.match(c[1:],list(LAWS.values()),'markdown_law_headers');continue
        if c[0]=='Law':
            kind='occupancy';audit.match(c,['Law','Arm','Reached / 24','Censored','Median lag among hits','Exact blocks / 3,840','Exact at end / 24'],'markdown_denominators');continue
        if kind=='occupancy':
            law,m=reverse[c[0]],c[1]; row=occ[law,delay,m]; lag=str(row['median_lag']) if row['reached'] else '—'
            # int and half-integral sample medians can have equivalent printed forms.
            if lag!='—':assert float(c[4])==float(lag)
            else:assert c[4]=='—'
            audit.match([int(c[i]) for i in (2,3,5,6)],[row[k] for k in ('reached','censored','blocks_complete','at_end')],'markdown_occupancy')
            key=(delay,metric,kind,law,m);assert key not in seen; seen.add(key);counts[kind]+=1
        else:
            m=c[0];assert len(c)==6
            for law,value in zip(LAWS,c[1:],strict=True):
                group=published[law][delay][metric]
                if kind=='Arm':
                    audit.match(value,f"{group['mean_loss'][m]:.2f}",'markdown_absolute')
                else:
                    s=group['protected_minus'][m];audit.match(value,f"{s['mean']:+.2f} [{s['lower']:+.2f}, {s['upper']:+.2f}]",'markdown_interval')
                key=(delay,metric,kind,law,m);assert key not in seen;seen.add(key);counts[kind]+=1
    assert counts=={'Arm':140,'Protected minus':120,'occupancy':60}
    return dict(counts)


def main():
    a=Audit(); official=json.loads((OUT/'controlled.json').read_text()); exported=json.loads((OUT/'ledger_summary.json').read_text())
    assert official['freeze_sha256']==digest(HERE/'freeze.json') and official['laws']==list(LAWS) and official['policies']==list(POLICIES)
    files={'outcomes':('seed_outcomes.csv',('law','delay','seed','policy','window')),
           'actions':('seed_actions.csv',('law','delay','seed','policy','threshold')),
           'contrasts':('seed_contrasts.csv',('law','delay','seed','comparator')),
           'occupancy':('seed_occupancy.csv',('law','delay','seed','policy'))}
    indexes={k:load_index(*v) for k,v in files.items()}; a.row_counts={key:len(index) for key,index in indexes.items()}
    assert a.row_counts=={'outcomes':5040,'actions':5040,'contrasts':1440,'occupancy':1440}
    score_vectors=defaultdict(list); occupancy_vectors=defaultdict(list)
    for law in LAWS:
        archive=OUT/(law+'.npz'); assert digest(archive)==official['ledgers'][archive.name]
        with np.load(archive,allow_pickle=False) as ledger:
            for entryseed,seed in zip(official['conditions'][law]['seeds'],SEEDS,strict=True):
                def get(k):return ledger[f'seed_{seed}_{k}']
                assert entryseed['seed']==seed and entryseed['law']==law
                p,y,valid,theta,active,truth=get('probabilities'),get('labels'),get('valid'),get('true_probabilities'),get('active_ids'),get('true_entry_ids')
                assert p.shape==(2,7,216,64) and np.all((p>0)&(p<1)) and valid.shape==(216,64) and np.all(valid)
                old=int(truth[0,0]); ids=[int(i) for i in truth[56] if i>0]; assert sorted(ids)==entryseed['post_true_entries'] and old==entryseed['old_entry']
                for ci,delay in enumerate(DELAYS):
                    clock=entryseed['clocks'][str(delay)]; total={}; anchor=clock['anchor_id']
                    for pi,m in enumerate(POLICIES):
                        arm=clock['policies'][m]; ident=dict(law=law,delay=delay,seed=seed,policy=m)
                        for window,(phase,lo,hi) in WINDOWS.items():
                            mask=valid[lo:hi]; yy=y[lo:hi][mask].astype(bool); h=theta[lo:hi][mask]; f=p[ci,pi,lo:hi][mask]
                            observed=-float(np.log(np.where(yy,f,1-f)).sum()); expected=-float(np.sum(h*np.log(f)+(1-h)*np.log1p(-f)))
                            a.close(arm['loss'][phase],observed,'official_absolute_loss');a.close(arm['risk'][phase],expected,'official_absolute_risk')
                            require_row(indexes['outcomes'],(law,delay,seed,m,window),dict(**ident,window=window,blocks=hi-lo,valid_cases=len(f),observed_loss=observed,expected_loss=expected),a,'outcomes')
                            if window!='full':continue
                            total[m]=(observed,expected)
                            score_vectors[law,delay,m].append((observed,expected))
                            for threshold in (.2,.5,.8):
                                issued=f>=threshold; tn,fp,fn,tp=map(int,np.bincount(2*yy.astype(int)+issued,minlength=4))
                                counts=dict(valid=len(f),positives=fn+tp,negatives=tn+fp,hits=tp,misses=fn,false_alarms=fp,correct_negatives=tn)
                                require_row(indexes['actions'],(law,delay,seed,m,threshold),dict(**ident,threshold=threshold,**counts),a,'actions')
                                ar=arm['alarms']['all'][f'{threshold:.2f}'];a.match([ar[k] for k in ('visits','events','nonevents','hits','misses','false_alarms','correct_rejections')],list(counts.values()),'official_alarm_cells')
                        if m=='bank':continue
                        disc=arm['discovery']; matches=disc['post_full']; post=active[ci,pi,56:]; counts=(post>0).sum(axis=1)
                        final=set(int(i) for i in post[-1] if i>0)==set(ids)
                        d=dict(**ident,common_A=anchor,true_warm_id=old,anchor_correct=anchor==old,changed_true_ids=','.join(map(str,ids)),
                            warm_law_blocks=disc['pre_full']['serving_blocks'],complete_law_blocks=matches['serving_blocks'],changed_blocks=160,
                            lag_to_complete=matches['delay_blocks'],complete_censored=matches['censored'],complete_at_end=final,
                            mean_active_postchange=float(counts.mean()),first_case_scored_block=1,change_scored_block=33)
                        # The raw tuple recovery also verifies the official exact-attainment numerator.
                        full=counts==len(ids)
                        for term in ids: full &= (post==term).any(axis=1)
                        hits=np.flatnonzero(full)
                        a.match((int(full.sum()),int(hits[0]) if len(hits) else None),(matches['serving_blocks'],matches['delay_blocks']),'official_occupancy')
                        for j in range(2):
                            term=ids[j] if j<len(ids) else None; prefix=f'term_{j+1}_'; dist=disc['post_components'][str(term)] if term else None
                            d.update({prefix+'id':term,prefix+'blocks':dist['serving_blocks'] if dist else None,prefix+'lag':dist['delay_blocks'] if dist else None,
                                      prefix+'censored':dist['censored'] if dist else None})
                        require_row(indexes['occupancy'],(law,delay,seed,m),d,a,'occupancy')
                        occupancy_vectors[law,str(delay),m].append(d)
                    for m in POLICIES[:-1]:
                        l,r=map(float,np.subtract(total['protected'],total[m])); comp=clock['contrasts'][f'protected_minus_{m}']
                        a.close(comp['loss']['all'],l,'official_seed_delta_loss');a.close(comp['risk']['all'],r,'official_seed_delta_risk')
                        require_row(indexes['contrasts'],(law,delay,seed,m),dict(law=law,delay=delay,seed=seed,comparator=m,
                            observed_protected_minus_comparator=l,expected_protected_minus_comparator=r),a,'contrasts')
    assert all(not rows for rows in indexes.values())
    expected_occupancy={}
    for law in LAWS:
        for delay in DELAYS:
            group=exported[law][str(delay)]; official_summary=official['conditions'][law]['summary']['clocks'][str(delay)]
            for m in POLICIES:
                for mi,metric in enumerate(('observed','expected')):
                    vals=[v[mi] for v in score_vectors[law,delay,m]];assert len(vals)==24
                    a.close(group[metric]['mean_loss'][m],statistics.mean(vals),'summary_absolute_mean')
                    if m=='protected':continue
                    diffs=[v[mi]-b for v,b in zip(score_vectors[law,delay,'protected'],vals,strict=True)]
                    avg=statistics.mean(diffs);rad=1.96*statistics.stdev(diffs)/math.sqrt(len(diffs))
                    s=group[metric]['protected_minus'][m];_metric='loss' if metric=='observed' else 'risk'
                    native=official_summary['contrasts'][f'protected_minus_{m}']['all'][_metric]
                    for key,actual,reference in (('mean',avg,native['mean']),('lower',avg-rad,native['approx_95'][0]),('upper',avg+rad,native['approx_95'][1])):
                        a.close(s[key],actual,'exported_intervals');a.close(reference,actual,'official_intervals')
                    wtl=[sum(v< -1e-8 for v in diffs),sum(abs(v)<=1e-8 for v in diffs),sum(v>1e-8 for v in diffs)]
                    a.match([s['lower_loss'],s['tied'],s['higher_loss']],wtl,'exported_wins_ties_losses');a.match(native['wins_ties_losses'],wtl,'official_wins_ties_losses')
                if m=='bank':continue
                occ=occupancy_vectors[law,str(delay),m]; lags=[r['lag_to_complete'] for r in occ if not r['complete_censored']]
                counts=dict(correct_A=sum(r['anchor_correct'] for r in occ),reached=len(lags),censored=len(occ)-len(lags),median_lag=statistics.median(lags) if lags else None,
                            blocks_complete=sum(r['complete_law_blocks'] for r in occ),at_end=sum(r['complete_at_end'] for r in occ))
                a.match(group['occupancy'][m],counts,'exported_occupancy');expected_occupancy[law,str(delay),m]=counts
    markdown=check_tables(exported,expected_occupancy,a)
    doc=dict(status='PASS',freeze_sha256=official['freeze_sha256'],controlled_sha256=digest(OUT/'controlled.json'),
             verifier_sha256=digest(Path(__file__)),source_ledger_sha256=official['ledgers'],
             verified_export_sha256={name:digest(OUT/name) for name in [*[f[0] for f in files.values()],'tables.md','ledger_summary.json']},
             csv_rows=a.row_counts,markdown_numeric_cells_or_rows=markdown,clock_law_groups=10,paired_intervals=120,
             complete_seed_denominator=24,full_cases_per_seed=12288,postchange_blocks_per_law_clock=3840,
             comparison_tolerance_nats=MAX_ERROR,checks=dict(a.checked),maximum_absolute_errors=dict(a.max_diff))
    (OUT/'exports_verification.json').write_text(json.dumps(doc,indent=2,allow_nan=False)+'\n');print(doc['status'],a.row_counts)


if __name__=='__main__':main()
