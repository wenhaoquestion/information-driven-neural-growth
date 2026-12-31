"""Aggregate fixed policies before optimizing their common worst law."""
from common import CODES, F, Path, csv, json, scan, GATE, units, mean, micro
from gate import UPPER, average


def fitted(root):
    costs, seen = {}, set()
    with (root/'policy.csv').open() as stream:
        for row in csv.DictReader(stream):
            i, k = int(row['score']), int(row['code'])
            name = row['kind']
            key = name, i, k
            assert key not in seen
            seen.add(key)
            a, b = [F(x,5) for x in CODES[k]]
            p = F(i,100)
            P,Q,U,V,x,y = [F(row[t]) for t in ('P','Q','U','V','new_pos','new_neg')]
            assert abs(F(row['design'])-(p+P/(P+Q))/2) < F('1e-12')
            assert int(row['ask']) == (i <= 82)
            d = 13 if name=='Gate' else (9 if abs(b)<F(3,5) else 19)
            assert int(row['table']) == (-1 if i-50<=d and b<0 else 1)
            v = costs.setdefault((name,i),[F('6.605')+F(row['ask'])/50]*2)
            old = (P+Q)*(a*a+b*b)-2*((a+b)*U+(a-b)*V)
            v[0] += old+(P+Q)*(p*x+(1-p)*y)
            v[1] += old+P*x+Q*y
    assert seen == {(name,i,k) for name, grid in [('Gate',range(50,100)), ('Flag',range(60,70))]
                    for i in grid for k in range(12)}
    result = {}
    for name in ('Gate','Flag'):
        result[name] = {}
        for i in range(50,100):
            x,y = costs.get((name,i),costs['Gate',i])
            result[name][i] = (x, (x+y)/2, y)
    return result


def extended(root):
    policies = fitted(root)
    fixed = {}
    improved = {}
    for name, data in policies.items():
        bills = [average({i: row[j] for i,row in data.items()}) for j in range(3)]
        assert bills[0] > bills[1] > bills[2] and bills[0]+bills[2] == 2*bills[1]
        fixed[name] = list(map(float, bills))
        improved[name] = {i: row[1]+UPPER for i,row in data.items()}
    s, _, l, u, _ = scan(improved)
    def total(f):
        return sum(units(f(max(i,100-i))) for i in range(1,100))
    floor = min(v[0] for v in s.values())
    gu = total(lambda i: u[i]['Gate'])
    fu = total(lambda i: u[i]['Flag'])
    other = [x for x in s if x != GATE]
    def worst(j):
        val = min(s[x][j] for x in other)
        return [micro(val), [''.join(map(str,x)) for x in other if s[x][j] == val]]
    g = min(s[x][1] for x in other)
    f = min(s[x][2] for x in other)
    # Gate is nested in Flag. For Bit the selector must stay fixed.
    gf = total(lambda i: max(0,l[i]['Gate']-u[i]['Flag']))
    assert gu >= floor and fu >= total(lambda i: l[i]['Flag'])
    result = dict(fixed_0_half_1=fixed, fixed_margin=float(UPPER),
                  Bit=[mean(floor),mean(gu)],
                  Gate=[mean(s[GATE][0]),mean(gu)],
                  Flag=[mean(total(lambda i: l[i]['Flag'])),mean(fu)],
                  direct_Bit_minus_example_Flag_micro=micro(floor-fu),
                  non_gate_minus_Gate_micro=worst(1),
                  non_gate_minus_Flag_micro=worst(2),
                  Gate_minus_Flag_micro=[micro(gf),micro(gu-total(lambda i: l[i]['Flag']))],
                  Gate_minus_Bit_micro=[0,micro(min(gu-floor,max(0,-g)))],
                  Bit_minus_Flag_micro=[micro(max(floor-fu,min(gf,f))),
                                        micro(gu-total(lambda i: l[i]['Flag']))])
    return result, s


if __name__ == '__main__':
    import sys
    out = Path(sys.argv[1]) if len(sys.argv)>1 else Path('.')
    print(json.dumps(extended(out)[0], indent=2))
