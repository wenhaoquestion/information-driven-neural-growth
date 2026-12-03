"""Source grammar and rigorous natural-log entropy kernel shared by the R31 tools."""
from fractions import Fraction
from functools import lru_cache
import json
from pathlib import Path
import re
import sys


if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)  # Admit arbitrary explicit reduced rational inputs.

EXPRESSIONS = {
    "indices": "the consecutive atoms in cell (i,j] are i+1,...,j",
    "mass": "w(i,j)=sum(m[a] for i<a<=j)",
    "success": "z(i,j)=sum(m[a]*x[a] for i<a<=j)",
    "cell": "c(i,j)=-z*ln(z/w)-(w-z)*ln((w-z)/w); natural log",
    "base": "D(1,j)=c(0,j)",
    "minimum": "D(k,j)=min_{k-1<=i<j}(D(k-1,i)+c(i,j))",
    "original": "U_k=D(k,N) equals the original at-most-k optimum",
    "service": "edges=(0,*event.cuts,N); sum(c(i,j) for adjacent edges)/D(event.den,N)",
}
_RATIONAL = re.compile(r"(?:[1-9][0-9]*(?:/[1-9][0-9]*)?|0b1[01]*(?:/0b1[01]*)?)", re.ASCII)


def rational(text):
    if type(text) is not str or not _RATIONAL.fullmatch(text):
        raise ValueError("expected a positive reduced decimal or 0b-prefixed rational string")
    numerator, slash, denominator = text.partition("/")
    base = 2 if numerator.startswith("0b") else 10
    a = int(numerator, base)
    b = int(denominator, base) if slash else 1
    value = Fraction(a, b)
    if value.denominator != b:
        raise ValueError("input fraction must already be reduced")
    return value


def unique_items(pairs):
    target = {}
    for key, value in pairs:
        if key in target:
            raise ValueError("duplicate input field")
        target[key] = value
    return target


def load_input(path):
    data = json.loads(Path(path).read_bytes(), object_pairs_hook=unique_items)
    if type(data) is not dict or set(data) != {"m", "x", "epsilon"}:
        raise ValueError("source requires m, x, epsilon")
    if type(data["m"]) is not list or type(data["x"]) is not list:
        raise ValueError("expected arrays of explicit masses and posteriors")
    masses = list(map(rational, data["m"]))
    x = list(map(rational, data["x"]))
    epsilon = rational(data["epsilon"])
    if len(masses) < 5 or len(x) != len(masses) or sum(masses) != 1:
        raise ValueError("require N>=5, one posterior per mass, and total mass one")
    if x[-1] >= 1 or any(a >= b for a, b in zip(x, x[1:])) or epsilon > Fraction(1, 2):
        raise ValueError("require strictly increasing posteriors below one and epsilon<=1/2")
    return masses, x, epsilon


def precision_bits(masses, x, eps):
    n = len(masses)
    y = min(x[0], 1 - x[-1])
    z_upper = 1 + y.denominator.bit_length()
    target = min(y * eps / 1600, y / (100 * n**3), y * eps / (64 * z_upper))
    scale = target / (n + 4 * n**2)
    return max(8, scale.denominator.bit_length() - scale.numerator.bit_length() + 1)


@lru_cache(maxsize=256)
def log_series(v, terms):
    """For 1<=v<=2 the positive omitted atanh tail is at most 3**(-2*terms)."""
    y = (v - 1) / (v + 1)
    if not y:
        return Fraction(0), Fraction(0)
    y2 = y * y
    power = y
    total = Fraction(0)
    for j in range(terms):
        total += power / (2 * j + 1)
        power *= y2
    lo = 2 * total
    return lo, lo + Fraction(1, 3 ** (2 * terms))


@lru_cache(maxsize=256)
def minus_log(p, bits):
    e = p.denominator.bit_length() - p.numerator.bit_length()
    if (p.numerator << e) < p.denominator:
        e += 1
    v = p * (1 << e)
    terms = bits + e.bit_length() + 6
    a, b = log_series(Fraction(2), terms)
    c, d = log_series(v, terms)
    return max(Fraction(0), e * a - d), e * b - c


def cell_bounds(w, z, bits):
    """Enclose full w*h(z/w) on a common lattice using outward integer division."""
    if not 0 < z < w <= 1:
        raise ValueError("bad cell mass or weighted success")
    a, b = minus_log(z / w, bits)
    c, d = minus_log((w - z) / w, bits)
    lo, hi = z * a + (w - z) * c, z * b + (w - z) * d
    grid = 1 << (bits + 3)
    left = Fraction((lo.numerator * grid) // lo.denominator, grid)
    right = Fraction(-((-hi.numerator * grid) // hi.denominator), grid)
    if right - left > Fraction(1, 1 << bits):
        raise ArithmeticError("internal outward enclosure width exceeded")
    return left, right


class Source:
    @classmethod
    def load(cls, path):
        return cls(*load_input(path))

    def __init__(self, masses, x, eps):
        self.masses, self.x, self.eps = masses, x, eps
        self.n = len(masses)
        self.s = sum(w < Fraction(1, 2 * self.n) for w in masses)
        self.bits = precision_bits(masses, x, eps)
        self.unit = Fraction(1, 1 << self.bits)
        self.prefix, success = [Fraction(0)], [Fraction(0)]
        for w, p in zip(masses, x):
            self.prefix.append(self.prefix[-1] + w)
            success.append(success[-1] + w * p)
        self.lower, self.upper, self.protected = {}, {}, {}
        for i in range(self.n):
            for j in range(i + 1, self.n + 1):
                w = self.prefix[j] - self.prefix[i]
                z = success[j] - success[i]
                lo, hi = cell_bounds(w, z, self.bits)
                self.lower[i, j], self.upper[i, j] = lo, hi
                self.protected[i, j] = hi + 4 * self.unit * (j - i) ** 2


def dump_json(path, obj):
    with Path(path).open("x", encoding="utf-8") as stream:
        json.dump(obj, stream, ensure_ascii=False, sort_keys=True, indent=2)
        stream.write("\n")
