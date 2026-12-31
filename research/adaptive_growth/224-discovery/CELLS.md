# Local lower bounds with a moving cap

Start with the [blocked path certificate](../112-discovery/memory.tex).
Use its prices as proposed transfers. For every round calculate the
actual cap separately at each of h, f, g, J. Include up to eight
output cells on eight rows. Minimize total excess length among
prefix lengths through that cap. At an empty receiver the test
for a book with at least three leaves remains valid using indicators
of lengths at least two, so the earlier convex split also applies.
First test without that refinement. Compare with the schedule floors
of [#216](../212-discovery/README.md), including partial masks.

For full storage test a different approach. Keep both first tables
for the two values of W fixed across Y groups. Price the next odd
calculation conditional on the very table used by the adjacent
even output, and price a missing reference when the first fresh sign
changes. Use the [parity comparison](../176-discovery/plain.tex)
as a control. Test fresh, delayed and joint collisions. Preserve
both failures and certificates, with downward rounding for costs.
