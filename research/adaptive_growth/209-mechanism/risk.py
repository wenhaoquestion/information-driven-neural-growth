"""Reprice selected program branches by independent Gaussian quadrature."""
from gate import OLD
import sys
sys.path.insert(0, str(OLD))
from check_fit import old, direct, load
import numpy as np

saved = load(OLD/'fixed.csv')
for name, i in [('Sign', 63), ('Score', 64), ('Pair', 64), ('Score', 83)]:
    records = saved[(saved['kind'] == name) & (saved['score'] == i)]
    old(records)
    print(name, i, 'all old moments agree within 1e-11')
    for k in (0, 2, 6):
        q = records[k]
        a = q['P']/(q['P']+q['Q'])
        t = (i/100+a)/2
        assert abs(t-q['design']) < 1.e-12
        # Integrate over both folded axes at fixed design t. Each density
        # is tallied separately after comparing all 24 legal outcomes.
        err = direct(t, q['table'])-np.array([q['new_pos'], q['new_neg']])
        diff = abs(err @ [t, 1-t])
        print('orbit', k, 'table', q['table'], 't %.6f' % t,
              'design and largest conditional difference %.3g %.3g' % (diff, abs(err).max()))
        assert diff < 2.e-6 and abs(err).max() < .001
