# Initial environment checks

- Read-only `sysctl -n hw.memsize hw.ncpu` was denied by the sandbox. Memory capacity was therefore not inferred from this command; Python reports 8 CPUs.
- Import of `threadpoolctl` raised `ModuleNotFoundError`. No package was installed. CPU numerical thread limits are requested through environment variables and recorded; no runtime threadpool inspection is claimed.
- Initial matplotlib import attempted its default cache outside the write boundary and reported it was not writable, then used a system temporary cache. Subsequent commands explicitly set MPLCONFIGDIR inside this directory.

These failures occurred before any study trajectory; no scientific seed was removed.
