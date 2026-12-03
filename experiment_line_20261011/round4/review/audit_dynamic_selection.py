"""Read-only reconstruction of the dynamic hyperparameter selector."""
import sys,json,time,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import audit_study as a
a.guard();tic=time.perf_counter();a.verify_signature();r=a.ROOT;selections=a.read(r/'results/select_dynamic/selections.json');out={}
for arm in ['cached','screened','grow_only']:
 rows=a.read(r/'results'/('tune_'+arm)/'summary.json');options=a.choices(rows,arm);a.eq(selections[arm],{'selected':options[0],'options':options});out[arm]=options[0]
result={'status':'passed','selected':out,'selection_work':648,'score_source':'All six configurations × two tuning seeds per procedure, outer-development CE only','selector_source_sha256':a.sha(r/'code/study.py'),'clearance_sha256':a.sha(r/'REVIEW_CLEARANCE.json'),'selections_sha256':a.sha(r/'results/select_dynamic/selections.json'),'script_sha256':a.sha(__file__),'training_updates':0,'forward_calls':0,'test_access':False,'seconds':time.perf_counter()-tic}
p=r/'review/DYNAMIC_SELECTION_AUDIT.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
