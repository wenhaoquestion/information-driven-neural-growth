"""All-bit fixed AdaGrad head. The learner receives one previously computed route."""
from array import array
from dataclasses import dataclass
import math


@dataclass(frozen=True, slots=True)
class Ticket:
    owner: object
    previous_step: int
    route: int
    base: float
    signs: tuple
    probability: float


def sigmoid(x):
    exp = math.exp(-abs(x))
    return 1 / (1 + exp) if x >= 0 else exp / (1 + exp)


class AllBits:
    def __init__(self, width, routes):
        self.width = width
        self.steps = 0
        self.owner = object()
        self.state = {i: array("d", [0.] * (width + 1) + [1.]) for i in routes}

    def inputs(self, bits):
        if len(bits) != self.width:
            raise ValueError("wrong feature count")
        signs = []
        for value in bits:
            if value not in (0, 1):
                raise ValueError("expected binary feature")
            signs.append(2 * int(value) - 1)
        return tuple(signs)

    def forecast(self, route, base, bits):
        if not 0 < base < 1:
            raise ValueError("expected interior base probability")
        z = self.inputs(bits)
        w = self.state[route]
        eta = math.log(base) - math.log1p(-base) + w[0] + sum(w[k]*v for k, v in enumerate(z, 1))
        p = sigmoid(eta)
        return p, Ticket(self.owner, self.steps, route, base, z, p)

    def update(self, route, base, bits, y, ticket):
        if (not isinstance(ticket, Ticket) or ticket.owner is not self.owner or self.steps != ticket.previous_step
                or ticket.base != base or route != ticket.route or y not in (0, 1)):
            raise ValueError("expected a valid outcome and current forecast ticket")
        z = self.inputs(bits)
        if z != ticket.signs:
            raise ValueError("features changed since forecast")
        w = self.state[route]
        residual = y - ticket.probability
        w[-1] += residual * residual
        delta = .2 * residual / math.sqrt(w[-1])
        w[0] += delta
        for k, v in enumerate(z, 1):
            w[k] += delta * v
        self.steps += 1

    def numeric_bytes(self):
        return sum(v.itemsize*len(v) for v in self.state.values())
