"""Exact rational checks of two printed source-proof statements; stdlib only."""
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent

def phi(t):
    return t**4 / 12

def derivative(t):
    return t**3 / 3

def divergence(y, x):
    return phi(y) - phi(x) - derivative(x) * (y - x)

x, y = F(2), F(1)
lhs = divergence(y, x)
rhs = ((y*y - x*x) / 2)**2 / 2
assert lhs == F(17, 12)
assert rhs == F(9, 8)
assert lhs - rhs == F(7, 24) > 0
assert divergence(x, y) == F(11, 12) < rhs

# The final displayed norm inequality in Grosswendt Lemma 2.13's proof
# would require this scalar inequality, which already fails at a=b=1.
a = b = F(1)
grosswendt_lhs, grosswendt_rhs = (2*a+b)**2, 4*a*a+2*b*b
assert grosswendt_lhs == 9 > 6 == grosswendt_rhs

out = {
    "arithmetic": "Python fractions.Fraction; exact rational arithmetic",
    "gzyl": {
        "source_version": "arXiv:2007.15473v1, 29 July 2020",
        "source_sha256": sha256((HERE / "sources/gzyl2020.pdf").read_bytes()).hexdigest(),
        "definition": "Definition 6.1, Eq. (6.1), p. 11: delta_Phi^2(y,x)=B_Phi(y,x)",
        "challenged_statement": "Theorem 6.1, Eq. (6.7), p. 14, unrestricted endpoint reading",
        "domain": "(0,infinity)", "phi": "t^4/12", "U": "t^2/2",
        "Hessian": "t^2=(U')^2", "K": "U''*U'=t>0",
        "x": str(x), "y": str(y), "B_y_x": str(lhs),
        "half_distance_squared": str(rhs), "violation": str(lhs-rhs),
        "reverse_B_x_y": str(divergence(x, y)),
        "interpretation": "Printed statement needs an orientation premise; no project-bound refutation.",
    },
    "grosswendt": {
        "source_sha256": sha256((HERE / "sources/grosswendt2020.pdf").read_bytes()).hexdigest(),
        "location": "Lemma 2.13 proof, printed p. 31, final displayed norm inequality",
        "a": str(a), "b": str(b), "lhs": str(grosswendt_lhs), "rhs": str(grosswendt_rhs),
        "interpretation": "Invalid proof step; lemma remains true via the project's independent stronger bound.",
    },
}
(HERE / "source_issue_check.json").write_text(json.dumps(out, indent=2) + "\n")
print(json.dumps({"checks": "passed", "output": str(HERE / "source_issue_check.json")}, indent=2))
