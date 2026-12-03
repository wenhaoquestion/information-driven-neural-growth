"""Independent binary-outcome oracle. No native model or study imports."""
import importlib.util
import itertools
import json
import math
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
OLD = HERE.parents[1] / 'round_17/prototype/amplitude_fixture.py'
spec = importlib.util.spec_from_file_location('original_amplitude_fixture', OLD)
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)

WRAPPERS = ('half', 'protected_small', 'protected', 'protected_large', 'no_reinvest', 'bayes')
BUDGETS = {'protected_small': .01, 'protected': .05, 'protected_large': .20, 'no_reinvest': .05}
# Explicit pre-release inputs, with unobserved outcomes, variable panel lengths, and both signs of gain.
PANELS = (
    ((.3, .7), (.3, .7), (1, 0)),
    ((.6,), (.6,), (0,)),
    ((.22, .75, .50), (.82, .15, .93), (1, 0, 1)),
    ((.09, .88), (.88, .11), (0, None)),
    ((.46, .28, .52), (.97, .81, .07), (None, None, None)),
    ((.80, .46), (.07, .79), (0, 1)),
    ((.15, .82), (.95, .16), (0, 1)),
    ((.65,), (.25,), (None,)),
    ((.60, .35), (.60, .35), (1, None)),
)
WARM, M = 2, 3


def log_ratios(r, p, x):
    """Log likelihood ratios of issued mixture to reference under outcome 0 or 1."""
    r = np.asarray(r, float)
    delta = (np.asarray(p, float)-r)*x
    return np.stack((np.log1p(-delta/(1-r)), np.log1p(delta/r)), axis=-1)


def price(r, p, x):
    return -np.min(log_ratios(r, p, x), axis=-1)


def root(r, p, available):
    """Maximize exposure; bisect to adjacent representable floats or exact full exposure."""
    def cost(x):
        return float(np.sum(price(r, p, x)))
    if cost(1.) <= available:return 1.
    if available <= 0.:return 0.
    lo, hi = 0., 1.
    for _ in range(1075):
        mid = (lo+hi)/2
        if mid in (lo, hi):break
        if cost(mid) <= available:lo = mid
        else:hi = mid
    return lo


def lane_weight(score):
    return 1/(1+math.exp(-score)) if score >= 0 else math.exp(score)/(1+math.exp(score))


class Auditor:
    """Chronology accounting with cash calculated from closed positions and held cost from open ones."""
    def __init__(self, mode, delay, max_cases, budget=None):
        self.mode, self.delay, self.M = mode, delay, max_cases
        self.B = BUDGETS.get(mode, 0.)*max_cases if budget is None else budget
        self.cash = self.B
        self.open = {}
        self.closed = []
        self.scores = np.zeros(delay)
        self.realized = self.missing = self.pessimistic = 0.
        self.bayes_slack = np.zeros(delay)
        self.expert_loss = np.zeros((delay, 2))
        self.lane_loss = np.zeros(delay)
    def held(self):return sum(float(v[4].sum()) for v in self.open.values())
    def issue(self, t, r, p):
        r, p = np.asarray(r, float), np.asarray(p, float)
        available = (self.cash-self.held())/2
        if self.mode == 'half':x = .5
        elif self.mode == 'bayes':x = lane_weight(self.scores[t % self.delay])
        else:x = root(r, p, max(0., available))
        m = r+(p-r)*x
        gains = log_ratios(r, p, x)
        row = -np.min(gains, axis=-1)
        self.open[t] = (r.copy(), p.copy(), m.copy(), gains, row)
        return x, m, row
    def release(self, t, labels):
        r, p, m, gains, row = self.open.pop(t)
        y = np.asarray(labels, float)
        valid = np.isin(y, (0., 1.))
        realized = float(gains[np.where(valid)[0], y[valid].astype(int)].sum())
        missing = float(row[~valid].sum())
        gain = realized-missing
        self.closed.append((gains, y.copy()))
        self.realized += realized
        self.missing += missing
        self.pessimistic += gain
        if self.mode in BUDGETS:self.cash += min(0., gain) if self.mode == 'no_reinvest' else gain
        if self.mode == 'bayes':
            lane = t % self.delay
            def ll(x): return np.log(np.where(y[valid], x[valid], 1-x[valid])).sum()
            pair = np.array([ll(r), ll(p)])
            old = self.expert_loss[lane].copy()
            self.expert_loss[lane] -= pair
            self.lane_loss[lane] -= ll(m)
            self.scores[lane] += (pair[1]-pair[0])/self.M
            potential = -self.M*(np.logaddexp.reduce(-self.expert_loss[lane]/self.M)-math.log(2))
            previous = -self.M*(np.logaddexp.reduce(-old/self.M)-math.log(2))
            gap = potential-previous+ll(m)
            assert gap >= -3e-10,(t, gap)
            self.bayes_slack[lane] += gap
            assert self.lane_loss[lane] <= min(self.expert_loss[lane])+self.M*math.log(2)+2e-9
        return realized, missing, gain
    def prefix(self):
        return self.pessimistic-self.held()
    def enumerate_prefix(self):
        """Enumerate every unknown binary label on served predictions, specified valid labels fixed."""
        fixed = 0.; choices = []
        for gains, y in self.closed:
            for row, label in zip(gains, y, strict=True):
                if label in (0., 1.):fixed += row[int(label)]
                else:choices.append(row)
        choices += [row for _, _, _, gains, _ in self.open.values() for row in gains]
        smallest = min(fixed+sum(row[z] for row,z in zip(choices,completion,strict=True))
                       for completion in itertools.product((0,1),repeat=len(choices)))
        assert abs(smallest-self.prefix()) < 2e-12
        return float(smallest), 2**len(choices)


class WarmOracle(old.Oracle):
    def cut(self):
        super().cut()
        self.S = self.rank(warm=True)[0]


def fixture():
    doc = {'max_cases':M,'warm_blocks':WARM,'inputs':PANELS,'clocks':{}}
    for d in (2,1):
        paths = {}
        for mode in WRAPPERS:
            oracle = Auditor(mode, d, M)
            trace = []
            for op,t,tail in old.schedule(len(PANELS),d):
                r,p,y = PANELS[t]
                if op == 'issue':
                    x,m,row = oracle.issue(t,r,p)
                    e = dict(issue=t,x=x,m=m.tolist(),row=row.tolist())
                else:
                    v,miss,g = oracle.release(t,y)
                    e = dict(release=t,terminal=tail,valid_gain=v,missing_charge=miss,gain=g)
                worst, n = oracle.enumerate_prefix()
                e.update(worst_completion_gain=worst,completions=n)
                if mode in BUDGETS:
                    e.update(C=oracle.cash,E=oracle.held())
                    assert worst >= -oracle.B-1e-12
                trace.append(e)
            paths[mode]=trace
        doc['clocks'][str(d)]=paths
    return doc


if __name__ == '__main__':
    (HERE/'budget_fixture.json').write_text(json.dumps(fixture(),separators=(',',':'),allow_nan=False)+'\n')
