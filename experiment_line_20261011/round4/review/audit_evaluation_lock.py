"""Pre-evaluation hash-only lock audit. Does not open the official test payload."""
import sys,json,time
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import audit_study as a
from audit_lineage import verify_lock_lineage

def main():
 a.guard();tic=time.perf_counter();r=a.ROOT;c=a.verify_signature();lock=a.read(r/'EVALUATION_LOCK.json');a.eq(lock['signature'],c['signature']);a.eq(lock['clearance_sha256'],a.sha(r/'REVIEW_CLEARANCE.json'));verify_lock_lineage(lock,c['_independent_lineage']);a.eq(lock['test_sha256'],c['signature']['declared_test_sha256']);a.eq(lock['test_previously_decoded'],False)
 assert not (r/'results/evaluation').exists(),'evaluation must not have begun during pretest lock audit'
 expected={str(p.relative_to(r)):a.sha(p) for s in a.STAGES for p in (r/'results'/s).iterdir() if p.is_file()};a.eq(lock['files'],expected)
 prior=a.read(r/'review/ALL_STAGE_AUDIT.json');a.eq(prior['status'],'passed');a.eq(prior['clearance_sha256'],a.sha(r/'REVIEW_CLEARANCE.json'));a.eq(prior['all_pretest_work'],lock['all_pretest_work'])
 for record in prior['stages']:a.eq(record['completion_sha256'],a.sha(r/'results'/record['stage']/'completion.json'))
 # The preceding complete stage audit includes receipt/reservation cohorts and every member hash;
 # equality of completion plus all lock member hashes binds those exact audited records.
 result={'status':'passed','scope':'Exact lock coverage, clearance, lineage, current sources and prior stage-audit binding; official test bytes not opened','evaluation_lock_sha256':a.sha(r/'EVALUATION_LOCK.json'),'clearance_sha256':a.sha(r/'REVIEW_CLEARANCE.json'),'all_stage_audit_sha256':a.sha(r/'review/ALL_STAGE_AUDIT.json'),'locked_files':len(expected),'lineage_artifacts':len(lock['lineage_artifacts']),'all_pretest_work':lock['all_pretest_work'],'model_arithmetic':0,'training_updates':0,'test_payload_access':False,'script_sha256':a.sha(__file__),'seconds':time.perf_counter()-tic}
 output=r/'review/EVALUATION_LOCK_AUDIT.json';assert not output.exists();output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
