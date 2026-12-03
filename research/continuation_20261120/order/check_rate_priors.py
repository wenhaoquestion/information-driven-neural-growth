"""Check the hidden-mass construction at several finite interpolation degrees."""
import json
from fractions import Fraction
from math import factorial, prod


def check(degree):
    scale = 2**24
    nodes = [1 + scale*i*i for i in range(degree+1)]
    alpha = [prod(Fraction(-v,u-v) for v in nodes if v != u) for u in nodes]
    assert sum(alpha) == 1
    norm = sum(abs(a)/u for a,u in zip(alpha,nodes))
    probs = [abs(a)/(u*norm) for a,u in zip(alpha,nodes)]
    assert sum(probs) == 1
    for i in range(1,degree+1):
        ratio = Fraction(2*factorial(degree)**2, nodes[i]*factorial(degree-i)*factorial(degree+i))
        assert abs(alpha[i])/alpha[0] == ratio
    def signed_moment(power):
        return sum((1 if a>0 else -1)*q*u**power for a,q,u in zip(alpha,probs,nodes))
    assert signed_moment(1) == 1/norm
    assert all(signed_moment(k)==0 for k in range(2,degree+2))
    assert signed_moment(degree+2) != 0
    expected_rate = sum(q*u for q,u in zip(probs,nodes))
    yes_active = sum(q*u for q,u,a in zip(probs,nodes,alpha) if a<0)
    assert expected_rate <= 1+Fraction(4,scale)
    assert yes_active <= Fraction(4,scale)
    assert probs[0]/2 >= Fraction(3,8)
    return {"degree":degree,"first_matched_rate_power":2,"last_matched_rate_power":degree+1,
            "verified_next_rate_mismatch":True,"mean_rate":float(expected_rate),
            "mean_unnormalized_yes_active_mass":float(yes_active)}


if __name__ == "__main__":
    print(json.dumps([check(s) for s in (2,4,8,16,32,64)],indent=2))
