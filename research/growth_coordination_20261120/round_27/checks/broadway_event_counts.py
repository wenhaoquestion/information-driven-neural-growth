"""Read the settled historical rows already used by R26; no R27 policy or outcomes are fetched."""
import csv
import gzip
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVAL = HERE.parents[1]/'round_26/evaluation'
SOURCE = EVAL/'source/broadway'
NATIVE = EVAL/'broadway_2019/native'


def sha(path):
    with path.open('rb') as data:
        return hashlib.file_digest(data, 'sha256').hexdigest()


def zero_count(rates):
    return dict(mean_busy=math.fsum(rates),
                independent_probability_all_quiet=math.exp(math.fsum(math.log1p(-p) for p in rates)),
                any_dependence_probability_all_quiet=[max(0.,1-math.fsum(rates)),1-max(rates)])


def run():
    files = [SOURCE/'assessment.csv.gz', SOURCE/'day_mask.csv', NATIVE/'panels.csv.gz']
    hashes = {f.name:sha(f) for f in files}
    assert hashes['panels.csv.gz']==json.loads((NATIVE/'execution_receipt.json').read_bytes())['sha256']['panels.csv.gz']
    with gzip.open(files[0],'rt') as f:
        labels = {r['timestamp']:r['nb'] for r in csv.DictReader(f)}
    with files[1].open() as f:
        audit = {r['date'] for r in csv.DictReader(f) if r['A_held_out']=='1'}
    rows = defaultdict(list)
    with gzip.open(files[2],'rt') as f:
        for r in csv.DictReader(f):
            t = r['timestamp']
            if int(r['block']) < 24 or t[:10] not in audit:
                continue
            q, g = float(r['m_bank']), float(r['m_domain_direct'])
            if q != g:
                rows[r['clock']].append((t,labels[t],q,g))
    results = {}
    for clock in ('delayed','prompt'):
        measured = [r for r in rows[clock] if r[1]!='']
        assert len(rows[clock])==551 and len(measured)==96
        assert all(r[1]=='0' and r[0][:7]=='2020-12' for r in measured)
        bank = zero_count([r[2] for r in measured])
        grower = zero_count([r[3] for r in measured])
        results[clock] = dict(measured=len(measured), busy=0, missing=551-len(measured),
                              audit_dates=sorted({r[0][:10] for r in measured}),
                              bank=bank, grower=grower,
                              independent_quiet_likelihood_ratio_grower_to_bank=
                              grower['independent_probability_all_quiet']/bank['independent_probability_all_quiet'])
    return dict(sources=hashes, clocks=results)


if __name__=='__main__':
    contents = json.dumps(run(),indent=2,allow_nan=False)+'\n'
    (HERE/'broadway_event_counts.json').write_text(contents)
    print(contents)
