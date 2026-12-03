"""Independent stdlib scalar/shape audit of the sole R04-E02 candidate.
No learners, numerical libraries, arrays, data tables or predictions are used.
"""
import ast,copy,datetime,hashlib,importlib.util,itertools,json,math,pathlib,resource,sys,time,traceback
sys.dont_write_bytecode=True
P=pathlib.Path;ROOT=P(__file__).resolve().parents[1];PROJECT=ROOT.parents[2];CONTROL=PROJECT/'research/continuous_20261012';START=time.perf_counter();CPU=time.process_time();CHECKS={}
def guard():
 assert not (CONTROL/'STOP.json').exists();v=json.loads((CONTROL/'CONTROL.json').read_text());assert v['mode']=='active' and v['round']=='round04';assert time.perf_counter()-START<120
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def eq(a,b):assert a==b,(a,b)
def addcheck(name,count=1):CHECKS[name]=CHECKS.get(name,0)+count
def fails(fn):
 try:fn()
 except (AssertionError,FloatingPointError,ValueError):return
 raise AssertionError('Expected rejection')
def main():
 guard();source=ROOT/'contract.py';tree=ast.parse(source.read_text());imports=[]
 for node in ast.walk(tree):
  if isinstance(node,ast.Import):imports.extend(x.name for x in node.names)
  elif isinstance(node,ast.ImportFrom):imports.append(node.module)
 eq(set(imports),{'dataclasses','fractions','math'})
 spec=importlib.util.spec_from_file_location('scalar_cost_reviewed',source);c=importlib.util.module_from_spec(spec);sys.modules[spec.name]=c;spec.loader.exec_module(c)
 raw=json.loads((ROOT/'runs/attempt_002/SIMULATION.json').read_text());receipt=json.loads((ROOT/'runs/attempt_002/RESOURCE.json').read_text());eq(receipt['source_sha256']['contract.py'],sha(source));eq(receipt['source_sha256']['simulate.py'],sha(ROOT/'simulate.py'))
 # Independently expanded integer polynomials, including shared checks/reductions.
 ep=lambda h:877638*h+374336
 cp=lambda h:61634*h+60467
 gate=lambda h:60242*h+55621
 state=lambda h:352*h+128
 init=lambda h:696*h+346170
 output=lambda h:62805*h+61412
 fixed=lambda h:106920911*h+48708577
 transition=lambda h,hp:696*(h+hp)+208
 proposal=lambda h,hp,kind:282650*h+1521196+72*(hp-h)+24*(hp-h)**2 if kind=='grow' else 370*h+136
 decision=lambda h:512+6*h
 stream=15575
 extra=lambda h,hp,k:2*ep(hp)+transition(h,h)+transition(h,hp)+state(h)+state(hp)+proposal(h,hp,k)+gate(h)+gate(hp)+7975
 for h in range(4,49):
  for own,declared in [(ep(h),c.epoch_cost(h)),(cp(h),c.checkpoint(h)),(gate(h),c.gate(h)),(state(h),c.state_check(h)),(init(h),c.initialization(h)),(output(h),c.output_cost(h)),(fixed(h),c.fixed_cost(h))]:eq(own,declared);addcheck('independent_primitive_polynomials')
  if h<48:
   hp=min(h+4,48);eq(proposal(h,hp,'grow'),c.proposal_cost(h,hp,'grow'));eq(extra(h,hp,'grow'),c.contest_extra(h,hp,'grow'));addcheck('growth_extras',2)
  if h>4:eq(extra(h,h-1,'delete'),c.contest_extra(h,h-1,'delete'));addcheck('deletion_extras')
 eq(c.stream_epoch(),stream)
 def remain(end):return sum(x>end for x in c.EVENT_ENDS)*decision(48)
 def tail(h,end,m):return (120-end)*(ep(h)+stream)+(120-end)//5*cp(h)+output(m)+remain(end)
 cap=115*fixed(16)//100;extracap=15*fixed(16)//100;eq(cap,2023359625);eq(extracap,263916472)
 for path in raw['paths']:
  guard();ledger={'initialization_validation':init(8),'checkpoints':cp(8)};width=8;widest=8;extra_used=0;checkpoints={0:8};nextid=8;units=list(range(8))
  def pay(name,n):ledger[name]=ledger.get(name,0)+n
  e=0
  while e<120:
   if e+2 in c.EVENT_ENDS:
    slot=c.EVENT_ENDS.index(e+2);event=path['events'][slot];h=width;kind='grow' if slot%2==0 else 'delete';hp=h+4 if kind=='grow' else h-1;pay('decision_detector',decision(h));extra_used+=decision(h);reserve=2*(ep(h)+stream)+extra(h,hp,kind)+cp(max(h,hp))+tail(max(h,hp),e+2,max(widest,hp,h));permitted=sum(ledger.values())+reserve<=cap and extra_used+extra(h,hp,kind)+remain(e+2)<=extracap
    eq(event['total_if_reserved_with_tail'],sum(ledger.values())+reserve);eq(event['budget_permitted'],permitted);eq(event['width_before'],h)
    if permitted:
     pay('proposal_or_deletion_norm',proposal(h,hp,kind));pay('structure_copy_and_checks',transition(h,h)+transition(h,hp)+state(h)+state(hp));pay('challenger_training',2*ep(hp));pay('candidate_final_gates',gate(h)+gate(hp));pay('candidate_selection',7975);extra_used+=extra(h,hp,kind)
     if path['flags'][slot]:
      width=hp
      if kind=='grow':units+=list(range(nextid,nextid+4));nextid+=4
      else:units.remove(min(units))
    pay('ordinary_and_continuation_training',2*ep(h));pay('epoch_streams',2*stream);e+=2;widest=max(widest,width);pay('checkpoints',cp(width));checkpoints[e]=width;eq(event['executed_total_before_output'],sum(ledger.values()))
   else:
    pay('ordinary_and_continuation_training',ep(width));pay('epoch_streams',stream);e+=1
    if e%5==0:pay('checkpoints',cp(width));checkpoints[e]=width
  eq(ledger,path['projected_ledger_before_output']);eq(units,path['retained_ids']);eq(nextid,path['next_id']);eq(extra_used,path['extra_used']);eq({str(k):v for k,v in checkpoints.items()},path['checkpoint_widths'])
  for option in path['selected_checkpoint_options']:
   h=checkpoints[option['selected_epoch']];total=sum(ledger.values())+output(h);eq(total,option['projected_complete_fit_work']);eq(fixed(h),option['matched_scratch_work']);eq(100*total<=115*fixed(h),option['passes_cost_only']);assert total<=cap;addcheck('all_checkpoint_output_accounting')
  addcheck('independent_history_ledgers')
 # Inductive reservation inequality, including retained wider output checkpoints.
 for end in c.EVENT_ENDS:
  for h in range(4,49):
   for largest in range(h,49):
    for kind,hp in [('grow',min(48,h+4)),('delete',max(4,h-1))]:
     if hp==h:continue
     w=max(h,hp);bound=2*(ep(h)+stream)+extra(h,hp,kind)+cp(w)+tail(w,end,max(largest,w))
     for accepted in [False,True]:
      actual=hp if accepted else h;cost=2*(ep(h)+stream)+extra(h,hp,kind)+cp(actual)+tail(actual,end,max(largest,actual));assert cost<=bound;addcheck('tail_reservation_dominates_both_outcomes')
 # Fault-injection of tighter budget values only: unchanged proposer/cadence.
 node=copy.deepcopy(next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='simulate'));node.name='stress_simulate'
 class CapInjection(ast.NodeTransformer):
  def visit_Assign(self,n):
   self.generic_visit(n)
   if len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ['cap','extra_cap']:n.value=ast.Name(id='_TEST_'+n.targets[0].id.upper(),ctx=ast.Load())
   return n
 node=ast.fix_missing_locations(CapInjection().visit(node));env=dict(vars(c));exec(compile(ast.Module(body=[node],type_ignores=[]),'budget_boundary_fixture','exec'),env)
 regimes=[]
 for name,testcap,testextra in [('total_refusal',fixed(8)+6*decision(48),extracap),('extra_refusal',cap,6*decision(48)),('tight_both',fixed(8)+6*decision(48),6*decision(48))]:
  env['_TEST_CAP']=testcap;env['_TEST_EXTRA_CAP']=testextra
  for flags in itertools.product((False,True),repeat=6):
   p=env['stress_simulate'](flags);assert len(p['checkpoint_widths'])==25 and p['projected_ledger_before_output']['epoch_streams']==120*stream;assert all(o['projected_complete_fit_work']<=testcap for o in p['selected_checkpoint_options']);assert p['extra_used']<=testextra;assert all(not e['budget_permitted'] for e in p['events']);assert 'proposal_or_deletion_norm' not in p['projected_ledger_before_output'];addcheck('forced_refusal_full_horizon')
  regimes.append({'name':name,'cap':testcap,'extra_cap':testextra,'histories':64,'all_contests_refused_before_proposal':True})
 for i in range(1,100):
  assert c.affordable(i,100-i,100,i,50-i,50,100);assert not c.affordable(i,101-i,100,i,50-i,50,100);assert not c.affordable(i,100-i,100,i,51-i,50,100);addcheck('integer_budget_boundary',3)
 # Failure lower bound, conservative charge, and irrevocable in-memory stop.
 for completed in [0,1,59,60]:
  l=c.Ledger(100);l.add('prefix',10);l.fail('adversarial_partial',60,completed);eq(l.failure['completed_lower_bound'],10+completed);eq(l.failure['conservative_charged_total'],70);eq(l.failure['remaining_declared_proxy_reservation_upper'],60-completed);eq(l.failure['unmetered_inflight_work'],'unknown');fails(lambda:l.add('forbidden',0));addcheck('partial_failure_accounting')
 # Causal rule tests use synthetic scalar norms, not hypothetical future losses.
 units=[{'id':7,'born':0,'norm2':2.},{'id':1,'born':8,'norm2':0.},{'id':3,'born':0,'norm2':2.},{'id':9,'born':0,'norm2':4.},{'id':11,'born':0,'norm2':5.}]
 eq(c.choose_challenger(1,8,units),('delete',1,3));units[2]['norm2']=float('nan');fails(lambda:c.choose_challenger(1,8,units));addcheck('causal_eligibility_tie_and_nonfinite_failure',2)
 summary=raw['summary'];eq(summary['terminal_cost_pass_histories'],52);eq(summary['terminal_cost_fail_histories'],12);eq(summary['all_checkpoint_choices_cost_pass'],892);eq(summary['all_checkpoint_choices_cost_fail'],708)
 assert all(sum(e['budget_permitted'] for e in p['events'])==6 for p in raw['paths'])
 files=['contract.py','simulate.py','DESIGN_INTENT_v1.json','runs/attempt_002/SIMULATION.json','runs/attempt_002/RESOURCE.json','source_review/COST_SOURCE_REVIEW.md','source_review/STATE_SOURCE_REVIEW.md']
 out={'status':'passed','scope':'One candidate; independent scalar formulas, complete hypothetical histories and isolated budget fault injections only','checks':CHECKS,'total_assertion_groups':sum(CHECKS.values()),'sources':{n:sha(ROOT/n) for n in files},'current_default_caps':{'fixed16':fixed(16),'total':cap,'extra':extracap},'boundary_stress_regimes':regimes,'default_all_six_contests_permitted':True,'matched_width_counterexamples':summary['named_regimes'],'terminal_cost_fail_histories':12,'all_checkpoint_cost_fail_choices':708,'ratio_range':summary['ratio_range_over_all_hypothetical_choices'],'guarantee_scope':'Declared arithmetic proxy only. No matched selected-width ratio, quality, unit-utility, real-machine bound, or durable runtime failure guarantee.','model_imports':0,'model_array_loads':0,'raw_data_or_test_decodes':0,'prediction_reads':0,'learner_optimizer_forward_calls':0,'wall_seconds':time.perf_counter()-START,'cpu_seconds':time.process_time()-CPU,'peak_rss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'script_sha256':sha(P(__file__))}
 p=ROOT/'review/ADVERSARIAL_CHECKS.json';assert not p.exists();p.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k not in ['matched_width_counterexamples','sources']},indent=2))
if __name__=='__main__':
 try:main()
 except BaseException as e:
  (ROOT/'review/ADVERSARIAL_FAILURE.json').write_text(json.dumps({'error':repr(e),'traceback':traceback.format_exc(),'wall_seconds':time.perf_counter()-START,'cpu_seconds':time.process_time()-CPU,'model_calls':0},indent=2)+'\n');raise
