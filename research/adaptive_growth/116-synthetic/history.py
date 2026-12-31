"""Masked-history enumeration for the sealed decisions, without the planning kernel."""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from itertools import product

M = 32**128
UNIT = 1 << 224
PRIOR = (9, 7)
N, R, L = range(3)
LABELS = ("NN", "NR", "NL", "RR", "RL", "LL")
MOVES = {F(7)**i*F(4)**j: (i, j) for i, j in product(range(-2, 3), repeat=2)}


@cache
def observations(action):
    """Raw weights out of 32 per world. Group by exactly what gets delivered."""
    assert action in (0, 1, 2)
    rows, groups = [], defaultdict(lambda: [0, 0])
    for x, z, y in product((-1, 1), repeat=3):
        u, v = (0 if action == 1 else x), (0 if action == 0 else z)
        a, b = 7 if x == y else 1, 7 if z == y else 1
        rows.append((u, v, y, a, b))
        groups[u, v, y][0] += a
        groups[u, v, y][1] += b
    return rows, tuple(groups.values())


@cache
def transitions(*actions):
    # Only after both fits and outcomes do we use a product of likelihoods.
    merged = defaultdict(lambda: [0, 0])
    for events in product(*(observations(u)[1] for u in actions)):
        a = b = 1
        for l, r in events:
            a *= l
            b *= r
        inc = MOVES[F(a, b)]
        merged[inc][0] += a
        merged[inc][1] += b
    assert tuple(map(sum, zip(*merged.values()))) == (32**len(actions),)*2
    return [(i, j, l, r) for (i, j), (l, r) in merged.items()]


@cache
def weights(i, j):
    return 9*7**max(0, i)*4**max(0, j), 7*7**max(0, -i)*4**max(0, -j)


@cache
def risk(i, j, action):
    a, b = weights(i, j)
    d = 4*(a+b)
    first = second = 0
    # Own live signs and the belief at the start of this request only.
    for x, z, y, l, r in observations(action)[0]:
        residual = (d*y-3*(a*x+b*z))**2
        first += l*residual
        second += r*residual
    return first*UNIT//(32*d*d), second*UNIT//(32*d*d)


class Account:
    """Volumes by date and risk totals conditional on each possible source."""
    def __init__(self, mode):
        self.entry = int(mode == R)
        self.error = [0, 0]
        self.dates = [[[0, 0] for _ in range(64)] for _ in range(3)]
        self.orders, self.rentals, self.installed = self.dates
        if mode == L:
            self.orders[0] = [M, M]

    def record(self, t, state, mass, mode, buy, action):
        assert buy in (0, 1) and (not buy or mode != L)
        if buy:
            mode = L
        losses = risk(*state, action)
        for w, amount in enumerate(mass):
            self.error[w] += amount*losses[w]
            if buy:
                self.orders[t][w] += amount
            if action == 2:
                assert mode == L or (mode == R and self.entry)
                use = self.rentals if mode == R else self.installed
                use[t][w] += amount
        return mode

    def conditional(self, w):
        paid = 0
        for order, rental, use in zip(*self.dates):
            paid += order[w]
            assert use[w] <= paid <= M and rental[w] <= self.entry*(M-paid)
        p, r, u = [F(sum(row[w] for row in series), M) for series in self.dates]
        loss = F(self.error[w], M*UNIT)
        entry, hire, fee, use = F(self.entry, 16), 9*r/32, p/2, 5*u/32
        return loss, p, r, u, entry, hire, fee, use, loss+entry+hire+fee+use

    def mean(self):
        return tuple((9*x+7*y)/16 for x, y in zip(self.conditional(0), self.conditional(1)))


def verify_node(i, j, mass, divisor):
    a, b = weights(i, j)
    assert 9*mass[0]*b == 7*mass[1]*a
    assert mass[0] % divisor == mass[1] % divisor == 0


def advance(nxt, state, mass, mode, actions):
    i, j = state
    d = 32**len(actions)
    a, b = mass[0]//d, mass[1]//d
    for di, dj, x, y in transitions(*actions):
        dest = nxt[(i+di, j+dj), mode]
        dest[0] += a*x
        dest[1] += b*y


def private(panel, flexible, initial, denied):
    (_, ids, _), tables, _, _ = panel
    account = Account(initial)
    current = {((0, 0), initial): [M, M]}
    for t, layer in enumerate(tables):
        nxt = defaultdict(lambda: [0, 0])
        for (state, mode), mass in current.items():
            verify_node(*state, mass, 32)
            policy = 6+flexible if t == 0 and denied else 3*flexible+mode
            order, action = divmod(layer[policy][ids[state]], 3)
            assert flexible or not order
            mode = account.record(t, state, mass, mode, order, action)
            assert not (t == 0 and denied and mode == R and action == 2)
            advance(nxt, state, mass, mode, (action,))
        assert tuple(map(sum, zip(*nxt.values()))) == (M, M)
        current = nxt
    return account


def pooled(panel, flexible, initial):
    (_, ids, _), tables, _, _ = panel
    accounts = [Account(m) for m in initial]
    current = {((0, 0), initial): [M, M]}
    for t, layer in enumerate(tables):
        nxt = defaultdict(lambda: [0, 0])
        for (state, modes), mass in current.items():
            verify_node(*state, mass, 1024)
            # Restore the canonical order before decoding. Keep physical labels
            # for the accounting even when a new order reverses slot order.
            slots = (0, 1) if modes[0] <= modes[1] else (1, 0)
            label = "".join("NRL"[modes[s]] for s in slots)
            code = layer[6*flexible+LABELS.index(label)][ids[state]]
            mask, pair = divmod(code, 9)
            assert 0 <= mask < 4 and (flexible or not mask)
            actions = divmod(pair, 3)
            after = list(modes)
            rentals = 0
            for j, side in enumerate(slots):
                after[side] = accounts[side].record(t, state, mass, modes[side],
                                                    (mask >> j) & 1, actions[j])
                rentals += int(after[side] == R and actions[j] == 2)
            assert t or rentals <= 1
            advance(nxt, state, mass, tuple(after), actions)
        assert tuple(map(sum, zip(*nxt.values()))) == (M, M)
        for s, acct in enumerate(accounts):
            for w in (0, 1):
                active = sum(ws[w] for (_, modes), ws in nxt.items() if modes[s] == L)
                assert active == sum(row[w] for row in acct.orders[:t+1])
        current = nxt
    return accounts


def private_joint(accounts, common):
    """Integrate products conditional on the latent source(s), without pooling."""
    totals = [F(0)]*9
    both_order = F(0)
    for i, j in product(range(2), repeat=2):
        if common and i != j:
            continue
        prior = F(PRIOR[i], 16) if common else F(PRIOR[i]*PRIOR[j], 256)
        x, y = accounts[0].conditional(i), accounts[1].conditional(j)
        for k in range(9):
            totals[k] += prior*(x[k]+y[k])
        both_order += prior*x[1]*y[1]
        assert not (accounts[0].rentals[0][i] and accounts[1].rentals[0][j])
    return tuple(totals), both_order
