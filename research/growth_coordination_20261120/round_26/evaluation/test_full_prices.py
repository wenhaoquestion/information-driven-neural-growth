"""Exercise the four pricing paths on artificial expanding and neutral forecast vectors."""
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import numpy as np

import full_price_worker as f

def fake_bank(t):
    q=np.array([.25,.6,.25])
    return SimpleNamespace(a_probabilities=q,probabilities=np.column_stack(((1-q)*.4,q*.4,(1-q)*.6,q*.6)))

def original(head,t,bank,bits):
    p=bank.a_probabilities.copy() if t<24 else np.array([.8,.02,.25])
    return SimpleNamespace(a_probabilities=p,probabilities=np.column_stack(((1-p)*.4,p*.4,(1-p)*.6,p*.6)))

def fake_work():
    cal={'peak_numeric_bytes':16}
    bank={'peak_state_array_bytes':12}
    head={'peak_state_array_bytes':24,'peak_state_with_certificate_bytes':33}
    return dict(calendars={'base':cal},native={},arms={'domain_direct':head},shared_bank={'bank':bank,'calendar':cal})

def expectations():
    blocks=[]
    for t in range(48):
        bank=fake_bank(t);grow=original(None,t,bank,None)
        z=dict(bank=f.native.stream_hash(bank.probabilities,bank.a_probabilities),domain_direct=f.native.stream_hash(grow.probabilities,grow.a_probabilities),protected={})
        for a in f.ARMS:
            r=f.issue_arm(f.MODES[a],bank.a_probabilities,grow.a_probabilities,joint=bank.probabilities)
            z['protected'][a]=dict(sha256=f.native.stream_hash(r.probabilities,r.a_probabilities),order_sha256=r.order_sha256,work=dict(r.work))
        blocks.append(z)
    return dict(issues={c:blocks for c in f.CLOCKS},terminal_work={c:fake_work() for c in f.CLOCKS})

def fixture_replay(site,c,source,grid,selected,trace=False):
    assert selected==['domain_direct']
    m=f.native.Meter(trace)
    for t in range(48):
        phase='warm_issue' if t<24 else ('cut_issue' if t==24 else 'scored_issue')
        bank=m.call('bank',phase,fake_bank,t)
        r=m.call('residual',phase,f.native.issue,None,t,bank,None)
        m.call('calendar','scored_release',lambda:None)
        f.native.stream_hash(r.probabilities,r.a_probabilities)
    return fake_work(),m


class FullPrices(unittest.TestCase):
    def test_independent_policies_and_replay(self):
        exp=expectations()
        with patch.object(f.native,'issue',original),patch.object(f.native,'replay',fixture_replay):
            output=f.price(SimpleNamespace(warm=72,scored=72),Path('/fixture'),exp)
        for c in f.CLOCKS:
            for a in f.ARMS:
                row=output['clocks'][c][a]
                self.assertEqual(row['scored_sign_counts'],dict(direction_up=24,direction_down=24,unchanged=24))
                self.assertEqual(len(row['passes_ns']),3)
                self.assertEqual(len(row['passes_cpu_ns']),3)
                self.assertGreater(row['trace']['total_traced_bytes'],0)
                self.assertEqual(row['verified_issued_rows'],144)
                self.assertEqual(row['native_component_peak_sum_bytes'],52)

    def test_wrong_committed_growth_is_rejected_and_original_restored(self):
        exp=expectations()['issues']['delayed']
        exp[0]['domain_direct']='x'
        with patch.object(f.native,'issue',original):
            session=f.CheckedIssue('uniform',exp)
            with self.assertRaises(AssertionError):
                with session.installed():
                    r=f.native.issue(None,0,fake_bank(0),None)
                    f.native.stream_hash(r.probabilities,r.a_probabilities)
            self.assertIs(f.native.issue,original)


if __name__=='__main__':
    unittest.main()
