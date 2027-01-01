"""Reprice a slice of the rectangle to illustrate why the old test fails."""
from hashlib import sha256

from audit import parse, prefixes, quote, times, ceiling, root
from controls import previous, digests


def data():
    print("test,warning,dual_shift_thousandths,ceiling_millionths")
    for name, path in (("previous", previous), ("current", root)):
        target = path/"tests.csv"
        if name == "previous":
            assert sha256(target.read_bytes()).hexdigest() == digests["tests.csv"]
        atoms = parse(target)
        for f in range(2):
            rows, d = prefixes(atoms, f)
            for q in range(0, 161, 4):
                value, den, _ = quote(rows, d, f, 0, q)
                print(name, f, q, ceiling(times(10**6, value), den), sep=",")


if __name__ == "__main__":
    data()
