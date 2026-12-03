"""Independent deterministic checks; writes only beside this review script."""
import importlib.util
import numpy as np
import json
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
p = ROOT / 'code/quadratic_experiment.py'
s = importlib.util.spec_from_file_location('qe', p)
m = importlib.util.module_from_spec(s)
s.loader.exec_module(m)
rng = np.random.default_rng(90128)
d, k, n = 5, 3, 47
x, y = rng.normal(size=(n, d)), rng.normal(size=n)
s = m.init(188, d, k)
s['p']['a'] = rng.normal(size=k)
s['p']['c'] = np.asarray(.31)
g = m.grad(x, y, s['p'])
errors, h = {}, 1e-6
for key in s['p']:
    worst = 0
    for idx in np.ndindex(s['p'][key].shape):
        base = s['p'][key][idx].copy()
        s['p'][key][idx] = base+h
        hi = np.mean((m.predict(x, s['p'])-y)**2)
        s['p'][key][idx] = base-h
        lo = np.mean((m.predict(x, s['p'])-y)**2)
        s['p'][key][idx] = base
        est = (hi-lo)/(2*h)
        worst = max(worst, abs(est-g[key][idx])/(1+abs(est)))
    errors[key] = worst
A = m.effective(s['p'])
f1 = m.predict(x, s['p'])
f2 = np.einsum('ni,ij,nj->n', x, A, x)-np.trace(A)+s['p']['c']
led = m.Ledger(n)
R = m.empirical_residual_matrix(x, y, np.arange(n), s['p'], led, {'d': d})
H = np.einsum('ni,nj->nij', x, x)-np.eye(d)
S = np.mean(y[:, None, None]*H, axis=0)/2
T = np.mean(np.einsum('nij,ij->n', H, A)[:, None, None]*H, axis=0)/2
I = s['p']['c']*np.mean(H, axis=0)/2
out = {'code_sha256': hashlib.sha256(p.read_bytes()).hexdigest(),
       'gradient_scaled_max_errors': errors,
       'effective_predict_identity_max_error': float(np.max(np.abs(f1-f2))),
       'residual_identity_max_error': float(np.max(abs(R-(S-T-I)))),
       'note': 'Residual includes fitted intercept: S-T(B)-c*mean(H)/2. Checked at nonzero c.'}
assert max(errors.values()) < 1e-7
assert out['effective_predict_identity_max_error'] < 1e-12
assert out['residual_identity_max_error'] < 1e-12
Path(__file__).with_name('code_check.json').write_text(json.dumps(out, indent=2))
print(json.dumps(out, indent=2))
