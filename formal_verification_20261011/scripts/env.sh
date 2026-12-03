# Source this file from any working directory. No profile or global environment is changed.
TASK_FORMAL_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]:-${(%):-%x}}")/.." && pwd)"
export PATH="$TASK_FORMAL_ROOT/toolchain/lean-4.34.1-darwin_aarch64/bin:$PATH"
export MATHLIB_CACHE_DIR="$TASK_FORMAL_ROOT/toolchain/mathlib-cache"
export ELAN_HOME="$TASK_FORMAL_ROOT/toolchain/elan"
export LEAN_NUM_THREADS=2
export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
