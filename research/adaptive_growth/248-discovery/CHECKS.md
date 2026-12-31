# Numerical checks

The first attempt at a common coefficient denominator in prices.py
was 3200. The assertion in menu() stopped at 27/32 because
3200 times the lag weight is 1012.5 there. Use 6400 throughout.
No table from that first attempt was published. Retain the exact
coefficient assertion. The tariff and calibration costs are separate.

The earlier [two-path argument](../200-discovery/SIDE.md) motivates
the lower bound. This implementation allows all 4,140 partitions
of eight rows, including five through eight leaves when both hops
can use depth three. It gives the wider cap to everyone, even on
decline, and omits nonnegative lease and movement fees. The upper
bills charge both when applicable. No prior lower table at a
different posterior is interpolated.

The independent check uses subset partitions, recursive binary
trees and pairwise distances. It treats scalar prices as proposed
deductions and tests them in every reference context. For a mask
with incomplete paths it checks two different reference means.
Only the stronger **whole** inequality for the same mask is used.
Prices are in trillionths. Cell, context and mean lower costs are
rounded down. All quoted decisions use rational arithmetic.
