"""Replace only the probe order in the original growing PairHead."""
from itertools import combinations
from pathlib import Path
import random
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "prototype"))
from pair_head import PairHead


def schedule(j, seed):
    pairs = list(combinations(range(j), 2))
    order = list(range(len(pairs)))
    if seed is not None:
        random.Random(seed).shuffle(order)
    # Public streams contain 45 bits. Each candidate index fits in one byte.
    if j > 256:
        raise ValueError("compact ordering supports up to 256 bits")
    table = np.asarray([pairs[index] for index in order], dtype=np.uint8)
    table.setflags(write=False)
    return order, table


class OrderedHead(PairHead):
    def __init__(self, trained, order_table):
        if trained.mode != "growing" or trained._w["update_calls"]:
            raise ValueError("expected a freshly commissioned growing head")
        routes = tuple(trained.states)
        self.order = order_table
        super().__init__(trained.width, routes, "growing", trained.block, dict.fromkeys(routes, ()))
        for route, state in self.states.items():
            original = trained.states[route]
            state.main[:] = original.main
            state.accumulator[:] = original.accumulator
        self._warm = dict(trained._warm)
        self._begin()

    def _prepare(self, state):
        if len(state.ids) < self.capacity:
            position = (state.visits // self.block) % len(self.order)
            i, j = self.order[position]
            state.slot = (int(i), int(j))
        super()._prepare(state)
