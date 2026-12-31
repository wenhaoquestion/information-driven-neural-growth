"""Fixed-point intervals with outward rounding at each arithmetic operation."""
from dataclasses import dataclass
from fractions import Fraction
from math import isqrt

S = 10**48


def iv(x):
    if isinstance(x, I):
        return x
    assert isinstance(x, (int, Fraction))
    q = Fraction(x)*S
    return I(q.numerator//q.denominator, -(-q.numerator//q.denominator))


@dataclass(frozen=True)
class I:
    lo: int
    hi: int

    def __post_init__(self):
        assert type(self.lo) is type(self.hi) is int and self.lo <= self.hi

    def __neg__(self):
        return I(-self.hi, -self.lo)

    def __add__(self, other):
        y = iv(other)
        return I(self.lo+y.lo, self.hi+y.hi)

    __radd__ = __add__

    def __sub__(self, other):
        return self+(-iv(other))

    def __rsub__(self, other):
        return iv(other)-self

    def __mul__(self, other):
        y = iv(other)
        terms = [a*b for a in (self.lo, self.hi) for b in (y.lo, y.hi)]
        return I(min(terms)//S, -(-max(terms)//S))

    __rmul__ = __mul__

    def __truediv__(self, other):
        y = iv(other)
        assert y.lo > 0 or y.hi < 0
        return self*I(S*S//y.hi, -(-S*S//y.lo))

    def __rtruediv__(self, other):
        return iv(other)/self

    def __pow__(self, n):
        assert n == 2
        return self*self

    def sqrt(self):
        assert self.lo >= 0
        return I(isqrt(self.lo*S), isqrt(self.hi*S)+1)

    def sign(self):
        assert self.lo > 0 or self.hi < 0, ("unresolved sign", self)
        return 1 if self.lo > 0 else -1

    def pair(self, places=17):
        scale = 10**places
        a, b = self.lo*scale//S, -(-self.hi*scale//S)
        assert b-a <= 2

        def show(z):
            i, j = divmod(abs(z), scale)
            return ("-" if z < 0 else "")+f"{i}.{j:0{places}d}"
        return show(a), show(b)


def crossing(fn):
    """A sign bracket suffices for continuous fn. No uniqueness required."""
    left, right = 0, S
    assert fn(iv(0)).sign() < 0 < fn(iv(1)).sign()
    for _ in range(91):
        mid = (left+right)//2
        if fn(I(mid, mid)).sign() > 0:
            right = mid
        else:
            left = mid
    return I(left, right)
