"""Short native examples of predictive equivalence and unsafe state keys."""
from math import log
from pathlib import Path
from types import SimpleNamespace
import sys

import numpy as np

ROUND = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROUND / 'prototype'))
import literal_replay as literal
from gate_head import WHOLE, INCREMENT, OFFSETS, ZERO, split_dispositions
from switch_head import SwitchHead
from gate_fixture import designed
sys.path.insert(0, str(ROUND.parent / 'round_22/evaluation'))
from direct_calendar import Calendar


def labels(a):
    return np.column_stack((a, np.full(len(a), -1))).astype(np.int8)


def topology(delay):
    x = np.tile([[0,0],[0,1],[1,0],[1,1]], (16,1)).astype(bool)
    q = np.full((len(x),4), .25)
    m = np.full(len(x), .5)
    length = 37
    tapes, paths = [], []
    for first in (0,1):
        feedback = []
        a, b = x[:,first], x[:,1-first]
        for t in range(length):
            y = a.copy()
            if t >= 8:
                y[~a] = b[~a]
            if t >= 16:
                y[a] = ~b[a]
            if t >= 26:
                low = ~x[:,0]
                y[low] = (np.arange(len(x))[low]//4)%2
            feedback.append(labels(y))
        # No assessment feedback is needed to exercise the state transition.
        tape = literal.Tape([q]*length,[m]*length,[x]*length,feedback,
                            [z[:,0] for z in feedback],[np.zeros(len(x),bool)]*length,[m]*length,0)
        paths.append(literal.replay(tape,delay,'G_prefix',length))
        tapes.append(tape)
    for t in range(16,length):
        assert np.array_equal(tapes[0].feedback[t],tapes[1].feedback[t])
    for path, first in zip(paths,(0,1)):
        tree, nominee = path.search[26]
        assert tree[1] == first and tree[2][0] == tree[3][0] == 1 and nominee is None
        assert all(path.scan[26][i] == tree for i in (0,1))  # A free search kept the incumbent.
    diffs = [np.max(np.abs(a-b)) for a,b in zip(paths[0].a,paths[1].a)]
    assert diffs[26] == 0  # All four feature settings occur.
    split = next(t for t in range(26,length) if diffs[t])
    move = next(t for t in range(26,length) if paths[0].scan[t] and paths[1].scan[t]
                and paths[0].scan[t][3:] == ('merge',) and paths[1].scan[t][3:] == ('refit',))
    assert (move,split) == {1:(30,31), 2:(32,34)}[delay]
    assert np.isclose(diffs[split], .2310585786300049)
    return move, split, diffs[split]


def outstanding(delay):
    x = np.repeat([[0],[1]],64,axis=0)
    q = np.full((128,4),.25)
    fit = np.r_[np.arange(64)<33,np.arange(64)<60]
    heads = [SwitchHead(1,'guarded',delay,0) for _ in range(2)]
    gains, roles, pending_rates = [], [], []
    for t in range(2*delay+1):
        panels = []
        for side, head in enumerate(heads):
            if t >= delay:
                row = head.release(t-delay,labels(fit if t-delay < delay else np.ones(128)))
                if t == 2*delay:
                    roles.append(row['review']['decision_role'])
                    gains.append(row['progress']['gain_ti'])
            xx = np.full_like(x,side) if t == delay else x
            panels.append(head.issue(t,q,xx))
            if t == 2*delay-1:
                pending_rates.append(head._pending[delay]['sa'][0])
        if t == 2*delay-1:
            left,right = heads
            assert left.tree == right.tree and left._review == right._review
            assert list(left._pending) == list(right._pending)
            assert left.learning_digest() != right.learning_digest()
            assert np.array_equal(panels[0].a_probabilities,panels[1].a_probabilities)
        if t == 2*delay:
            assert not np.array_equal(panels[0].a_probabilities,panels[1].a_probabilities)
    assert roles == ['P','T']
    assert np.allclose(pending_rates,[.5312093733737563,.8175744761936437])
    assert np.allclose(gains,[7.75016259107538,62.941939529880685])
    return pending_rates,gains,roles


def free_synchronization(delay):
    rows = designed('common',delay)
    warm = 18
    heads = [SwitchHead(1,mode,delay,warm) for mode in ('unguarded','guarded')]
    diverged = False
    sync = None
    residue = []
    digest_equal = {}
    for t in range(len(rows)+3):
        if t >= delay:
            y = rows[min(t-delay,len(rows)-1)][3]
            for head in heads:
                head.release(t-delay,y)
        if sync is None and diverged and heads[0].tree == heads[1].tree and all(h._review is None for h in heads):
            sync = t
            residue = [[(i,e['origin']) for i,e in h._pending.items()] for h in heads]
        if sync is not None:
            for head in heads:
                head.set_rule('guarded')
            digest_equal[t] = heads[0].learning_digest() == heads[1].learning_digest()
        q,m,x,_ = rows[min(t,len(rows)-1)]
        panels = [h.issue(t,q,x,m=m) for h in heads]
        diverged |= panels[0].tree != panels[1].tree
        if sync is not None:
            assert panels[0].tree == panels[1].tree
            assert panels[0].shadow_tree == panels[1].shadow_tree
            assert panels[0].review_origin == panels[1].review_origin
            np.testing.assert_array_equal(panels[0].a_probabilities,panels[1].a_probabilities)
            np.testing.assert_array_equal(panels[0].probabilities,panels[1].probabilities)
    assert sync == {1:23,2:26}[delay]
    if delay == 2:
        assert residue == [[(25,23)],[(25,None)]]
    assert digest_equal[sync] == (delay == 1)
    assert all(digest_equal[t] for t in digest_equal if t > sync)
    return sync,residue


def window_order():
    engine = SwitchHead(1,'guarded',1,0)._engine
    x = np.zeros((64,1),bool)
    raw = np.tile([.25,.25,.25,.25,.5],(64,1))
    def block(i,n):
        return i,raw,x,labels(np.arange(64)<n)
    def winner(rows):
        data = engine._training(rows,'a',False,engine._scored)
        ranking = engine._rank(5,ZERO,rows,data,('refit','split','merge'),engine._scored)
        return OFFSETS[ranking['winner_tree'][1]]
    updates = []
    for counts in ((64,0,32,32),(0,64,32,32)):
        history = [block(i,n) for i,n in enumerate(counts)]
        assert winner(history) == 0
        updates.append(winner(history[1:]+[block(4,32)]))
    assert updates == [-.5,.5]
    return updates


def calendar():
    heads = [Calendar('base') for _ in range(2)]
    def block(n):
        return SimpleNamespace(stamps=range(n),cells=np.zeros(n,dtype=np.int64),month_index=0)
    for head,n in zip(heads,(2,200)):
        head.issue(0,block(n))
        head.release(0,labels(np.arange(n)%2))
    a = [h.issue(1,block(1)).marginal.item() for h in heads]
    assert a == [.5,.5]
    for h in heads:
        h.release(1,labels([1]))
    after = [h.issue(2,block(1)).marginal.item() for h in heads]
    assert after[0] > after[1] > .5
    return after


def rounding_and_score():
    lower = np.nextafter(INCREMENT,0.)
    assert round(lower,10) == round(INCREMENT,10)
    roles = [split_dispositions(WHOLE,gain,WHOLE-gain)['guarded'] for gain in (lower,INCREMENT)]
    assert roles == ['I','T']
    # Same total observed cost, different class terms and forecasts.
    costs = np.array([[-log(1-p),-log(p)] for p in (.25,.75)])
    assert costs[0].sum() == costs[1].sum() and costs[0,0] != costs[1,0]
    return roles,costs.tolist()


if __name__ == '__main__':
    for lag in (1,2):
        print('lag',lag,'XOR merge/refit issue, first forecast difference issue and magnitude',topology(lag))
        print('lag',lag,'outstanding nominee rates, whole gains and decisions',outstanding(lag))
        print('lag',lag,'free-state synchronization issue and pending (issue,origin)',free_synchronization(lag))
    print('new grid offset after the same fifth panel and opposite first eviction',window_order())
    print('quarter calendar rates after equal original marginals and identical new label',calendar())
    print('rounded-boundary decisions and equal-total class costs',rounding_and_score())
