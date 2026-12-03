"""Single-policy, live calendar/bank/growth/transform replay on the authorized feedback tape."""
import argparse
from collections import Counter
from contextlib import contextmanager
import gc
import hashlib
import json
from pathlib import Path
from statistics import median
import sys
import tracemalloc
import numpy as np

from field_transform import ARMS, MODES, issue_arm
from native_worker import SITE, native

CLOCKS = ('delayed','prompt')


class CheckedIssue:
    """Time the integrated call and check its original inputs and outputs outside the timer."""

    def __init__(self, arm, expected):
        self.arm = arm
        self.expected = expected
        self.native_issue = native.issue
        self.hash = native.stream_hash
        self.current = None
        self.issues = []

    def issue(self, head, t, bank, bits):
        assert self.current is None
        grow = self.native_issue(head, t, bank, bits)
        result = issue_arm(MODES[self.arm], bank.a_probabilities, grow.a_probabilities,
                           joint=bank.probabilities)
        self.current = (t, bank, grow, result)
        return result

    def verify_hash(self, joint, marginal):
        t, bank, grow, result = self.current
        assert len(self.issues) == t and joint is result.probabilities and marginal is result.a_probabilities
        expected = self.expected[t]
        assert self.hash(bank.probabilities,bank.a_probabilities) == expected['bank']
        assert self.hash(grow.probabilities,grow.a_probabilities) == expected['domain_direct']
        digest = self.hash(joint,marginal)
        assert digest == expected['protected'][self.arm]['sha256']
        assert dict(result.work) == expected['protected'][self.arm]['work']
        assert result.order_sha256 == expected['protected'][self.arm]['order_sha256']
        q=bank.a_probabilities
        direction=np.sign(marginal-q)
        np.testing.assert_array_equal(np.sign(result.excess_zero), direction)
        np.testing.assert_array_equal(np.sign(result.excess_one), -direction)
        self.issues.append(dict(issue=t,rows=len(q),protected_sha256=digest,order_sha256=result.order_sha256,
                                direction_up=int(np.count_nonzero(direction>0)), direction_down=int(np.count_nonzero(direction<0)),
                                unchanged=int(np.count_nonzero(direction==0)), work=dict(result.work)))
        self.current = None
        return digest

    @contextmanager
    def installed(self):
        originals=native.issue,native.stream_hash
        native.issue,native.stream_hash=self.issue,self.verify_hash
        try:
            yield
        finally:
            native.issue,native.stream_hash=originals


def sum_parts(parts):
    values = Counter()
    for times in parts.values():
        values.update(times)
    return {**parts,'standalone':dict(values)}


def price(grid, feedback, expected):
    clocks={}
    for clock in CLOCKS:
        result={a:dict(passes_ns=[],passes_cpu_ns=[]) for a in ARMS}
        for rep in range(4):
            order=ARMS[rep:]+ARMS[:rep]
            for arm in order:
                session=CheckedIssue(arm,expected['issues'][clock])
                traced=rep==3
                if traced:
                    gc.collect()
                    tracemalloc.start()
                try:
                    with session.installed():
                        work,meter=native.replay(SITE,clock,feedback,grid,['domain_direct'],trace=traced)
                finally:
                    if traced:
                        tracemalloc.stop()
                assert session.current is None and len(session.issues)==native.BLOCKS
                assert native.packed(work)==native.packed(expected['terminal_work'][clock])
                rec=result[arm]
                if rep==0:
                    rec['verified_issues']=session.issues
                else:
                    assert rec['verified_issues']==session.issues
                if not traced:
                    rec['passes_ns'].append(sum_parts(meter.elapsed))
                    rec['passes_cpu_ns'].append(sum_parts(meter.cpu))
                else:
                    rec['trace']=dict(meter.peaks)
                    for key,series in (('wall','passes_ns'),('cpu','passes_cpu_ns')):
                        for name,phases in (('issue',('cut_issue','scored_issue')),('release',('scored_release','terminal_release'))):
                            observations=[sum(v['standalone'].get(k,0) for k in phases) for v in rec[series]]
                            rec[key+'_'+name+'_us_per_hour']=median(observations)/(1000*grid.scored)
                    head=work['arms']['domain_direct'];bank=work['shared_bank']['bank'];cal=work['calendars']['base']
                    rec['native_work_sha256']=hashlib.sha256(native.packed(work).encode()).hexdigest()
                    rec['numeric_peaks']=dict(calendar=cal['peak_numeric_bytes'],bank=bank['peak_state_array_bytes'],
                         residual=head['peak_state_array_bytes'],residual_with_certificate=head['peak_state_with_certificate_bytes'],
                         transformed_retained_between_issues=0)
                    rec['transform_peak_output_bytes']=max(row['work']['returned_array_bytes'] for row in session.issues)
                    rec['verified_issued_rows']=sum(row['rows'] for row in session.issues)
                    rec['native_component_peak_sum_bytes']=sum(rec['numeric_peaks'][k] for k in ('calendar','bank','residual'))
                    rec['scored_sign_counts']={k:sum(row[k] for row in session.issues[native.WARM:]) for k in ('direction_up','direction_down','unchanged')}
        clocks[clock]=result
    return dict(site=SITE,clocks=clocks,issued_rows_per_clock=grid.warm+grid.scored,
                intended_scored_hours=grid.scored,terminal_work=expected['terminal_work'],
                components=['quarter calendar','updating bank','domain-aware direct residual','one protected issuing rule'],
                scope='Three rotated wall/CPU passes and one separately traced pass for each arm and clock. Each call starts from the first warm hour. Residual issue time includes the live growth issue, the protected joint/marginal and its risk certificate. Release updates the original native models. Work, output digest, binary signs and whole terminal accounting are checked after the timed calls. No pricing pass fits retained transfer sites. Standalone elapsed values sum measured model calls, including the first scored issue and the final due releases. Parsing, hashing and post-issue checks are outside timed calls. Traced peaks are maximum Python-visible allocations observed at a model call, including in-process expectation and replay bookkeeping insofar as allocated after tracing started. Native peak sums are component upper bounds. They do not equal allocator peaks. Native work is stored once per clock. The stateless transform returns the per-issue work in verified_issues.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,required=True)
    p.add_argument('--expectations',type=Path,required=True)
    p.add_argument('--output-dir',type=Path,required=True)
    args=p.parse_args()
    answer=price(native.Grid(SITE), args.source/'feedback.csv.gz', json.loads(args.expectations.read_bytes()))
    native.write_json(args.output_dir/'full_prices.json', json.loads(native.packed(answer)))
