"""Check growth, birth-time counts, independent evidence, and resumption."""
from copy import deepcopy
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from model import GrowingBernoulliTree


def kt_ll(ones, n):
    if n == 0:
        return 0.0
    return (math.lgamma(ones+.5)+math.lgamma(n-ones+.5)-math.lgamma(n+1)
            -2*math.lgamma(.5))


def check():
    tree = GrowingBernoulliTree(2)
    for i in range(200):
        bit = i%2
        tree.update([bit,0],bit)
        if tree.events:
            break
    first = tree.events[0]
    assert first["feature"] == 0 and tree.leaf_count == 2
    visits = first["sample"]
    expected = (sum(kt_ll(y,n) for y,n in ((0,(visits+1)//2),(visits//2,visits//2)))
                -sum(n*math.log(n/visits) for n in first["branch_n"]))
    assert abs(first["log_evidence"]-expected) < 1e-10
    assert abs(first["log_threshold"]-math.log(2/.025)) < 1e-12
    assert tree.predict([0,0]) < .05 and tree.predict([1,0]) > .95
    assert all(node["trial_n"]==0 for node in tree.nodes[1:])
    clone = deepcopy(tree)
    clone.max_leaves = clone.leaf_count
    old_work = clone.work
    clone.update([1,0],0)
    assert clone.work == old_work and clone.predict([1,0]) < tree.predict([1,0])
    with TemporaryDirectory() as tmp:
        state = Path(tmp)/"tree.json"
        tree.save(state)
        other = GrowingBernoulliTree.load(state)
        for i in range(200):
            bits = [(i//2)%2,i%2]
            assert tree.predict(bits) == other.predict(bits)
            tree.update(bits,bits[1])
            other.update(bits,bits[1])
        assert vars(tree) == vars(other)
    assert tree.leaf_count >= 3
    null = GrowingBernoulliTree(2)
    for i in range(1024):
        null.update([i%2,(i//2)%2],0)
    assert null.leaf_count == 1
    assert null.predict([0,0]) > 0
    print("Passed growth, fresh-test, evidence, fixed-routing and JSON replay checks.")


if __name__ == "__main__":
    check()
