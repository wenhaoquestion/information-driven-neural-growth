"""Single authorized independent test audit, with durable attempt/failure evidence."""
import os
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS']:os.environ[k]='1'
import sys,json,time,hashlib,traceback,runpy,resource
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
r=Path(__file__).resolve().parents[1];review=r/'review';control=r.parents[1]/'research/continuous_20261012'
assert not (control/'STOP.json').exists();c=json.loads((control/'CONTROL.json').read_text());assert c['mode']=='active' and c['round']=='round04'
assert (r/'results/evaluation/completion.json').exists() and (r/'results/analysis/completion.json').exists()
attempt=review/'TEST_AUDIT_RUN.json';assert not attempt.exists() and not (review/'TEST_AUDIT.json').exists(),'No repeat official-test audit'
start=time.perf_counter();record={'status':'started','authorized_by':'Explicit parent message after successful locked evaluator and analyzer completion','script_sha256':hashlib.sha256((review/'audit_test_once.py').read_bytes()).hexdigest(),'official_test_decode_attempts':0,'training_updates':0};attempt.write_text(json.dumps(record,indent=2)+'\n')
original=np.loadtxt
def tracked(path,*args,**kwargs):
 if Path(path).name=='sat.tst':
  assert record['official_test_decode_attempts']==0,'No second test decode';record['official_test_decode_attempts']+=1;attempt.write_text(json.dumps(record,indent=2)+'\n')
 return original(path,*args,**kwargs)
np.loadtxt=tracked;sys.argv=['audit_test_once.py','--authorized-evaluation-complete','--output','TEST_AUDIT.json'];sys.path.insert(0,str(review))
try:
 runpy.run_path(str(review/'audit_test_once.py'),run_name='__main__');record['status']='passed'
except BaseException as exc:
 record['status']='failed_no_automatic_retry';record['error']=repr(exc);record['traceback']=traceback.format_exc();tb=exc.__traceback__;scope={}
 while tb:
  if tb.tb_frame.f_code.co_name=='main':scope=tb.tb_frame.f_locals
  tb=tb.tb_next
 partial={k:scope[k] for k in ['rows','primary','secondary','auditwork','evalwork','result'] if k in scope};partial['completed_unique_predictions']=len(scope.get('cache',{}));(review/'TEST_AUDIT_PARTIAL.json').write_text(json.dumps(partial,indent=2)+'\n')
 arrays={}
 for name,value in scope.get('cache',{}).items():arrays[name+'_prob']=value[0];arrays[name+'_ce']=value[1]
 if arrays:np.savez_compressed(review/'TEST_AUDIT_PARTIAL.npz',**arrays)
 raise
finally:
 np.loadtxt=original;record['seconds']=time.perf_counter()-start;record['peak_rss_bytes']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss;attempt.write_text(json.dumps(record,indent=2)+'\n')
