"""Fixed context-tree weighting over two calendar/lag hierarchies."""
from array import array
from dataclasses import dataclass
import math


def bit(values, index):
    v = values[index]
    if v not in (0, 1):
        raise ValueError("expected a binary predicate")
    return int(v)


def ordinal(values, start, length):
    lo, hi, reads = 0, length, 0
    while lo < hi:
        mid = (lo + hi) // 2
        reads += 1
        if bit(values, start + mid):
            lo = mid + 1
        else:
            hi = mid
    return lo, reads


def context(bits):
    if len(bits) != 45:
        raise ValueError("expected the registered 45-bit predicate vector")
    hour,hreads = ordinal(bits,0,23)
    work = bit(bits,34)
    if bit(bits,44):
        lag,lreads = 8,0
    else:
        lag,lreads = ordinal(bits,37,7)
    quarter = 2+bit(bits,31) if bit(bits,28) else bit(bits,25)
    return hour,work,lag,quarter,hreads+lreads+4


@dataclass(frozen=True, slots=True)
class Ticket:
    owner: object
    step: int
    cells: tuple
    gates: tuple
    reads: int


class CalendarLag:
    def __init__(self):
        self.counts = array("I", [0]) * (2*2458)
        self.log_odds = array("d", [0.]) * 732
        self.step = 0
        self.owner = object()

    def forecast(self, bits):
        hour, work, lag, quarter, reads = context(bits)
        lh = lag * 24 + hour
        hw = hour * 2 + work
        both = lh * 2 + work
        cells = (0, 1+lag, 10+lh, 226+hour, 250+hw, 298+both, 730+4*both+quarter)
        estimates = []
        for cell in cells:
            n0, n1 = self.counts[2*cell], self.counts[2*cell+1]
            estimates.append((n1+.5)/(n0+n1+1))
        root, l, lh_est, h, hw_est, joint, leaf = estimates
        gates = []
        def blend(gate, stop, split):
            gates.append((gate,stop,split))
            odds = self.log_odds[gate]
            if odds >= 0:
                ratio = math.exp(-odds)
                return (stop+ratio*split)/(1+ratio)
            ratio = math.exp(odds)
            return (ratio*stop+split)/(1+ratio)
        below = blend(300+both,joint,leaf)
        lag_first = blend(0,root,blend(3+lag,l,blend(12+lh,lh_est,below)))
        hour_first = blend(1,root,blend(228+hour,h,blend(252+hw,hw_est,below)))
        p = blend(2,lag_first,hour_first)
        return p,Ticket(self.owner,self.step,cells,tuple(gates),reads)

    def update(self,y,ticket):
        if (not isinstance(ticket,Ticket) or ticket.owner is not self.owner
                or self.step != ticket.step or y not in (0,1)):
            raise ValueError("expected valid outcome and current ticket")
        for gate,stop,split in ticket.gates:
            likelihood_ratio = stop/split if y else (1-stop)/(1-split)
            self.log_odds[gate] += math.log(likelihood_ratio)
        for cell in ticket.cells:
            self.counts[2*cell+int(y)] += 1
        self.step += 1

    def state(self):
        active = [bool(self.counts[2*i] or self.counts[2*i+1]) for i in range(2458)]
        # Root counts feed two tree roots plus one top tree-order posterior.
        gates = 3*int(active[0])+sum(active[1:730])
        return {"allocated_count_cells":2458,"occupied_count_cells":sum(active),"allocated_mixture_odds":732,
                "occupied_mixture_odds":gates,"allocated_numeric_bytes":self.counts.itemsize*len(self.counts)
                +self.log_odds.itemsize*len(self.log_odds),"occupied_numeric_bytes": 2*self.counts.itemsize*sum(active)
                +self.log_odds.itemsize*gates}
