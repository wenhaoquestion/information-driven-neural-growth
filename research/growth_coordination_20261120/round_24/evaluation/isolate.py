"""Enforce and log the registered project file boundary around the trusted numerical worker."""
from pathlib import Path
import json
import os
import runpy
import sys
import sysconfig
import zoneinfo

stage=Path.cwd().resolve()
definition=json.loads((stage/"boundary_config.json").read_bytes())
inputs={str((stage/k).resolve()) for k in definition["inputs"]}
out=(stage/"output").resolve();out.mkdir(exist_ok=True)
system={Path(sys.prefix).resolve(),Path(sys.base_prefix).resolve(),*(Path(s).resolve() for s in zoneinfo.TZPATH)}
for k in ("stdlib","platstdlib","purelib","platlib"):
    s=sysconfig.get_path(k)
    if s:system.add(Path(s).resolve())
system.update((Path("/System/Library"),Path("/usr/share/locale")))
opened=set();rejected=[]
def hook(event,args):
    if event=="open":
        name,mode,flags=args
        if isinstance(name,int):return
        path=Path(os.fsdecode(name)).resolve()
        writes=bool(flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND))
        if path.is_relative_to(out):return
        if not writes and str(path) in inputs:
            opened.add(str(path.relative_to(stage)));return
        if not writes and (str(path)=="/dev/null" or any(path.is_relative_to(s) for s in system)):return
        rejected.append(path.name)
        raise PermissionError("file outside registered learner inputs: "+path.name)
    if event in ("subprocess.Popen","socket.connect","os.system","os.fork","os.exec","os.posix_spawn"):
        raise PermissionError("external operation outside frozen worker contract: "+event)

sys.addaudithook(hook)
sentinels=("assessment.csv.gz","counter_raw.csv.gz","day_mask.csv","historical_outcomes.json","alternate_scenario_feedback.csv.gz")
for name in sentinels:
    try:(stage/name).read_bytes()
    except PermissionError:pass
    else:raise RuntimeError("unexpected access to held-out probe")
module=stage/definition["module"]
sys.path.insert(0,str(module.parent))
sys.argv=[str(module),*definition["arguments"]]
runpy.run_path(str(module),run_name="__main__")
project_reads=sorted(opened)
# CPython importlib can first test source-bytecode cache paths; -B prevents writes.
unexpected=[v for v in rejected if not v.endswith(".pyc") and v not in sentinels]
if unexpected:raise RuntimeError("unexpected denied worker file access: "+str(unexpected))
(out/"boundary.json").write_text(json.dumps(dict(scenario=definition["scenario"],action=definition["action"],
    allowed_project_inputs=sorted(definition["inputs"]),opened_project_inputs=project_reads,denied_data_probes=list(sentinels),
    unexpected_denials=unexpected,isolated_interpreter=bool(sys.flags.isolated),
    scope="Frozen Python code, audited file opens with read-only Python/time zone dependencies, permitted output directory, historical calendar/feature/committed bank arrays and one feedback-only tape. No raw City counts, assessment, historical scores or holdout masks staged."),indent=2)+"\n")
