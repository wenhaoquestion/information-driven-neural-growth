"""Deterministic graph exclusions. All bounds use integers rounded down."""
from collections import Counter
from functools import lru_cache
from fractions import Fraction as F
from math import ceil
from itertools import combinations_with_replacement, product

from machines import T, LAW
from replay import C, EPS, INSTALL, ONE, PLAN, outcomes

G = 4096
U = 1 << 48
MASS = 32**T
LIMIT = 100_000
TARGET = ceil((ONE+EPS-INSTALL)*U*2*MASS)
CHARGE = int(C*U)


def risk(act, a, b):
    """Lower bound for (a+b) times scaled minimum current paid loss."""
    mass = a+b
    energy = (a*a if act != "Z" else 0) + (b*b if act != "X" else 0)
    return (U + CHARGE*(act == "B"))*mass - (9*U*energy + 16*mass-1)//(16*mass)


def interpolate(row, a, b):
    j, r = divmod(G*a, a+b)
    return row[j]*(a+b-r) + (row[j+1]*r if r else 0)


def grid():
    # V is concave as an infimum of costs affine in the prior.
    rows = [[0]*(G+1)]
    for n in range(1, T+1):
        values = []
        for a in range(G//2+1):
            b = G-a
            candidates = []
            for act, events in LAW.items():
                later = sum(interpolate(rows[-1], a*x, b*y) for x, y in events)
                candidates.append((16*risk(act, a, b) + later)//(16*G))
            values.append(min(candidates))
        rows.append(values + values[-2::-1])
        assert rows[-1][0] == n*7*U//16
    assert F(rows[-1][G//2], U) + INSTALL <= PLAN+EPS
    return rows


def groups(raw):
    if not raw:
        return {act: [(2*x, 2*y, 1) for x, y in law] for act, law in LAW.items()}
    # Permute only events with identical probability in each world.
    result = {}
    for act in LAW:
        freqs = Counter((x, y) for _, _, _, _, x, y in outcomes(act))
        result[act] = [(x, y, k) for (x, y), k in sorted(freqs.items())]
    return result


class Unresolved(Exception):
    pass


class Search:
    def __init__(self, rows, raw, budget):
        self.group = groups(raw)
        self.budget = budget
        self.nodes = self.infeasible = self.pruned = 0
        self.smallest = None

        @lru_cache(maxsize=32768)
        def grant(n, a, b):
            return interpolate(rows[n], a, b)
        self.grant = grant

    def relax(self, acts, fixed):
        """Stop at the first unspecified edge, or at a depth cutoff."""
        k = len(acts)
        live = [(MASS, MASS)] + [(0, 0)]*(k-1)
        assigned, missing = [], []
        for i, act in enumerate(acts):
            known, unknown = [], []
            for h, (l, r, copies) in enumerate(self.group[act]):
                if (i, h) in fixed:
                    for dest in fixed[i, h]:
                        known.append((dest, l, r))
                else:
                    unknown.append((h, l*copies, r*copies))
            assigned.append(known)
            missing.append(unknown)
        left, right = [0]*k, [0]*k
        priority = Counter()
        tail = 0
        for t in range(1, T+1):
            x, z = [0]*k, [0]*k
            for i, (a, b) in enumerate(live):
                if a == 0:
                    continue
                left[i] += a
                right[i] += b
                a >>= 5
                b >>= 5
                for j, l, r in assigned[i]:
                    x[j] += a*l
                    z[j] += b*r
                for h, l, r in missing[i]:
                    tail += self.grant(T-t, a*l, b*r)
                    priority[i, h] += (a*l+b*r)*(T-t)
            live = list(zip(x, z))
            exhausted = not any(x)
            if exhausted or t in (4, 8, 16, 32, T):
                lb = tail + sum(risk(acts[i], left[i], right[i]) for i in range(k) if left[i])
                lb += sum(self.grant(T-t, a, b) for a, b in live if a)
                if lb >= TARGET or exhausted or (priority and t >= 16):
                    break
        return lb, max(priority, key=priority.get) if priority else None

    def visit(self, acts, fixed):
        if self.nodes >= LIMIT:
            raise Unresolved("node cap")
        self.nodes += 1
        room = self.budget-len(acts)
        if len(set("BXZ")-set(acts)) > room:
            self.infeasible += 1
            return
        lb, edge = self.relax(acts, fixed)
        if lb >= TARGET:
            self.pruned += 1
            if self.smallest is None or lb < self.smallest:
                self.smallest = lb
            return
        if edge is None:
            raise Unresolved("bound insufficient")
        i, h = edge
        copies = self.group[acts[i]][h][-1]
        k = len(acts)
        # Label newly discovered states consecutively, in event order.
        for dest in combinations_with_replacement(range(k+min(room, copies)), copies):
            extra = max(0, dest[-1]+1-k)
            if len({j for j in dest if j >= k}) != extra:
                continue
            fixed[edge] = dest
            for labels in product("BXZ", repeat=extra):
                self.visit(acts+"".join(labels), fixed)
            del fixed[edge]

    def run(self):
        status = "excluded"
        try:
            for initial in "BXZ":
                self.visit(initial, {})
        except Unresolved as problem:
            status = str(problem)
        if status == "excluded":
            # Include the cases omitted by the structural test.
            lb = min(F(self.smallest, U*2*MASS)+INSTALL,
                     ONE-EPS+INSTALL, 28+32*C+INSTALL)
            assert lb >= ONE+EPS
            status += f" lower={F(lb*10**12//1, 10**12):.12f}"
        print(f"K={self.budget} nodes={self.nodes} infeasible={self.infeasible}"
              f" cuts={self.pruned} {status}", flush=True)
        self.grant.cache_clear()
        return status.startswith("excluded")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    rows = grid()
    print("Unrestricted installed grid lower bound", rows[-1][G//2]+U//2, "/", U)
    for raw in (False, True):
        print("Raw audit tuples" if raw else "Grouped events")
        for k in range(3, 6 if raw else 13):
            if not Search(rows, raw, k).run():
                break
