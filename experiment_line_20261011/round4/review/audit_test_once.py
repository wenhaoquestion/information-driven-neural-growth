"""Independent post-evaluation metrics/accounting audit; explicit parent authorization required.

One official-test decode per invocation. Never run before parent confirms the
single locked evaluator pass is complete. No model training or root writes.
"""
import os
for name in ['OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[name]='1'
import sys,pathlib,json,hashlib,math,time,argparse,collections
sys.dont_write_bytecode=True
import numpy as np
from audit_lineage import lineage_evidence,verify_lock_lineage
ROOT=pathlib.Path(__file__).resolve().parents[1];PROJECT=ROOT.parents[1];CONTROL=PROJECT/'research/continuous_20261012'
STAGES=['tune_cached','tune_screened','tune_grow_only','tune_fixed','select_dynamic','pilot_dynamic','tune_conditional','select_fixed','pilot_fixed'];SEEDS=list(range(20114200,20114208));LABELS=['screened','cached','grow_only','scratch_same_width','fixed16','grid_compact','grid_best']

def read(p):return json.loads(pathlib.Path(p).read_text())
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def guard():
 assert not (CONTROL/'STOP.json').exists();c=read(CONTROL/'CONTROL.json');assert c['mode']=='active' and c['round']=='round04'
def eq(a,b):assert a==b,(a,b)
def close(a,b):assert abs(a-b)<1e-12,(a,b)
def F(h,n):return n*(89*h+30)
def modelhash(a):return hashlib.sha256(b''.join(np.ascontiguousarray(a['p_'+v]).tobytes() for v in ['b','c','v','w'])).hexdigest()
def fullhash(a):
 digest=hashlib.sha256()
 for name,v in sorted(a.items()):
  header=json.dumps([name,v.dtype.str,list(v.shape)],separators=(',',':')).encode();digest.update(len(header).to_bytes(8,'big'));digest.update(header);digest.update(np.ascontiguousarray(v).tobytes())
 return digest.hexdigest()
def load(p):
 with np.load(p,allow_pickle=False) as f:return {k:f[k].copy() for k in f.files}
def infer(a,x,y):
 z=np.tanh(x@a['p_w']+a['p_b'])@a['p_v']+a['p_c'];z-=z.max(1,keepdims=True);ex=np.exp(z);den=ex.sum(1);loss=np.log(den)-z[np.arange(len(y)),y];p=ex/den[:,None];return p,loss

def probability(p,loss,y):
 n=len(y);correct=p.argmax(1)==y;confidence=p.max(1);target=np.zeros_like(p);target[np.arange(n),y]=1;bins=np.minimum((10*confidence).astype(int),9);reliability=[]
 for j in range(10):
  mask=bins==j;count=int(mask.sum());reliability.append({'bin':j,'count':count,'confidence':float(confidence[mask].mean()) if count else None,'accuracy':float(correct[mask].mean()) if count else None,'ce':float(loss[mask].mean()) if count else None})
 return {'ce':float(loss.mean()),'accuracy':float(correct.mean()),'brier':float(np.square(p-target).sum(1).mean()),'ece10':sum(v['count']/n*abs(v['confidence']-v['accuracy']) for v in reliability if v['count']),'confidence':float(confidence.mean()),'reliability':reliability,'error_ce':float(loss[~correct].mean()) if (~correct).any() else None,'correct_ce':float(loss[correct].mean()) if correct.any() else None}

def interval(values):
 values=np.asarray(values,dtype=float);eq(len(values),8);mean=float(values.mean());sd=float(values.std(ddof=1));se=sd/math.sqrt(8);half=2.3646242515927844*se
 return {'mean':mean,'sd':sd,'se':se,'lower':mean-half,'upper':mean+half,'df':7,'seed_values':values.tolist()}
def compare(a,b):
 eq([v['seed'] for v in a],SEEDS);eq([v['seed'] for v in b],SEEDS)
 return {'ce':interval([x['metrics']['ce']-y['metrics']['ce'] for x,y in zip(a,b)]),'accuracy':interval([x['metrics']['accuracy']-y['metrics']['accuracy'] for x,y in zip(a,b)]),'work_ratio_of_means':float(np.mean([v['fit_work'] for v in a])/np.mean([v['fit_work'] for v in b]))}
def classify(ci,ratio):
 if ci['upper']<=.005 and ratio<=.85:return 'useful_conditional_scratch_alternative'
 if ci['lower']>.005:return 'useful_dynamic_path_on_this_task' if 1/ratio<=1.15 else 'path_associated_quality_advantage_with_work_tradeoff'
 return 'unresolved_or_quality_cost_tradeoff'

def accounting(trials,completions,bylabel):
 fit={label:float(np.mean([r['fit_work'] for r in rows])) for label,rows in bylabel.items()}
 dynamic={a:completions['tune_'+a]['executed_work']+216 for a in ['cached','screened','grow_only']}
 fixed=trials['tune_fixed']+trials['tune_conditional'];widths=sorted({r['request']['width'] for r in fixed});bywidth={h:sum(r['segment_work'] for r in fixed if r['request']['width']==h)+216 for h in widths};grid=[8,12,16,24,32];gridhpo=sum(bywidth[h] for h in grid)+1800
 requested=sorted({v['width'] for v in bylabel['screened']});new=sorted(set(requested)-set(grid));reuse=sorted(set(requested)&set(grid));allhpo=sum(bywidth[h] for h in requested);newhpo=sum(bywidth[h] for h in new);reused=sum(bywidth[h] for h in reuse);out=[]
 for m in [1,10,100]:
  for label in ['screened','cached','grow_only','fixed16','grid_compact','grid_best']:
   hpo=dynamic[label] if label in dynamic else bywidth[16] if label=='fixed16' else gridhpo
   out.append({'label':label,'delivered_fits':m,'total_work':hpo+m*fit[label]})
  out.extend([{'label':'scratch_supplied_architecture','delivered_fits':m,'total_work':allhpo+m*fit['scratch_same_width']},{'label':'scratch_conservative_independent_discovery','delivered_fits':m,'total_work':dynamic['screened']+allhpo+m*(fit['screened']+fit['scratch_same_width'])},{'label':'scratch_incremental_given_paid_shared_search','delivered_fits':m,'total_work':newhpo+m*fit['scratch_same_width']}])
 return {'scenarios':out,'dynamic_hpo_by_arm':dynamic,'fixed_hpo_by_width':bywidth,'grid_hpo':gridhpo,'conditional_hpo_all_requested':allhpo,'conditional_hpo_incremental_new':newhpo,'conditional_hpo_borrowed_fixed_trials':reused,'requested_conditional_widths':requested,'new_conditional_widths':new,'reused_conditional_widths':reuse}

def check_report(result,report):
 for name in ['ce','accuracy']:
  for key in ['mean','lower','upper','sd','se']:close(result['primary'][name][key],report['primary'][name][key])
 close(result['primary']['work_ratio_of_means'],report['primary']['work_ratio_of_means']);eq(result['primary']['classification'],report['primary']['classification']['outcome'])
 for name,contrast in result['secondary'].items():
  for metric in ['ce','accuracy']:
   for key in ['mean','lower','upper']:close(contrast[metric][key],report['secondary'][name][metric][key])
  close(contrast['work_ratio_of_means'],report['secondary'][name]['work_ratio_of_means'])
 for label,rows in result['method_rows'].items():
  for key in ['ce','accuracy','brier','ece10','confidence']:close(float(np.mean([r['metrics'][key] for r in rows])),report['methods'][label]['probability_means'][key])
  close(float(np.mean([r['fit_work'] for r in rows])),report['methods'][label]['means']['fit_work'])
 for name in ['grid_hpo','conditional_hpo_all_requested','conditional_hpo_incremental_new','conditional_hpo_borrowed_fixed_trials']:eq(result['cost_scenarios'][name],report['scenario_costs'][name])
 for row in result['cost_scenarios']['scenarios']:
  target=next(v for v in report['scenario_costs']['scenarios'] if v['label']==row['label'] and v['delivered_fits']==row['delivered_fits']);eq(row['total_work'],target['total_work'])
 eq(result['actual_pretest_work'],report['actual_costs']['pretest_training_search_work']);eq(result['evaluation_work'],report['actual_costs']['single_locked_evaluation_work'])
 eq(result['identity_counts']['checkpoint_paths'],report['unique_evaluated_models']);eq(result['identity_counts']['labelled_seed_records'],report['labelled_seed_records'])

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--authorized-evaluation-complete',action='store_true');parser.add_argument('--output',required=True);args=parser.parse_args();assert args.authorized_evaluation_complete,'Wait for explicit parent authorization';guard();tic=time.perf_counter();output=ROOT/'review'/args.output;assert output.parent==ROOT/'review' and not output.exists()
 lock=read(ROOT/'EVALUATION_LOCK.json');clearance=read(ROOT/'REVIEW_CLEARANCE.json');eq(lock['signature'],clearance['signature']);eq(sha(ROOT/'REVIEW_CLEARANCE.json'),lock['clearance_sha256']);eq(sha(PROJECT/clearance['review_artifact']),clearance['review_sha256']);eq(clearance['decision'],'cleared')
 lineage=lineage_evidence(ROOT,clearance['signature'],read,sha);verify_lock_lineage(lock,lineage)
 eq(sha(PROJECT/clearance['reviewed_manifest_path']),clearance['reviewed_manifest_sha256']);eq(read(PROJECT/clearance['reviewed_manifest_path'])['signature'],clearance['signature'])
 for name,h in lock['signature']['sources'].items():eq(sha(PROJECT/name),h)
 for name,h in lock['files'].items():eq(sha(ROOT/name),h)
 eq(sha(ROOT/'PROTOCOL.md'),lock['signature']['protocol_sha256']);eq(sha(ROOT/'configs/satellite_split.json'),lock['signature']['split_sha256'])
 done=read(ROOT/'results/evaluation/completion.json');eq(done['lock_sha256'],sha(ROOT/'EVALUATION_LOCK.json'));assert not list((ROOT/'results').glob('failure_*.json')) and not list((ROOT/'results').glob('*/partial_*.json'))
 p=ROOT/'data_provenance/sat.tst';eq(sha(p),lock['test_sha256']);eq(lock['test_sha256'],lock['signature']['declared_test_sha256']);raw=np.loadtxt(p)  # The sole official-test decode, after authorization and all locks.
 split=read(ROOT/'configs/satellite_split.json');y=np.array([split['labels'].index(int(v)) for v in raw[:,-1]]);x=(raw[:,:-1]-split['mean'])/split['std'];eq(len(y),2000);eq(done['test_rows'],2000)
 trials={stage:read(ROOT/'results'/stage/'summary.json') for stage in STAGES};completions={stage:read(ROOT/'results'/stage/'completion.json') for stage in STAGES};metrics=read(ROOT/'results/evaluation/metrics.json');bystem={r['stem']:r for r in metrics};eq(len(metrics),len(bystem));eq(len(metrics),done['unique_models'])
 saved=load(ROOT/'results/evaluation/per_example.npz');assert np.array_equal(saved['labels'],y);aliases=read(ROOT/'results/pilot_fixed/freeze.json')['metadata']['aliases'];eq(len(aliases),32)
 rows=[];cache={};hashes={};auditwork=0;evalwork=0
 for stage in ['pilot_dynamic','pilot_fixed']:
  for r in trials[stage]:
   guard();stem=r['stem'];a=load(ROOT/'results'/stage/(stem+'.npz'));parameter=modelhash(a);full=fullhash(a);eq(parameter,r['model_sha256']);eq(parameter,bystem[stem]['model_sha256']);h=len(a['ids']);eq(h,r['width']);hashes[stem]=full
   if parameter not in cache:
    prob,loss=infer(a,x,y);cache[parameter]=(prob,loss,probability(prob,loss,y));auditwork+=F(h,len(y))+27*len(y)+len(y)*(12*6+4*6*math.ceil(math.log2(6))+50)
   prob,loss,stats=cache[parameter];assert np.array_equal(prob,saved[stem+'_prob']);assert np.array_equal(loss,saved[stem+'_ce']);close(stats['ce'],bystem[stem]['test']['ce']);close(stats['accuracy'],bystem[stem]['test']['accuracy'])
   labels=[r['request']['arm']] if stage=='pilot_dynamic' else [v['label'] for v in aliases if v['stem']==stem];rows.append({'stem':stem,'seed':r['seed'],'labels':labels,'width':h,'params':43*h+6,'fit_work':r['segment_work'],'metrics':stats,'parameter_sha256':parameter,'canonical_full_state_sha256':full})
   evalwork+=24*F(h,len(y))+2*27*len(y)+len(y)*9+4
 eq(set(bystem),{r['stem'] for r in rows});eq(evalwork,done['executed_work'])
 bylabel={label:sorted([r for r in rows if label in r['labels']],key=lambda r:r['seed']) for label in LABELS}
 for values in bylabel.values():eq([r['seed'] for r in values],SEEDS)
 for scratch,screen in zip(bylabel['scratch_same_width'],bylabel['screened']):eq(scratch['width'],screen['width']);eq(scratch['params'],screen['params'])
 primary=compare(bylabel['scratch_same_width'],bylabel['screened']);primary['classification']=classify(primary['ce'],primary['work_ratio_of_means']);secondary={f'screened_minus_{other}':compare(bylabel['screened'],bylabel[other]) for other in ['cached','grow_only','fixed16','grid_compact','grid_best']}
 costs=accounting(trials,completions,bylabel);pretest=sum(v['executed_work'] for v in completions.values());eq(pretest,lock['all_pretest_work'])
 result={'status':'passed','primary':primary,'secondary':secondary,'method_rows':bylabel,'cost_scenarios':costs,'actual_pretest_work':pretest,'evaluation_work':evalwork,'identity_counts':{'checkpoint_paths':len(rows),'distinct_parameter_states':len(cache),'distinct_full_states':len(set(hashes.values())),'labelled_seed_records':sum(len(r['labels']) for r in rows)},'official_test_decodes':1,'actual_prediction_calls':len(cache),'numerically_identical_parameter_paths_reused':len(rows)-len(cache),'training_updates':0,'audit_probability_proxy_work':auditwork,'audit_proxy_scope':'Conservative forward/CE plus declared probability-summary proxy per distinct parameter state. Hashing, archives, interval/scenario arithmetic and IO not fully metered.','evaluation_lock_sha256':sha(ROOT/'EVALUATION_LOCK.json'),'audit_script_sha256':sha(__file__),'independent_lineage_helper_sha256':sha(ROOT/'review/audit_lineage.py')}
 report=ROOT/'results/analysis/summary.json'
 assert (ROOT/'results/analysis/completion.json').exists(),'Wait for frozen analyzer completion'
 check_report(result,read(report));result['frozen_analyzer_summary_sha256']=sha(report);result['frozen_analyzer_agrees']=True
 analyzer_rows={r['stem']:r for r in read(ROOT/'results/analysis/seed_records.json')};eq(set(analyzer_rows),{r['stem'] for r in rows})
 for r in rows:
  expected=analyzer_rows[r['stem']]['probability']
  for key in ['ce','accuracy','brier','ece10','confidence']:close(r['metrics'][key],expected[key])
  for own,want in zip(r['metrics']['reliability'],expected['reliability']):
   eq(own['bin'],want['bin']);eq(own['count'],want['count'])
   for key in ['ce','accuracy','confidence']:
    if own['count']:close(own[key],want[key])
    else:eq(own[key],want[key])
  for name in ['correct','error']:
   if r['metrics'][name+'_ce'] is None:eq(expected[name]['ce'],None)
   else:close(r['metrics'][name+'_ce'],expected[name]['ce'])
 result['individual_analyzer_probability_metrics_agree']=True
 result['seconds']=time.perf_counter()-tic;output.write_text(json.dumps(result,indent=2));print(json.dumps({k:v for k,v in result.items() if k not in ['method_rows','cost_scenarios']},indent=2))
if __name__=='__main__':main()
