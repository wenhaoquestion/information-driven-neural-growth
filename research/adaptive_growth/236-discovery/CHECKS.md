# Rechecking the close comparison

All calculations use the released sign process. No sampling. For
11 on start A the first test scales M, A, B and D of #112 by
87 percent, rounding down, and leaves c unchanged. The charges
are proposals. Only the transfer identities and integer tables
matter for the proof. On 30, 31 and 63 the final test uses the
[listed replacements](prices.json) from a numerical cutting plane
search over local minima. Each entry gives two advances followed
by rows of t, i, M, A, B, c, D in billionths (t and i unscaled).
On 27 and 47 keep the scaled test with the [joint cost](PAIR.md)
and the two zero M entries. Other advances are 0.02. No solver
or search optimality is needed.

[posterior.patch](posterior.patch) specializes fresh copies of both
grouped calculations of #229. It rescales both loss implementations,
removes unused terminal calculations, allows the advance to vary and
allows separate disclosure of the second lag. The original tables
remain unchanged. [relay.py](relay.py) uses restricted growth strings
and weighted first and second moments. [audit.py](audit.py) uses
partitions by subsets, binary tree recursion and pair distances. It
also prices all six-slot routes against the bound that allows any
location pair per request after charging for just one move.

The first audit assertion comparing narrow phases failed on mask
27. In paired(), giving residual weights from the first four rows
of the eight-row table orders them by Y,W. After conditioning on W
they must be ordered by r,Y. Taking alternate rows fixes the weights
for both W values, which are equiprobable. The primary certificate
is unchanged. The assertion is retained in the full reproduction.
