# Fixed rank-one logistic factorization machine

Each integer route owns its intercept `a`, main slopes `w[J]`, factor vector `v[J]`, shared main accumulator `G` and coordinate factor accumulators `H[J]`. All are float64. At commissioning, set `a=w=0` and `G=H=1`. For each route instantiate a private Python `random.Random(913271 + int(route))`. Draw one `uniform(-0.05, 0.05)` per feature in index order. Replace an exact zero by +0.025. A route uses the same starting vector across arms of the benchmark, data families and stream seeds. The factor coordinates can have either sign.

For a forecast on that route, encode the binary input as `z=2*bits-1` and compute

```text
s   = dot(v,z)
eta = log(base) - log1p(-base) + a + dot(w,z) + 0.5*(s*s - dot(v,v))
p   = sigmoid(eta)
```

The offset equals the sum of `v[i]*v[j]*z[i]*z[j]` over `i<j` since each sign squares to one. The two factor dot products cost 2J scalar terms. No explicit pair array is formed. The sigmoid uses `e=exp(-abs(eta))` and returns `1/(1+e)` for nonnegative logits and `e/(1+e)` otherwise.

Train on every warm and deployment label exactly once in stream order. Compute all gradients from the same issued forecast and pre-update route state. The factor direction corresponds to per-row binary log likelihood minus `0.5e-4 * dot(v,v)` before clipping.

```text
r    = y-p
g[j] = clip(r*(s*z[j]-v[j]) - 1e-4*v[j], -2, +2)
G   += r*r
d    = 0.2*r/sqrt(G)
a   += d
w   += d*z
H   += g*g
v   += 0.1*g/sqrt(H)
```

Both steps use the incremented accumulators. The main update shares one scalar accumulator and has zero ridge. Factor clipping applies elementwise after combining likelihood and ridge gradients. All parameters remain unconstrained. The warm/deployment boundary retains the fitted model and all accumulators. Inputs are used only on their observed route. No restart, tuning, block boundary or event changes the factor parameters outside the equations above.

`commission_factor(width, routes, warm_rows)` consumes an iterable of `(route, base, bits, label)` once. The returned head exposes `forecast(route, base, bits) -> (p, ticket)`, `update(route, base, bits, label, ticket)` and `accounting()`. Width is an integer at least two, route IDs are distinct integers, and each base is strictly between zero and one. The ticket binds the model, update generation, route, base and a copied sign vector. Any successful deployment update retires all outstanding tickets of that generation. Recorded work covers accepted rows and successful forecasts.

Each route stores `2J+1` trained scalar parameters and `J+1` optimizer scalars, for `8*(3J+2)` persistent numeric array bytes. Initialization draws J uniforms per route. Each training row uses J factor gradient evaluations, ridge terms, coordinate clips, squared-gradient accumulator updates and factor parameter updates. A ticket holds a J-byte sign array, the scalar projection, logit and probability, and binding metadata. Numerical temporaries scale linearly in width. Byte counts exclude transient allocations and Python object overhead. Warm work and deployment work are reported separately. The fixed architecture draws on [Rendle (2010)](https://www.ismll.uni-hildesheim.de/pub/pdfs/Rendle2010FM.pdf).

An arbitrary pair coefficient is a product of two shared coordinates. Two disjoint nonzero coefficients imply four nonzero coordinates and induce cross-pair terms. A single interaction, in contrast, has a two-coordinate representation. Predictive results also depend on this particular initializer, online optimizer and finite training horizon.
