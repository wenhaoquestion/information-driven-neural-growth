"""Four latent states and nine possible reports, in the Round 19 state order."""

from itertools import product
from pathlib import Path
import sys

import numpy as np
from scipy.special import rel_entr

# The preregistered base law and offset grid carry over from Round 19.
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "round_19" / "theory"))
from check_scores import GRID as GRID, STATES, columns, joint as joint

# Columns give complete 00,10,01,11; north 0,1; south 0,1; no readings.
FIBERS = np.column_stack(
    (np.eye(4), 1 - STATES[:, 0], STATES[:, 0], 1 - STATES[:, 1], STATES[:, 1], np.ones(4))
)
MASKS = ("complete", "outage", "observed_north", "hidden_south")


def channel(mask):
    """Probability of each report conditional on each latent state."""
    if mask == "complete":
        both = np.ones(4)
        north = south = np.zeros(4)
    elif mask == "outage":
        both = np.full(4, 0.25)
        north = south = np.full(4, 0.375)
    elif mask in ("observed_north", "hidden_south"):
        selected_direction = STATES[:, int(mask == "hidden_south")]
        both = (1 + 6 * selected_direction) / 8
        north = 1 - both
        south = np.zeros(4)
    else:
        raise ValueError(mask)
    factors = np.column_stack(
        (np.tile(both[:, None], (1, 4)), north, north, south, south, np.zeros(4))
    )
    kernel = FIBERS * factors
    np.testing.assert_array_equal(kernel.sum(axis=-1), np.ones(4))
    return kernel


def divergence(p, q):
    return rel_entr(p, q).sum(axis=-1)


def expected_losses(truth, forecast, kernel):
    """Per-feature conditional expected losses, including constants common to arms."""
    report_law = truth @ kernel
    raw_mass = forecast @ FIBERS
    channel_mass = forecast @ kernel
    return {
        "complete_only": -(report_law[:, :4] * np.log(forecast)).sum(axis=-1),
        "observed": -(report_law * np.log(raw_mass)).sum(axis=-1),
        "with_kernel": -(report_law * np.log(np.where(channel_mass > 0, channel_mass, 1))).sum(
            axis=-1
        ),
        "latent": -(truth * np.log(forecast)).sum(axis=-1),
    }


def registered(law, offset=0.0):
    signs = np.array(list(product((-1, 1), repeat=3)))
    v, h, a = signs.T
    truth, forecast, _, _ = columns(v, h, a, np.ones(len(v)), law, offset)
    return truth, forecast, h, a
