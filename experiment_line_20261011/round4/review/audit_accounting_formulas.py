"""Independent closed-form reconstruction; no dataset/model training/test loads."""
import sys,json,pathlib,hashlib,math
sys.dont_write_bytecode=True
ROOT=pathlib.Path(__file__).resolve().parents[1]
CONTROL=ROOT.parents[1]/'research/continuous_20261012'
assert not (CONTROL/'STOP.json').exists() and json.loads((CONTROL/'CONTROL.json').read_text())['mode']=='active'
sys.path.insert(0,str(ROOT/'code'))
import study as s
import analyze as a
n,ng,nd=3102,662,671
rows=[]
for h in [8,12,16,24,32]:
 p=43*h+6;state_copy=32*p+16*h+16
 # 25 batches, including a 30-example last batch; optimizer arithmetic charged per batch.
 epoch=n*(267*h+94)+25*(30*p)
 metric=lambda m:m*(178*h+95)+3
 for schedule in ['constant','cosine']:
  direct=8*p+120*epoch+25*(metric(ng)+state_copy+2)+120*(5*n+(1 if schedule=='constant' else 12))+state_copy+metric(nd)
  assert direct==s.trial_upper_bound(s.config('fixed',.01,schedule,h))
  rows.append({'width':h,'schedule':schedule,'work':direct})
preflight=json.loads((ROOT/'configs/SHAPE_BUDGET_PREFLIGHT.json').read_text())
full_grid=sum(row['work'] for row in rows)*3*2
assert full_grid==preflight['full_grid_exact_work']==119763436356
for row in rows:assert row['work']==preflight['fixed_work_by_width'][str(row['width'])][row['schedule']]
# Independent interval/metric toy values and exact decision boundaries.
vals=[.001,.002,.003,.004,.005,.006,.007,.008]
mean=sum(vals)/8;sd=math.sqrt(sum((v-mean)**2 for v in vals)/7);half=2.3646242515927844*sd/math.sqrt(8)
ci=a.paired_interval(vals)
assert abs(ci['lower']-(mean-half))<1e-14 and abs(ci['upper']-(mean+half))<1e-14 and ci['df']==7
cases=[({'lower':0,'upper':.005},85,100,'useful_conditional_scratch_alternative'),({'lower':0,'upper':.0050000001},85,100,'unresolved_or_quality_cost_tradeoff'),({'lower':.005,'upper':.006},100,110,'unresolved_or_quality_cost_tradeoff'),({'lower':.0050000001,'upper':.006},100,115,'useful_dynamic_path_on_this_task'),({'lower':.0050000001,'upper':.006},100,115.000001,'path_associated_quality_advantage_with_work_tradeoff')]
for interval,scratch,screened,expected in cases:assert a.primary_classification(interval,scratch,screened)['outcome']==expected
out={'data_access':False,'training':False,'test_access':False,'fixed_shape':{'fit':n,'gate':ng,'outer_development':nd,'input':36,'classes':6,'batch':128,'epochs':120},'independent_fixed_formula_rows':rows,'full_grid_work':full_grid,'primary_interval_expected':{'mean':mean,'lower':mean-half,'upper':mean+half},'exact_decision_boundary_cases':len(cases),'analysis_source_sha256':hashlib.sha256((ROOT/'code/analyze.py').read_bytes()).hexdigest(),'study_source_sha256':hashlib.sha256((ROOT/'code/study.py').read_bytes()).hexdigest(),'status':'passed'}
(ROOT/'review/accounting_formula_audit.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
