"""Sharp retrospective A-only schedule bounds on the six issued R26 field paths."""
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from functools import lru_cache
import gzip
from hashlib import sha256
from itertools import groupby, product
import json
import math
from pathlib import Path


CHECKS = Path(__file__).resolve().parent
EVAL = CHECKS.parent / 'evaluation'
PRIOR = CHECKS.parent.parent / 'round_25' / 'evaluation'
SITES = ('broadway_2019', 'broadway_2017', 'fremont_2015')
SALT = 'BGT-R15-allocation-v1'


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def rows(path):
    with gzip.open(path, 'rt', newline='') as stream:
        yield from csv.DictReader(stream)


@lru_cache(maxsize=None)
def endpoint(q, g):
    """Farthest legal binary64 value in the candidate's direction."""
    assert 0 < q < 1 and 0 < g < 1
    base, grown = Fraction(q), Fraction(g)
    left, right = 20*base/21, (1+20*base)/21
    bound = max(left, min(grown, right))
    issued = float(bound)
    if not left <= Fraction(issued) <= right:
        issued = math.nextafter(issued, q)
    assert min(q, g) <= issued <= max(q, g) and left <= Fraction(issued) <= right
    if issued != g:
        assert not left <= Fraction(math.nextafter(issued, g)) <= right
    return issued


def top(scores, priority, k):
    return sorted(range(len(scores)), key=lambda i: (-scores[i], priority[i]))[:k]


def bounds(q, cap, priority, k, labels):
    """Return sharp cardinalities and common-label hit contrasts over an independent box."""
    n = len(q)
    assert n == len(cap) == len(priority) == len(labels) and len(set(priority)) == n and 0 <= k <= n
    assert all(y in (0, 1, None) for y in labels)
    lo = list(map(min, q, cap)); hi = list(map(max, q, cap))
    bank, case = set(top(q, priority, k)), set(top(cap, priority, k))
    def favor(group):
        return set(top([hi[i] if i in group else lo[i] for i in range(n)], priority, k))

    all_ids = set(range(n))
    def difference(chosen, busy):
        return len(chosen & busy) - len(bank & busy)

    known_busy = {i for i, y in enumerate(labels) if y == 1}
    missing = {i for i, y in enumerate(labels) if y is None}
    busy_min, busy_max = known_busy | (missing & bank), known_busy | (missing - bank)
    least, most = favor(all_ids - busy_min), favor(busy_max)
    bank_favored, outside_favored = favor(bank), favor(all_ids - bank)

    # Lower and upper keys are sorted separately; exclude self from its worst possible rank.
    low_keys = [(-lo[i], priority[i]) for i in range(n)]
    high_keys = [(-hi[i], priority[i]) for i in range(n)]
    low_order, high_order = sorted(low_keys), sorted(high_keys)
    possible = {i for i in range(n) if bisect_left(low_order, high_keys[i]) < k}
    forced = {i for i in range(n) if bisect_left(high_order, low_keys[i]) - (high_keys[i] < low_keys[i]) < k}
    assert forced <= bank <= possible and forced <= case <= possible
    assert len(bank_favored - bank) == 0
    out = dict(rows=n, quota=k, known_A=n-len(missing), bank_known_hits=len(bank & known_busy),
               bank_unknown=len(bank & missing), casewise_known_hits=len(case & known_busy), casewise_unknown=len(case & missing),
               actual_exchanges=len(case - bank), min_exchanges=len(bank_favored - bank), max_exchanges=len(outside_favored - bank),
               actual_known_hit_gain=difference(case, known_busy), actual_hit_low=difference(case, busy_min), actual_hit_high=difference(case, busy_max),
               min_hit_gain=difference(least, busy_min), max_hit_gain=difference(most, busy_max),
               min_known_hit_gain=difference(favor(all_ids - known_busy), known_busy), max_known_hit_gain=difference(favor(known_busy), known_busy),
               forced=len(forced), possible=len(possible), possible_outside_bank=len(possible - bank), replaceable_bank=len(bank - forced),
               missing_variable_members=len(missing & (possible - forced)))
    assert out['min_hit_gain'] <= out['actual_hit_low'] <= out['actual_known_hit_gain'] <= out['actual_hit_high'] <= out['max_hit_gain']
    assert out['min_known_hit_gain'] <= out['actual_known_hit_gain'] <= out['max_known_hit_gain']
    return out, forced, possible


def fixture():
    # Exhaust each box over a full tie grid, including every endpoint and interior grid value;
    # independently enumerate every common binary completion for every partial observation.
    levels = [.5]
    for _ in range(3):
        levels.append(math.nextafter(levels[-1], 1.))
    # Adjacent floats make these grids the entire reachable binary64 boxes.
    cases = [([0, 2, 2, 2], [3, 1, 2, 0], [2, 0, 3, 1]),
             ([1, 1, 1], [1, 1, 1], [2, 0, 1]),
             ([2, 0, 1, 2], [0, 2, 2, 1], [0, 1, 2, 3])]
    checked, assignments = 0, 0
    for start, end, priority in cases:
        q, cap = [[levels[i] for i in ids] for ids in (start, end)]
        assert [endpoint(x, y) for x, y in zip(q, cap)] == cap
        axes = [levels[min(x,y):max(x,y)+1] for x, y in zip(start, end)]
        assignments += math.prod(map(len, axes))
        for k in range(len(q)+1):
            plans = {frozenset(top(scores, priority, k)) for scores in product(*axes)}
            bank = set(top(q, priority, k))
            for labels in product((None, 0, 1), repeat=len(q)):
                b, forced, possible = bounds(q, cap, priority, k, labels)
                low, high = math.inf, -math.inf
                known = {i for i, label in enumerate(labels) if label == 1}
                known_gains = [len(plan & known)-len(bank & known) for plan in plans]
                for ys in product(*[(0, 1) if y is None else (y,) for y in labels]):
                    busy = {i for i, y in enumerate(ys) if y}
                    gain = [len(plan & busy)-len(bank & busy) for plan in plans]
                    low, high = min(low, min(gain)), max(high, max(gain))
                exchanges = [len(plan - bank) for plan in plans]
                assert (b['min_exchanges'], b['max_exchanges']) == (min(exchanges), max(exchanges))
                assert (b['min_hit_gain'], b['max_hit_gain']) == (low, high)
                assert (b['min_known_hit_gain'], b['max_known_hit_gain']) == (min(known_gains), max(known_gains))
                assert forced == frozenset.intersection(*plans) and possible == frozenset.union(*plans)
                checked += 1
    return dict(panels=len(cases), distinct_score_assignments_across_panels=assignments,
                quota_label_configurations=checked, exact_ties=True, tested_empty_and_full_quotas=True, consecutive_binary64_grid=True)


def official_schedules(path):
    archive = defaultdict(list)
    for r in rows(path):
        if r['design'] == 'a' and r['arm'] in ('bank', 'casewise'):
            data = archive[r['clock'], r['month'], r['arm']]
            assert int(r['rank']) == len(data)+1
            data.append((r['timestamp'], r['direction'], r['tie_sha256'], float(r['objective_p']), r['observed_hit']))
    return archive


def field(name):
    fresh = name == 'broadway_2019'
    site = name.split('_')[0]
    field_id = 'nb' if site == 'broadway' else 'fremont_bridge_sb'
    output = EVAL/name
    native = (output/'native' if fresh else PRIOR/site)/'panels.csv.gz'
    transformed = output/'transformed.csv.gz'
    assessments = (EVAL if fresh else PRIOR)/'source'/site/'assessment.csv.gz'
    scheduled = output/'schedules.csv.gz'
    files = {f.name: digest(f) for f in (native, transformed, assessments, scheduled)}
    receipt = json.loads((output/'transform_receipt.json').read_bytes())
    assert receipt['status']=='passed' and files[native.name] == receipt['native_panel_sha256']
    assert files[transformed.name] == receipt['sha256'][transformed.name]
    assert files[scheduled.name] == json.loads((output/'results.json').read_bytes())['artifacts'][scheduled.name]['sha256']
    if fresh:
        checksum = json.loads((EVAL/'source/source_verification.json').read_bytes())['tape_sha256'][assessments.name]
    else:
        checksum = json.loads((EVAL/'source/transfers.json').read_bytes())[site]['source'][assessments.name]['sha256']
    assert files[assessments.name] == checksum
    original_plans = official_schedules(scheduled)
    label = {r['timestamp']: (int(r[field_id]) if r[field_id] else None) for r in rows(assessments)}
    by_clock = defaultdict(dict)
    membership = defaultdict(dict)
    def panels(path):
        return groupby(rows(path), lambda r: (r['phase'], r['clock'], r['block'], r['month']))
    verified = 0
    for (nk, raw), (tk, wrap) in zip(panels(native), panels(transformed), strict=True):
        assert nk == tk
        phase, clock, block, month = nk
        if phase == 'warm':
            assert int(block) < 24
            continue
        assert phase == 'scored' and int(block) >= 24
        stamps, q, g, cap = [], [], [], []
        for r, w in zip(raw, wrap, strict=True):
            assert r['timestamp'] == w['timestamp'] and r['timestamp'][:7] == month
            stamps.append(r['timestamp']); q.append(float(r['m_bank'])); g.append(float(r['m_domain_direct']))
            cap.append(float(w['m_casewise']))
        assert len(set(stamps))==len(stamps) and [endpoint(x,y) for x,y in zip(q,g)] == cap
        tie = [sha256(f'{SALT}|{ts}|{field_id}'.encode()).hexdigest() for ts in stamps]
        priority = [(t,ts,field_id) for t,ts in zip(tie,stamps)]
        labels = [label[ts] for ts in stamps]
        k = len(stamps)//10
        for arm, scores in [('bank', q), ('casewise', cap)]:
            expected = original_plans.pop((clock, month, arm))
            rebuilt = [(stamps[i], field_id, tie[i], scores[i], '' if labels[i] is None else str(labels[i])) for i in top(scores, priority, k)]
            assert rebuilt == expected, (name,clock,month,arm,next(((a,b) for a,b in zip(rebuilt,expected) if a!=b),None))
            verified += len(rebuilt)
        b, forced, possible = bounds(q, cap, priority, k, labels)
        bank = set(top(q, priority, k))
        membership[clock][month] = dict(replaceable_bank_rows=sorted(bank-forced),
                                         possible_outside_bank_rows=sorted(possible-bank))
        b.update(grown_differs=sum(x!=y for x,y in zip(q,g)), movable_scores=sum(x!=y for x,y in zip(q,cap)))
        assert month not in by_clock[clock]
        by_clock[clock][month] = b
    assert len(original_plans)==0 and set(by_clock)=={'prompt','delayed'} and all(len(months)==24 for months in by_clock.values())
    totals = {}
    for clock, issues in by_clock.items():
        counts = Counter()
        for values in issues.values():
            counts.update(values)
        totals[clock] = dict(**counts, months=len(issues), months_possible_exchange=sum(r['max_exchanges']>0 for r in issues.values()),
                             months_actual_exchange=sum(r['actual_exchanges']>0 for r in issues.values()),
                             months_movable=sum(r['movable_scores']>0 for r in issues.values()))
    return dict(source_sha256=files, original_ranked_assignments_verified=verified, totals=totals, issues=by_clock, membership_zero_based_native_issue_rows=membership)


if __name__ == '__main__':
    checks = fixture()
    data = {name: field(name) for name in SITES}
    document = dict(status='retrospective_after_measured_R26_primary', objective='A-only, all intended issue hours, separate clocks and sites',
                    script_sha256=digest(Path(__file__)), fixture=checks, sites=data)
    Path(__file__).with_suffix('.json').write_text(json.dumps(document, indent=2)+'\n')
    for name, s in data.items():
        for clock, t in s['totals'].items():
            print(name, clock, t)
