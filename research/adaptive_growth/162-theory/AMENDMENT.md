# Independent mixture correction · 30 December 2026 Pacific

The first [solver checkpoint](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/bf8ef922ef13b412b4965a1cd16f596c4be17c6d) overstated the effect of independent contamination. Supersede its positive-mixture calculations and all six mixture cutoffs. Targeted and zero-contamination values are unchanged. The frozen protocol is unchanged.

For the extremal mixture component the product is positive on half the mass or negative on half the mass, with the remainder zero. Each nonzero product probability therefore moves **1/4** from the component midpoint. The former conversion used the full distance 1/2 between opposite extremes. The effective displacement is 2η/(κ(1−η)). Recompute every result using the corrected conversion.

The raw sign check failed at all six former mixture upper endpoints. To repeat the first failure from the final study folder, condition on zero and unit retention with the adverse signs of the shift.

```bash
python3.12 -B - <<'PY'
from verify import L, Q, price
eta = Q("0.06169084128517305")
law = [(0, 1, 1-L), (1, 0, L)]
print(price("mixture", "full", False, eta, law).bounds(17))
PY
```

Here the second coordinate chooses the direction only. The net conditional price is between 0.08662386300920973 and 0.08662386300920974. A cutoff would require zero. The corrected cutoff is enclosed by 0.11576355973181237 and 0.11576355973181238. Direct construction of all nine cells gives opposite signs at the new bracket ends for every timing and control.

| File | Previous SHA-256 | Corrected SHA-256 |
| --- | --- | --- |
| solve.py | `917385f6d536498cc7e1cfd76402fcaeceedbd9a82da2eb83ba41f3cfa2122f4` | `11f58b6455210f97c28db39fbe5d68b9f718cbdf3ef978c836a8ad61d182f250` |
| certificate.csv | `90e7ae08af6fa844ca1b85d59852e4dded9915f20429ea1a1be09a581e5380f3` | `38131ca41c5eed472b60254da345f027cc8bd286096b5c8381b4451e3df75009` |
