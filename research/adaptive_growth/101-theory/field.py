"""Exact elements of Q(sqrt(10)), including signs and decimal enclosures."""
from dataclasses import dataclass
from fractions import Fraction as Q
from math import isqrt


@dataclass(frozen=True, eq=False)
class Root:
    a: Q
    b: Q = Q(0)

    def __post_init__(self):
        object.__setattr__(self, "a", Q(self.a))
        object.__setattr__(self, "b", Q(self.b))

    def __add__(self, y):
        y = root(y)
        return Root(self.a+y.a, self.b+y.b)

    __radd__ = __add__

    def __neg__(self):
        return Root(-self.a, -self.b)

    def __sub__(self, y):
        return self + (-y)

    def __rsub__(self, y):
        return y + (-self)

    def __mul__(self, y):
        y = root(y)
        return Root(self.a*y.a+10*self.b*y.b, self.b*y.a+self.a*y.b)

    __rmul__ = __mul__

    def __truediv__(self, y):
        y = root(y)
        norm = y.a*y.a-10*y.b*y.b
        return self * Root(y.a/norm, -y.b/norm)

    def __rtruediv__(self, y):
        return root(y) / self

    def __pow__(self, n):
        if n != 2:
            raise ValueError("only squaring supported")
        return self*self

    def __eq__(self, y):
        y = root(y)
        return self.a == y.a and self.b == y.b

    def __hash__(self):
        return hash((self.a, self.b)) if self.b else hash(self.a)

    def __lt__(self, y):
        v = self-y
        if not v.b:
            return v.a < 0
        if v.b > 0:
            return v.a < 0 and v.a*v.a > 10*v.b*v.b
        return v.a <= 0 or v.a*v.a < 10*v.b*v.b

    def __gt__(self, y):
        return root(y) < self

    def __le__(self, y):
        return not self > y

    def __ge__(self, y):
        return not self < y

    def bounds(self, digits=15):
        scale = 10**digits
        # Extra precision covers cancellation. Check the enclosure exactly.
        den = scale*10**30
        m = isqrt(10*den*den)
        x = (self.a+self.b*Q(m, den))*scale
        low = x.numerator//x.denominator
        while self < Q(low, scale):
            low -= 1
        while self >= Q(low+1, scale):
            low += 1
        high = low if self == Q(low, scale) else low+1

        def decimal(k):
            i, j = divmod(abs(k), scale)
            return ("-" if k < 0 else "")+f"{i}.{j:0{digits}d}"
        return decimal(low), decimal(high)


def root(x):
    return x if isinstance(x, Root) else Root(x)
