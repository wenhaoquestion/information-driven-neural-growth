"""Design checks on hand-built inputs. No deployment or service outcomes."""

import numpy as np

from policy import (ARMS, END, FLIPS, FULL, H, N, SUPPORT, TASKS, WARM, X,
                    issue, require)
from study import contrasts, summary


def menus():
    assert np.array_equal(H, FULL)
    assert np.allclose(H.mean(1), 0) and np.allclose((H ** 2).mean(1), 1)
    assert len(np.unique(H, axis=0)) == 25
    for j in range(3):
        reverse = np.arange(8) ^ (4 >> j)
        assert np.array_equal((H != H[:, reverse]).any(1), SUPPORT[:, j])
    assert np.array_equal(FLIPS[:3, :3], 2 * (1 - np.eye(3)))


def release():
    y = np.zeros((2, END + 1, 8))
    x = np.zeros((2, END, 4, 8))
    t = WARM + 10
    y[1, t] = 100 * X[:, 1]
    x[1, t - 1] = 100 * X[:, 2]
    for name in ARMS:
        for b in (0, 1, 4):
            ids, panel, cost = issue(name, b, y, x[:, :, :b])
            assert (ids[0] == 0).all() and (ids[1, :10] == 0).all()
            assert (panel[:, :10] == 0).all()
            assert ids[1, 10] == (2 if b else 0)
            assert (panel[1, 10] == 0).all()
            if not b:
                assert ids[1, 11] == 1
            assert cost[0, 0] == 24576 * (3 if name == "F" else 1)
            assert cost[0, 1] == 0
            assert cost[0, 2] == 99 * (3 if name in "AG" else 25) + (96 if b else 1)
            assert tuple(cost[0, 3:]) == (792 * b, 792 * b, 792 * bool(b))
    y[1, t] = 5 * X[:, 2]
    _, panel, _ = issue("W", 1, y, x[:, :, :1])
    assert np.array_equal(panel[1, 10], 4 * X[:, 2])


def prices():
    metrics = {}
    for b in (0, 1, 4):
        for arm in ARMS:
            metrics[arm + str(b)] = np.tile([1, 1 - b, 1 - b + .0001 * 792 * b / TASKS,
                                             792 * b], (N, 1))
    results = contrasts("drift", metrics)
    for row in results:
        if row["break_even"] != "":
            assert row["break_even"] == 96 / 792
        if row["contrast"].startswith(("A1", "gainW")):
            assert row["ties"] == N
    for values in (np.zeros(N - 1), np.full(N, np.nan)):
        try:
            summary(values)
        except ValueError:
            continue
        require(False, "failed to reject invalid input")


if __name__ == "__main__":
    menus()
    release()
    prices()
    print("Menu, timing, tie, accounting and exclusion checks passed.")
