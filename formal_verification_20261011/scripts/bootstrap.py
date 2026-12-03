"""Optional task-local reinstall of the exact official macOS ARM64 toolchain.

Uses no global package manager, profile edits or unpinned dependency updates.
Requires network access, git, curl, tar and zstd. Existing matching files are reused.
"""
from pathlib import Path
import hashlib, os, platform, re, subprocess, sys

root = Path(__file__).resolve().parents[1]
version = '4.34.1'
archive_name = f'lean-{version}-darwin_aarch64.tar.zst'
expected = '65f22a4f047738ec742667b3247e836a86ebf06eabc12655c3dee00637e37866'
url = f'https://github.com/leanprover/lean4/releases/download/v{version}/{archive_name}'
if platform.system() != 'Darwin' or platform.machine() != 'arm64':
    raise SystemExit('This recorded binary/digest is for macOS ARM64 only. Obtain the same official Lean version for your platform and verify its official asset digest.')
downloads = root/'toolchain/downloads'
downloads.mkdir(parents=True, exist_ok=True)
archive = downloads/archive_name
if not archive.exists():
    subprocess.run(['curl', '-fL', '--retry', '3', '-o', str(archive), url], check=True)
actual = hashlib.file_digest(archive.open('rb'), 'sha256').hexdigest()
if actual != expected:
    raise SystemExit(f'Archive checksum mismatch: {actual}')
binary_dir = root/f'toolchain/lean-{version}-darwin_aarch64/bin'
if not (binary_dir/'lean').exists():
    subprocess.run(['tar', '--zstd', '-xf', str(archive), '-C', str(root/'toolchain')], check=True)
subprocess.run([sys.executable, str(root/'scripts/fetch_dependencies.py')], check=True)
env = os.environ.copy()
env.update(PATH=str(binary_dir)+os.pathsep+env['PATH'],
           MATHLIB_CACHE_DIR=str(root/'toolchain/mathlib-cache'), LEAN_NUM_THREADS='2')
imports = sorted({m for p in (root/'lean/Project').glob('*.lean')
                  for m in re.findall(r'^import (Mathlib\.\S+)', p.read_text(), re.M)})
subprocess.run(['lake', 'exe', 'cache', 'get', *imports],
               cwd=root/'lean', env=env, check=True)
print('Pinned installation available. Run scripts/build_verify.py --clean next.')
