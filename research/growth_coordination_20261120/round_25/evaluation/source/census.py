"""Publish verified observation-only census dated before either registered field deployment."""
from issue_grid import *

def main():
    now=datetime.now(timezone.utc).isoformat()
    if (HERE/'census.json').exists():now=json.loads((HERE/'census.json').read_bytes())['published_utc']
    census=dict(published_utc=now,stage='Source coverage only; no numerical R25 learner has issued for either site.',
               source_lock_sha256=LOCK,evaluation_sha256=sha((HERE.parent/'protocol_lock.json').read_bytes()),
               source_verification_sha256=sha((HERE/'source_verification.json').read_bytes()),sites={})
    lines=['# Field source census before numerical issuance','',f'Published {now}. Broadway has 4,150 valid A readings among 4,151 intended audit hours. Its 87 busy audit hours are 2.10% of the valid sample. The previously measured Fremont window has 4,775 valid audit readings and 2,574 busy. These are different sites and observation periods. [Source registration](PROTOCOL.md) · [Census for every physical date and month](census.json) · [Independent checks](source_verification.json)','',
      '| Site | Year | Intended | Valid A / B | Busy A / B | Zero A / B | Released A / B | Held dates | Audit quiet / busy / missing |',
      '|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    for s in ('broadway','fremont'):
        dr=HERE/s;c=json.loads(gzip.decompress((dr/'coverage.json.gz').read_bytes()));receipt=json.loads((dr/'source_receipt.json').read_bytes())
        with (dr/'day_mask.csv').open() as f:masks=list(csv.DictReader(f))
        cols=sorted(c['periods']['phases']['warm'])
        census['sites'][s]=dict(resource=c['resource'],fields=c['fields'],original_http=receipt['response_http'],status=receipt['status'],original_raw_sha256=receipt['raw_response_sha256'],
           target_days=c['target_days'],audit_days=c['audit_days'],transport=c['transport'],columns=cols,period_values={g:{k:[v[c] for c in cols] for k,v in vals.items()} for g,vals in c['periods'].items()},
           files_sha256={k:sha((dr/k).read_bytes()) for k in ('source_receipt.json','day_mask.csv','feedback.csv.gz','assessment.csv.gz','coverage.json.gz','direction_runs.csv.gz')})
        for year,st in c['periods']['years'].items():
            pair=lambda k:f"{st['A_'+k]:,} / {st['B_'+k]:,}"
            days=sum(m['A_held_out']=='1' and m['date'].startswith(year) for m in masks)
            lines.append('| '+' | '.join([s.capitalize(),year,f"{st['intended']:,}",pair('valid'),pair('busy'),pair('zero'),pair('exposed'),str(days),
                                      ' / '.join(f"{st[k]:,}" for k in ('audit_quiet','audit_busy','audit_missing'))])+' |')
    lines+=['','## Broadway Cycle Track','',
     'A is the reported northbound bicycle count (`nb`), B the southbound count (`sb`). The counter recorded time and direction with two tube sensors. The City reports retirement due to hardware problems and subsequent quarterly counts. The registered 2015–18 historical hourly request returned HTTP 200 on its first attempt in 1.266 seconds. The response contained 35,064 rows and 1,365,621 bytes; the server reported November 12, 2021 as the last modification. [City field catalogue](https://api.us.socrata.com/api/catalog/v1?ids=j4vh-b42a&search_context=data.seattle.gov) · [Preserved original response](broadway/broadway_2015_2018.csv.gz) · [HTTP custody](broadway/source_receipt.json)','',
     'The one missing eligible hour occurred January 3, 2017 at 09:00 PST on a held-out date. Both direct count fields were invalid, so its A label can be quiet or busy for bounds. All other eligible hours have both direct readings. Every fully observed eligible combined field equals its two components; no mixed-resolution, duplicate or conflicting native hours appear in the original response. Warm 2015–16 contributes 17,540 eligible hours. Across 17,516 scored hours in 2017–18 there were 396 busy A and 442 busy B hours. Learners received 13,365 valid scored A, including 309 busy; every scored B was suppressed. [Audit date hashes](broadway/day_mask.csv) · [Monthly and daily reason totals](broadway/coverage.json.gz)','',
     'The native record contains 4,122 scored northbound zeros and 3,009 southbound zeros. The longest warm zero runs were 181 and 81 hours, respectively. During scoring the longest northbound zero run lasted 112 hours (July 12–17, 2018), and the southbound run lasted 116 hours (March 18–22, 2018). They remain recorded quiet labels under the registered rule; the archive alone cannot distinguish a period without riders from a counter outage. [Every missing and recorded-zero run](broadway/direction_runs.csv.gz) · [Separate assessment](broadway/assessment.csv.gz) · [First-due feedback tape](broadway/feedback.csv.gz)','',
     '## Fremont Bridge transfer','',
     'The 2013–16 Fremont archive, scored 2015–16, retains its original field IDs, audit-day key and release tape. Three simultaneous A/B missing hours fall on April 21, 2015 (11:00–13:00 PDT), outside the audit dates. Of the 17,540 scored hours, 17,537 are valid A, 9,312 are busy and 860 are recorded zeros. Held-out A includes 2,201 quiet and 2,574 busy across 199 dates. The original field metadata disagree about sidewalk assignments; the IDs refer to pathway counters. The verifier reread the preserved City bytes, compared every native output and rehashed both archived clock-specific bank input files. [Original site definitions and coverage](../../../round_23/evaluation/source/CENSUS.md) · [Transfer custody and original probability paths](fremont/source_receipt.json) · [Fremont day masks](fremont/day_mask.csv)','',
     'Each independent check used a physical UTC enumeration of the local clock, original CSV token validation, explicit 25-passage thresholding, source and release masks and all daily/monthly/annual/phase sums. Both four-year grids omit four nonexistent civil hours and both physical copies of four ambiguous civil hours. Every intended row is retained. Every unobserved direct direction has a missing reason, and both observed zeros and administrative withholding have their own counts. [Independent raw replay and checks](verify_source.py) · [Numerical census digest](census.sha256)']
    publish(HERE/'census.json',(json.dumps(census,separators=(',',':'),sort_keys=True)+'\n').encode())
    publish(HERE/'census.sha256',(sha((HERE/'census.json').read_bytes())+'  census.json\n').encode())
    publish(HERE/'CENSUS.md',('\n'.join(lines)+'\n').encode())
    files=[p for p in HERE.rglob('*') if p.is_file() and p.name!='implementation_lock.json' and '__pycache__' not in p.parts]+[HERE.parent/'protocol_lock.json']
    lock=dict(sealed_utc=now,census_sha256=sha((HERE/'census.json').read_bytes()),stage='Independent source processing and complete source census preceding first operational forecasts.',
              sha256={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in sorted(files)},registered_sha256=registered()['sha256'])
    publish(HERE/'implementation_lock.json',encoded(lock));print(sha((HERE/'implementation_lock.json').read_bytes()),lock['census_sha256'])

if __name__=='__main__':main()
