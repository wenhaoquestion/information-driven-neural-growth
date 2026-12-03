#!/usr/bin/env python3
"""Standard-library envelope; only its child performs numerical work."""
import json
from pathlib import Path
import subprocess
import sys
import time
from datetime import datetime, timezone

here = Path(__file__).resolve().parent
phase = sys.argv[1]
assert phase in ("smoke","dev","eval","analysis")
out = here/phase
out.mkdir(exist_ok=True)
command = [sys.executable,str(here/("analyze.py" if phase=="analysis" else "run.py"))]
if phase != "analysis":
    command.append(phase)
started = datetime.now(timezone.utc).isoformat()
tick = time.perf_counter()
with open(out/"execution.log","x") as log:
    process = subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,bufsize=1)
    for line in process.stdout:
        log.write(line);log.flush()
        print(line,end="",flush=True)
    code = process.wait()
record = dict(command=command,started_utc=started,finished_utc=datetime.now(timezone.utc).isoformat(),
              exit_code=code,subprocess_wall_seconds=time.perf_counter()-tick,
              scope="Child interpreter/import, computation, save and shutdown; includes waiting only if child does so.")
(out/"execution.json").write_text(json.dumps(record,indent=2))
print(json.dumps(record),flush=True)
sys.exit(code)
