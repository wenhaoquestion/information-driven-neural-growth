"""R04-E02-R1: bounded stdlib-only regression of two scalar interfaces.
No NumPy emulation, vector selector execution, learner import, data or arrays.
"""
import ast,copy,datetime,hashlib,inspect,json,math,pathlib,resource,signal,sys,time,traceback
sys.dont_write_bytecode=True
P=pathlib.Path;HERE=P(__file__).resolve().parent;R1=HERE.parent;ROOT=R1.parents[1];PROJECT=ROOT.parents[2];CONTROL=PROJECT/'research/continuous_20261012';START=time.perf_counter();CPU=time.process_time();CHECKS=[]

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def guard():
 assert not (CONTROL/'STOP.json').exists(),'STOP override'
 v=json.loads((CONTROL/'CONTROL.json').read_text());assert v['mode']=='active' and v['round']=='round04';assert time.perf_counter()-START<60

def require(name,condition):assert condition,name;CHECKS.append(name)
def rejects(name,fn):
 try:fn()
 except FloatingPointError:CHECKS.append(name);return
 raise AssertionError(name+' did not reject')
def load_functions(path):
 tree=ast.parse(path.read_text());defs={n.name:n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))};env={'math':math,'C':6,'MIN_H':4,'MAX_H':48}
 exec(compile(ast.Module(body=[defs['choose_challenger'],defs['accept_challenger']],type_ignores=[]),str(path),'exec'),env)
 return tree,defs,env

def alarm_handler(*_):raise TimeoutError('60-second scalar review ceiling')

def main():
 guard();intent=HERE/'ATTEMPT.json';assert not intent.exists(),'Do not overwrite or automatically repeat a diagnostic attempt'
 start_record={'status':'started','created_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'limit_wall_seconds':60,'threads':1,'scope':'Only two extracted scalar functions; no learner, NumPy, arrays or raw/prediction data'};intent.write_text(json.dumps(start_record,indent=2)+'\n');signal.signal(signal.SIGALRM,alarm_handler);signal.alarm(60)
 try:
  oldpath=ROOT/'contract.py';newpath=R1/'contract.py';manifest=ROOT/'MANIFEST_v1.json';mh=sha(manifest);oldfiles=json.loads(manifest.read_text())['files'];require('frozen_manifest_exact_30_entries',len(oldfiles)==30)
  for name,h in oldfiles.items():require('frozen_entry_'+name,sha(ROOT/name)==h)
  old,olddefs,v1=load_functions(oldpath);new,newdefs,v2=load_functions(newpath);allowed={'choose_challenger','accept_challenger'};require('same_definitions',set(olddefs)==set(newdefs))
  changed=[]
  for name in olddefs:
   if ast.dump(olddefs[name])!=ast.dump(newdefs[name]):changed.append(name)
   if name not in allowed:require('unchanged_ast_'+name,ast.dump(olddefs[name])==ast.dump(newdefs[name]))
  require('exact_two_function_delta',set(changed)==allowed)
  def rest(tree):
   return [n for i,n in enumerate(tree.body) if not (i==0 and isinstance(n,ast.Expr) and isinstance(n.value,ast.Constant) and isinstance(n.value.value,str)) and not (isinstance(n,ast.FunctionDef) and n.name in allowed)]
  require('all_other_module_ast_identical',ast.dump(ast.Module(body=rest(old),type_ignores=[]))==ast.dump(ast.Module(body=rest(new),type_ignores=[])))
  require('simulate_ast_identical',ast.dump(olddefs['simulate'])==ast.dump(newdefs['simulate']))
  expected=['kind','h','hp','continuation_ce','challenger_ce','paired_mean_gain','paired_se'];require('explicit_paired_statistic_signature',list(inspect.signature(v2['accept_challenger']).parameters)==expected)
  fn=v2['accept_challenger'];base=dict(kind='grow',h=8,hp=12,continuation_ce=.5,challenger_ce=.48,paired_mean_gain=.02,paired_se=.01)
  require('valid_scalar_inputs_accept',fn(**base))
  for field in expected[3:]:
   for label,bad in [('nan',float('nan')),('positive_inf',float('inf')),('negative_inf',float('-inf'))]:
    args=base|{field:bad};rejects('reject_'+field+'_'+label,lambda args=args:fn(**args))
  rejects('negative_paired_se',lambda:fn(**(base|{'paired_se':-1e-300})))
  require('zero_and_negative_zero_se_allowed',fn(**(base|{'paired_se':0.})) and fn(**(base|{'paired_se':-0.})))
  witness_path=CONTROL/'reviews/HB05_PAIRED_SELECTION_AUDIT.json';witness=json.loads(witness_path.read_text());data=witness['synthetic_fixture'];r=witness['results'];cont=sum(data['continuation'])/2;chall=sum(data['challenger'])/2
  paired=float.fromhex(r['paired_mean_hex']);se=r['se'];threshold=.002+.5*se
  require('witness_mean_difference_hex',float(cont-chall).hex()==r['mean_difference_hex']);require('witness_threshold_hex',threshold.hex()==r['threshold_hex']);require('witness_paired_mean_hex',paired.hex()==r['paired_mean_hex'])
  require('witness_straddles_strict_boundary',paired<threshold<cont-chall)
  require('v1_witness_accepts',v1['accept_challenger']('grow',8,12,cont,chall,se) is True)
  require('r1_witness_rejects',fn('grow',8,12,cont,chall,paired,se) is False)
  # Scalar boundary fixtures are not asserted to be attainable joint loss vectors.
  threshold=.002+.5*.01
  require('growth_exact_boundary_rejects',not fn(**(base|{'paired_mean_gain':threshold})))
  require('growth_next_float_above_accepts',fn(**(base|{'paired_mean_gain':math.nextafter(threshold,math.inf)})))
  require('growth_next_float_below_rejects',not fn(**(base|{'paired_mean_gain':math.nextafter(threshold,-math.inf)})))
  delete=dict(kind='delete',h=8,hp=7,continuation_ce=.5,challenger_ce=.5005,paired_mean_gain=-.002,paired_se=.1)
  require('deletion_exact_boundary_accepts',fn(**delete))
  require('deletion_next_float_more_negative_rejects',not fn(**(delete|{'paired_mean_gain':math.nextafter(-.002,-math.inf)})))
  require('deletion_next_float_less_negative_accepts',fn(**(delete|{'paired_mean_gain':math.nextafter(-.002,math.inf)})))
  require('independent_ce_cannot_override_failed_paired_gate',not fn(**(base|{'paired_mean_gain':0.})))
  require('eligible_paired_gain_does_not_override_worse_ce_score',not fn(**(base|{'challenger_ce':.6})))
  require('independent_ce_score_can_choose_eligible_delete',fn(**delete))
  def equal_score(kind,h,hp):
   ce0=.25-.001*h;ce1=.25-.001*hp;require('exact_score_tie_'+str((h,hp)),ce0+.001*h==ce1+.001*hp==.25)
   return fn(kind,h,hp,ce0,ce1,.02,0.)
  require('score_tie_prefers_smaller_challenger_width',equal_score('delete',8,7))
  require('score_tie_rejects_larger_challenger_width',not equal_score('grow',8,12))
  require('same_score_width_prefers_continuation_order0',not equal_score('grow',8,8))
  # All actually computed norms must be validated, including ineligible rows.
  units=[{'id':id,'born':0,'norm2':2.} for id in [9,5,7,3,11]]
  require('stable_id_tie_not_storage_row',v2['choose_challenger'](1,8,units)==('delete',1,3))
  require('stable_id_tie_permutation_invariant',v2['choose_challenger'](1,8,list(reversed(units)))==('delete',1,3))
  mixed=copy.deepcopy(units);mixed[0]['born']=8;mixed[0]['norm2']=0.
  require('valid_young_low_norm_excluded',v2['choose_challenger'](1,8,mixed)==('delete',1,3))
  for label,bad in [('nan',float('nan')),('positive_inf',float('inf')),('negative_inf',float('-inf')),('negative',-1e-300)]:
   rows=copy.deepcopy(mixed);rows[0]['norm2']=bad
   require('v1_ignored_invalid_ineligible_'+label,v1['choose_challenger'](1,8,rows)==('delete',1,3))
   rejects('r1_rejects_invalid_ineligible_'+label,lambda rows=rows:v2['choose_challenger'](1,8,rows))
   rows2=copy.deepcopy(units);rows2[0]['norm2']=bad;rejects('r1_rejects_invalid_eligible_'+label,lambda rows2=rows2:v2['choose_challenger'](1,8,rows2))
  young=[{'id':u['id'],'born':8,'norm2':1.} for u in units];require('all_valid_young_returns_none',v2['choose_challenger'](1,8,young) is None);young[0]['norm2']=float('nan');rejects('all_young_invalid_still_fails_before_eligibility_return',lambda:v2['choose_challenger'](1,8,young))
  # Existing metadata legality skips imply norms need not be computed in these cases.
  require('growth_slot_does_not_inspect_deletion_norms',v2['choose_challenger'](0,4,[{'id':i,'born':0} for i in range(8)])==('grow',4,None))
  require('minimum_width_skips_before_norm_computation',v2['choose_challenger'](1,8,[{'id':i,'born':0} for i in range(4)]) is None)
  # Analytical absolute-clock proof for the fixed pattern: no full64 rerun.
  ends=(20,40,60,80,100,120);births=[0];clock=[]
  for slot,end in enumerate(ends):
   event=end//5
   if slot%2==0:births.append(event)
   else:
    ages=[event-b for b in births];require('all_possible_births_eligible_at_delete_'+str(end),min(ages)>=2);clock.append({'deletion_end_epoch':end,'event_clock':event,'possible_retained_birth_clocks':list(births),'minimum_possible_age':min(ages),'eligibility_threshold':2})
  require('clock_minimum_age_four',all(x['minimum_possible_age']==4 for x in clock))
  # Byte preservation checks repeat after extracted-function execution.
  require('manifest_bytes_unchanged',sha(manifest)==mh)
  for name,h in oldfiles.items():require('post_frozen_entry_'+name,sha(ROOT/name)==h)
  original=PROJECT/'experiment_line_20261011/round2/code/controller.py';require('original_selector_source_binding',sha(original)==witness['source_bindings']['experiment_line_20261011/round2/code/controller.py']['sha256'])
  # Source inspection, not imported/executed original NumPy selector.
  selector=ast.parse(original.read_text());sel=next(n for n in selector.body if isinstance(n,ast.FunctionDef) and n.name=='select_candidate');require('original_selector_has_elementwise_gain_source',any(isinstance(n,ast.Assign) and isinstance(n.value,ast.BinOp) and isinstance(n.value.op,ast.Sub) and any(isinstance(t,ast.Name) and t.id=='gain' for t in n.targets) for n in ast.walk(sel)))
  guard();out={'status':'passed','created_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'Narrow two-function scalar regression; no actual 662-row numerical equivalence claim','checks':CHECKS,'checks_passed':len(CHECKS),'source_sha256':{'frozen_v1_contract':sha(oldpath),'r1_contract':sha(newpath),'source_diff':sha(R1/'SOURCE_DIFF.patch'),'original_selector_source':sha(original),'coordinator_paired_witness':sha(witness_path),'frozen_manifest':mh,'regression_script':sha(P(__file__))},'frozen_manifest_files_verified_before_and_after':30,'changed_function_asts':changed,'module_docstring_changed_only_outside_two_functions':ast.get_docstring(old)!=ast.get_docstring(new),'cost_functions_constants_simulate_ast_unchanged':True,'witness':{'continuation_ce':cont,'challenger_ce':chall,'paired_mean_gain':paired,'paired_se':se,'paired_mean_hex':paired.hex(),'independent_mean_difference_hex':(cont-chall).hex(),'threshold_hex':(.002+.5*se).hex(),'v1_accept':True,'r1_accept':False,'original_numpy_selector_result':'Prior coordinator receipt says continuation; original selector not executed here','limitation':'Two-value scalar fixture only; no proof of bitwise behavior for the actual 662-row NumPy reduction or an attainable training trajectory'},'analytical_deletion_clocks':clock,'wall_seconds':time.perf_counter()-START,'cpu_seconds':time.process_time()-CPU,'peak_rss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'limits':{'wall_seconds':60,'threads':1},'full64_simulation_runs':0,'learner_imports':0,'numpy_imports_or_emulation':0,'learner_optimizer_forward_calls':0,'model_array_loads':0,'raw_data_test_prediction_reads':0,'original_files_written':0}
  p=HERE/'REGRESSION.json';assert not p.exists();p.write_text(json.dumps(out,indent=2)+'\n');start_record.update(status='passed',wall_seconds=time.perf_counter()-START,cpu_seconds=time.process_time()-CPU,output_sha256=sha(p),checks_passed=len(CHECKS));intent.write_text(json.dumps(start_record,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='checks'},indent=2))
 except BaseException as exc:
  failure={'status':'failed_no_automatic_retry','error':repr(exc),'traceback':traceback.format_exc(),'completed_checks':CHECKS,'wall_seconds':time.perf_counter()-START,'cpu_seconds':time.process_time()-CPU,'learner_or_numpy_calls':0,'raw_data_model_prediction_access':0};(HERE/'FAILURE.json').write_text(json.dumps(failure,indent=2)+'\n');start_record.update(status='failed_preserved',failure_sha256=sha(HERE/'FAILURE.json'));intent.write_text(json.dumps(start_record,indent=2)+'\n');raise
 finally:signal.alarm(0)
if __name__=='__main__':main()
