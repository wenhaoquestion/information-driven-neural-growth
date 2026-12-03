"""Summarize original served states, reached withheld targets and committed protection coefficients."""
import csv
import gzip
import json
import math
from collections import defaultdict
from itertools import groupby
from pathlib import Path
from cohorts import HERE,paths

SITES=('broadway_2019','broadway_2017','fremont_2015')
CLOCKS=('delayed','prompt')
ISSUERS=('uniform','casewise','hourly_common','subset_common')
POLICIES=('domain_direct',*ISSUERS)
OFFSETS=(-1.5,-1.,-.5,-.25,-.125,0.,.125,.25,.5,1.,1.5)


def gzrows(p):
    with gzip.open(p,'rt') as source:
        return list(csv.DictReader(source))


def gzjson(p):
    with gzip.open(p,'rt') as source:
        return list(map(json.loads,source))


def same(x,y):
    assert math.isclose(x,y,rel_tol=1e-10,abs_tol=2e-9),(x,y)


def extract(site):
    d=paths(site)['directory'];native=paths(site)['native']
    issues=gzjson(native/'issues.jsonl.gz')
    transforms={(z['clock'],z['block'],z['arm']):z for z in gzjson(d/'transform_issues.jsonl.gz')}
    exposure={(z['clock'],int(z['block']),z['arm'],z['subset']):z for z in gzrows(d/'exposure.csv.gz')}
    with gzip.open(d/'score_groups.json.gz','rt') as source:
        scores=json.load(source)['scenarios']['permanent']['clocks']
    work=json.loads((native/'work.json').read_bytes())['clocks']
    result=[]
    for clock in CLOCKS:
        records=[z for z in issues if z['clock']==clock]
        reviews={}; origins={};terminal={}
        for z in records:
            item=z['arms']['domain_direct']
            if z['kind']=='release' and item.get('review'):
                review=item['review']
                origins[review['origin']]=review
                if review['installed']:
                    reviews[review['effective_issue_id']]=review
                if review['terminal']:
                    assert not review['installed']
                    terminal[z['block']]=review
        previous=None
        out=[]
        for z in records:
            if z['kind']!='issue' or z['block']<24:continue
            t=z['block']; month=z['month']; native_state=z['arms']['domain_direct']['state']
            axes,offset_ids=native_state
            entry=reviews.get(t)
            changed=t>24 and previous!=native_state
            assert changed==bool(entry)
            if entry:
                assert native_state==entry['post_state']
                assert (previous[0]!=axes)==(entry['installed_role']=='T')
            previous=native_state
            def e(subset,arm='casewise'):
                return exposure[clock,t,arm,subset]
            all_rows=e('all_intended'); audits=e('audit_intended'); diff=e('audit_disagreement')
            valid=int(diff['known']);n=int(diff['n'])
            quiet=int(e('audit_quiet')['growth_disagrees']);busy=int(e('audit_busy')['growth_disagrees'])
            assert valid==quiet+busy and int(e('audit_valid_disagreement')['n'])==valid
            shape=' × '.join(('hour≥'+str(f+1) if f<23 else ['weekday','Saturday','Sunday'][f-23]) for f in axes)
            state_type='structural pair' if axes else 'neutral' if offset_ids==[5] else 'global offset'
            if state_type=='neutral':assert int(all_rows['growth_disagrees'])==0
            row=dict(site=site,clock=clock,block=t,month=month,served=state_type,features=shape,
                    offsets=','.join(str(OFFSETS[j]) for j in offset_ids),installed_role=entry['installed_role'] if entry else '',
                    install_origin=entry['origin'] if entry else None,
                    install_fresh_known=entry['cumulative_known_a'] if entry else None,
                    install_fresh_busy=entry['cumulative_a_one'] if entry else None,
                    review_open=t in origins,terminal_disposition=terminal.get(t,{}).get('decision_role',''),
                    terminal_fresh_known=terminal.get(t,{}).get('cumulative_known_a'),
                    intended=int(all_rows['n']),all_changed=int(all_rows['growth_disagrees']),
                    held=int(audits['n']),held_known=int(audits['known']),held_changed=n,changed_known=valid,
                    changed_quiet=quiet,changed_busy=busy,changed_missing=n-valid)
            for arm in ISSUERS:
                r=transforms[clock,t,arm]
                assert r['N']-r['equal']==row['all_changed']
                if arm in ('hourly_common','subset_common'):
                    row[arm+'_binding']=r['binding'];row[arm+'_weight']=r['common_weight']
                    assert (r['common_weight']<1.)==r['binding']
            for arm in POLICIES:
                native_arm='casewise' if arm=='domain_direct' else arm
                key='growth_gain_over_bank_nats' if arm=='domain_direct' else 'issued_gain_over_bank_nats'
                v=e('audit_disagreement',native_arm)[key]
                assert bool(v)==bool(valid)
                row[arm+'_gain']=float(v) if v else None
                for subset,nclass,label in [('audit_quiet',quiet,'quiet'),('audit_busy',busy,'busy')]:
                    class_gain=float(e(subset,native_arm)[key] or 0)
                    row[arm+'_'+label+'_gain']=class_gain if nclass else None
                total=0 if not v else float(v)
                same(total, sum(row[arm+'_'+k+'_gain'] or 0 for k in ('quiet','busy')))
                official=scores[clock]['months'][month]['comparisons'][arm+'_vs_bank']['a']['withheld']
                same(total,official['additive_nats'])
            out.append(row)
        assert len(out)==24
        assert sum(z['installed_role']=='T' for z in out)==work[clock]['arms']['domain_direct']['scored']['structural_installs']
        assert sum(z['installed_role']=='R' for z in out)==work[clock]['arms']['domain_direct']['scored']['refit_installs']
        for arm in POLICIES:
            official=scores[clock]['all']['comparisons'][arm+'_vs_bank']['a']['withheld']
            same(sum(z[arm+'_gain'] or 0 for z in out),official['additive_nats'])
            for k in ('quiet','busy'):
                same(sum(z[arm+'_'+k+'_gain'] or 0 for z in out),official['by_class'][k]['additive_nats'])
        result.extend(out)
    return result


def table(cols, rows):
    line=lambda r:'| '+' | '.join(map(str,r))+' |'
    return '\n'.join([line(cols),line(['---']*len(cols)),*map(line,rows)])


def report(rows):
    row_table=[]; service_table=[]
    for (s,c),iterator in groupby(rows,lambda z:(z['site'],z['clock'])):
        v=list(iterator)
        site={'broadway_2019':'Broadway 2019–20','broadway_2017':'Broadway 2017–18','fremont_2015':'Fremont 2015–16'}[s]
        def total(key):return sum(r[key] or 0 for r in v)
        n=total('changed_known')
        row_table.append([site,c,total('all_changed'),total('changed_quiet'),total('changed_busy'),total('changed_missing'),
             *[f"{total(a+'_gain'):+.3f}" if n else '—' for a in POLICIES]])
        for (_,_,_),seq in groupby(v,lambda z:(z['served'],z['features'],z['offsets'])):
            run=list(seq);first,last=run[0],run[-1]
            label=first['served'] if not first['features'] else first['features']
            service_table.append([site,c,first['month']+'–'+last['month'],label+' ('+first['offsets']+')',
                     first['installed_role'] or 'initial',sum(r['hourly_common_binding'] for r in run),
                     sum(r['subset_common_binding'] for r in run)])
    return ['# Where protection changed an issued forecast',
        'In the new Broadway window the learner installed one global log-odds refit on each feedback clock. No proposed split entered service. From September through December 2020, each refit changed 2,927 hourly forecasts. September, October and November supplied 96, 144 and 215 changed audit hours respectively, all without counter readings. All 96 measured disagreements occurred in December, and every one was quiet. The positive measured primary gain of 0.158 nats comes from different degrees of protection on this single global correction. The sharp full-audit interval, −13.487 to +0.304 nats, includes both signs. [Original casewise–uniform score and sharp missing bounds](broadway_2019/results.json) · [Monthly path and class evidence](field_paths.csv)',
        '## Gains on changed audit hours',
        'A gain is bank minus issued Bernoulli log loss in nats on the same observed hours with raw growth different from the bank. Positive values favor the indicated policy. Hours where growth equalled the bank added exactly zero to all full-audit contrasts. A dash means the reached set had zero observations.',
        table(['Site','Clock','Changed, all hours','Audit quiet','Audit busy','Audit missing','Raw growth','Uniform','Casewise','Common hourly','Common subset'],row_table),
        '## What entered service',
        'Offsets below are additive log odds relative to the live bank. T installs the proposed structure and R refits the existing topology. For the Fremont pair the four offsets follow 00, 01, 10, 11 for hour≥19 and weekday. Binding counts are monthly **issuances** where the maximum feasible common weight was below one. A structural review opens less often. In each nonneutral service span shown, both common caps bound on every issue. In each neutral span, both used the full common weight.',
        table(['Site','Clock','First–last monthly issue','Served log-odds correction','Entry','Hourly roots binding','Subset roots binding'],service_table),
        'At new Broadway the delayed refit qualified on 1,776 released observations, including 23 busy, and the prompt refit on 1,176 including 11 busy. The final reviews each qualified another global refit on 648 released December readings, all quiet. The terminal closure left zero later issues. These confirmation readings are separate from the 96 withheld December observations used for evaluation. The earlier Broadway replay stayed neutral on both clocks for all 24 scored months. There were no changed hours there, so whole-audit gains were exactly zero. [Fresh native reviews](broadway_2019/native/issues.jsonl.gz) · [Earlier Broadway reviews](../../round_25/evaluation/broadway/MECHANISM.md)',
        'Delayed Fremont is the previously studied adverse path that motivated protection. Its hour≥19 by weekday split passed confirmation on 2,156 released observations and entered service in June 2015. The same pair received newly fitted coefficients in November 2015 and served through December 2016. The original split lost 65.727 nats to the bank on 960 changed audit hours. Its refit lost another 34.587 on 2,903. Prompt Fremont remained neutral through August 2016 and then served a positive global refit. These transfers describe the behavior of protection on known paths. Only delayed Fremont supplies measured service from a genuinely grown pair. [Historical Fremont service evidence](../../round_25/evaluation/fremont/MECHANISM.md) · [Registered distinction between transfers and the new window](PROTOCOL.md)',
        'The fresh cohort has direct end-to-end wall/CPU and allocation measurements for a standalone calendar, bank, residual learner and each issuing rule. Historical transfer costs combine the original R25 learner measurements and separately timed transforms on its archived forecasts. The six paths above were read from existing original issue, work, exposure and risk ledgers. Each issued gain reconciles by month, by quiet/busy class and over the complete scored window. [Fresh integrated measurements](broadway_2019/full_standalone.json) · [Earlier Broadway component prices](broadway_2017/transform_costs.json) · [Fremont component prices](fremont_2015/transform_costs.json)']


if __name__=='__main__':
    rows=[r for s in SITES for r in extract(s)]
    with (HERE/'field_paths.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
    (HERE/'FIELD_PATHS.md').write_text('\n\n'.join(report(rows))+'\n')
