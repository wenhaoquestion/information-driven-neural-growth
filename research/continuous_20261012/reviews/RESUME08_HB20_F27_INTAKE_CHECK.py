from pathlib import Path
import ast,hashlib,json,math,re,stat,time
R=Path.cwd(); B=R/'formal_verification_20261011/round4/failure_F27'; O=R/'research/continuous_20261012/reviews'; V=R/'experiment_line_20261011/round4/real_fair_execution_v8_candidate'; C=R/'experiment_line_20261011/round4/real_fair_execution_v2/coordination'; E=R/'experiment_line_20261011/round4/candidate_execution_E24'
checks=[]; qualifiers=[]; pins={}; pin_results=[]
def ck(name,condition,detail=None):
 checks.append(dict(check=name,passed=bool(condition),detail=detail))
def J(p):return json.loads(Path(p).read_text())
def H(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):
 p=Path(p);return dict(path=str(p),bytes=p.stat().st_size,sha256=H(p))
def collect(x):
 if isinstance(x,dict):
  if isinstance(x.get('path'),str) and isinstance(x.get('sha256'),str) and len(x['sha256'])==64:
   pins[(x['path'],x['sha256'])]=x
  for v in x.values():collect(v)
 elif isinstance(x,list):
  for v in x:collect(v)
manifest=J(B/'MANIFEST.json'); report=J(B/'E24_FAILURE_INTAKE_REVIEW.json'); handoff=J(B/'HANDOFF.json')
ck('manifest_count',len(manifest['files'])==manifest['file_count']==36)
ck('manifest_bytes',sum(x['bytes'] for x in manifest['files'])==manifest['bytes'])
for p in [B/'HANDOFF.json',B/'MANIFEST.json']+[Path(x['path']) for x in manifest['files'] if x['path'].endswith('.json')]:collect(J(p))
# Only exact pinned content, never project imports, models, data readers, probes or fixture execution.
for (path,expected),x in sorted(pins.items()):
 p=Path(path)
 if p.is_symlink():
  qualifiers.append(dict(path=path,reason='typed link excluded from regular-file pin scope'));continue
 raw=p.read_bytes(); got=hashlib.sha256(raw).hexdigest(); valid=got==expected and ('bytes' not in x or len(raw)==x['bytes'])
 ck('stable_pin',valid,dict(path=path,bytes=len(raw),expected=expected,actual=got));pin_results.append(dict(path=path,bytes=len(raw),sha256=got,passed=valid))
source=J(V/'SOURCE_MANIFEST.json')['source_files']
ck('source_count',len(source)==123)
for p,sha in source.items():ck('frozen_source',H(p)==sha,dict(path=p,sha256=sha))
canon=J(B/'CANONICAL_PRESERVATION.json')['checks']
ck('canonical_anchor_count',len(canon)==30)
for x in canon:ck('canonical_preserved',H(x['path'])==x.get('expected_sha256',x['sha256']),x['path'])
prior=J(B/'SETTLED_PRIOR_RECEIPTS.json')['records']; final_id='3f9757b8705c4b0aa7514c233672372d'; ids=[x['id'] for x in prior]+[final_id]; records=[]
ck('F27_unique_receipts',len(set(ids))==len(ids)==34)
for i in ids:
 d=J(C/'records'/f'{i}.json');charge=math.ceil(d['elapsed_seconds'])+1
 ck('F27_receipt_closed',d.get('task')=='R04-F27-E24-FAILURE-INTAKE01' and d.get('child_reaped') is True and d.get('child_cleanup_unknown') is False and isinstance(d.get('returncode'),int) and charge==d['conservative_command_charge_seconds'],i)
 records.append(dict(id=i,actual_charge=charge,returncode=d['returncode'],elapsed_seconds=d['elapsed_seconds'],pin=pin(C/'records'/f'{i}.json')))
ck('F27_settled_cost',sum(x['actual_charge'] for x in records)==68 and sum(x['actual_charge'] for x in records[:-1])==66 and records[-1]['actual_charge']==2)
ck('F27_final_success',records[-1]['returncode']==0)
# Direct original application transcript verification using saved byte offsets, not reported pass booleans.
events=J(B/'ORIGINAL_TOOL_EVENTS_EXPANDED_WINDOW.json'); native_path=Path(events['source']); byline={x['line']:x for x in events['events']}
chain=J(B/'ACTUAL_CHAIN_VERIFICATION.json')['actual_call_order']; original=[]; production=[]
with native_path.open('rb') as f:
 for row in chain:
  for role in ('call_line','output_line'):
   e=byline[row[role]];f.seek(e['byte_offset']);raw=f.readline();native=json.loads(raw)
   ck('native_event_bytes',hashlib.sha256(raw).hexdigest()==e['raw_event_sha256'] and native['payload']==e['payload'],dict(name=row['name'],role=role,line=e['line']))
  output=byline[row['output_line']]['payload']; parsed=[]
  for block in output.get('output',[]):
   if isinstance(block,dict) and isinstance(block.get('text'),str):
    try: d=json.loads(block['text'])
    except (ValueError,TypeError):continue
    if isinstance(d,dict) and d.get('chunk_id')==row['chunk_id']:parsed.append(d)
  ck('native_complete_response',len(parsed)==1,dict(name=row['name'],chunk=row['chunk_id']))
  original.append(dict(name=row['name'],chunk=row['chunk_id'],call_id=row['call_id'],call_line=row['call_line'],output_line=row['output_line'],response=parsed[0] if parsed else None))
  if row['name'] not in ('authority1','authority2'):production.append(original[-1])
package_responses={}
def response_walk(x):
 if isinstance(x,dict):
  if isinstance(x.get('chunk_id'),str):package_responses.setdefault(x['chunk_id'],[]).append(x)
  for v in x.values():response_walk(v)
 elif isinstance(x,list):
  for v in x:response_walk(v)
for n in ['ACTUAL_TOOL_EVENTS.json','PRECOMMIT_TOOL_EVENTS.json','FINAL_SEAL_EXTERNAL_RECEIPT.json','PARENT_WRITER_EXTERNAL_RECEIPT.json']:response_walk(J(E/n))
for x in original:ck('original_response_in_retained_package',x['response'] in package_responses.get(x['chunk'],[]),x['name'])
ck('eight_production_responses',len(production)==8 and len({x['chunk'] for x in production})==8)
production_charges={x['name']:math.ceil(x['response']['wall_time_seconds'])+1 for x in production}
ck('eight_production_costs',sum(production_charges.values())==18 and production_charges['host']==4,production_charges)
# Recompute E24 actual gates; failed scientific attempt lease is nested overlap, not another debit.
E24ids=[x['id'] for x in J(B/'review/costs/TYPED_PIN_VERIFICATION.json')['canonical_E24']]; gates=[]
for i in E24ids:
 d=J(C/'records'/f'{i}.json'); cost=math.ceil(d['elapsed_seconds'])+1
 ck('E24_gate_closed',d['task']=='R04-E24-CANDIDATE-ONCE01' and d.get('child_reaped') is True and d.get('child_cleanup_unknown') is False and d['returncode']==0 and cost==d['conservative_command_charge_seconds'],i);gates.append(cost)
ck('E24_costs_nonadditive',len(set(E24ids))==14 and sum(gates)==28 and sum(gates)+sum(production_charges.values())==46)
q=C/'CANDIDATE_20114300_HOST_ONCE';intent=J(q/'INTENT.json');obs=J(q/'OBSERVATION.json');meta=J(q/'TOOL_00.json');disposition=J(q/'DISPOSITION.json');raw=J(q/'TOOL_00.raw')
interval=(meta['observed_after_tool_return_ns']-intent['start_monotonic_ns'])/1e9
ck('finite_interval',interval==7.906631167 and disposition['whole_observed_elapsed_seconds']==interval and obs['observed_after_S_exit_cleanup_ns']<=meta['observed_after_tool_return_ns']<=intent['deadline_monotonic_ns'])
ck('same_clock_domain',intent['clock_domain_id']==obs['clock_domain_id']==meta['clock_domain_id'])
ck('raw_host_native_exact',raw['response']==next(x['response'] for x in production if x['name']=='host') and raw['request']==intent['request']['tool_arguments'] and H(q/'TOOL_00.raw')==meta['raw_sha256'])
ck('phase_arithmetic',math.ceil(interval)+1==9 and 46-4+9==51 and 1200-51==1149)
ck('unknown_cleanup_preserved',disposition['operational_outcome_pass'] is False and disposition['known_chain_clearance_observed'] is False and obs['known_chain_clearance_observed'] is False and report['cleanup']['scheduler_unknown_residual'] is True and report['cleanup']['dispatcher_unknown_residual'] is True)
# AST of exact source does not execute the target implementation.
a=ast.parse((V/'attempts.py').read_text()); calls=[n for n in ast.walk(a) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='_process_factory'];c=[n for n in calls if n.lineno==658][0]
ck('Popen_cwd_omitted',all(x.arg!='cwd' for x in c.keywords));ck('Popen_group_inherited',any(x.arg=='start_new_session' and isinstance(x.value,ast.Constant) and x.value.value is False for x in c.keywords))
driver=(V/'real_driver.py').read_text();guard=(V/'bounded_io.py').read_text();attempt=(V/'attempts.py').read_text();host=(V/'host_boundary.py').read_text()
ck('exact_allowlist_cwd',"allowed_subprocess=dict(argv=command,cwd=str(aggregate/'session'),environment=environment)" in driver and "cwd != expected['cwd']" in guard)
ck('adjacent_fifo_env_binding',"child_env.pop('ADAPTER_ATTEMPT_FD', None)" in guard and "child_env != expected['environment']" in guard and "stat.S_ISFIFO(os.fstat(int(handoff_fd)).st_mode)" in guard and 'read_fd, write_fd = os.pipe()' in attempt and "child_env['ADAPTER_ATTEMPT_FD'] = str(read_fd)" in attempt and 'pass_fds=(read_fd, *extra_fds)' in attempt)
ck('timestamp_after_raw_retention',host.index("raw_sha=io.raw_once(root/('TOOL_%02d.raw'%index)")<host.index("'observed_after_tool_return_ns':time.monotonic_ns()"))
console=(V/'overhead/FAIR01_main_20114300_candidate_attempt01/WORKER_CONSOLE.log').read_text();ck('actual_failure_console','bounded_io.BoundsError: child argv/cwd mismatch' in console and 'attempts.py' in console and 'line 658' in console)
ck('no_returned_model_claim',handoff['epochs']==0 and handoff['checkpoints']==0 and handoff['complete_model'] is False and handoff['returned_width'] is None and handoff['scientific_advantage_claim'] is False)
ck('no_execution_authority',report['new_execution_authority'] is False and report['scientific_acceptance'] is False)
ck('historic_phase_unchanged',H(C/'PHASE.json')=='c4985e0a6702f0e907ee143c4d1a21b02b93461f73328decd54260818ce79b91')
result=dict(schema='RESUME08-HB20-F27-independent-intake-v1',task='RESUME08-HB20-F27-INTAKE01',decision='PASS_SCOPED_FAILED_EXECUTION_DELIVERY' if all(x['passed'] for x in checks) else 'HOLD_INTAKE_CHECKS',all_passed=all(x['passed'] for x in checks),check_count=len(checks),passed_count=sum(x['passed'] for x in checks),manifest_payload_count=36,unique_regular_pin_count=len(pin_results),frozen_source_count=len(source),canonical_anchor_count=27,historical_F26_originals_count=3,F27_closed_receipt_count=34,F27_actual_charge=68,F27_retired=532,F27_final_canonical=records[-1]['pin'],F27_measured_receipt_elapsed_seconds=sum(x['elapsed_seconds'] for x in records),F27_failed_receipts=[x['id'] for x in records if x['returncode']!=0],original_production_response_count=8,original_authority_response_count=2,E24_actual_command_charge=46,E24_phase_debit=51,E24_retired=1149,finite_interval_seconds=interval,time_start='commit BOOT_NS as stored in INTENT.start_monotonic_ns',time_end='TOOL_00.observed_after_tool_return_ns assigned in retain_tool after raw host-response retention; NOT retain BOOT_NS or seal',excluded_time='Retain metadata publication/exit, seal publication/exit, final administrative persistence/transport and before-start bootstrap; native and residual-process cost unknown, not zero.',full_chain_cleanup='unknown/fail explicitly preserved; local reaped/group observations do not override',observed_failure='Exact Popen at attempts.py:658 omits cwd; concrete session cwd allowlist rejects before numeric child creation.',adjacent_source_scope='Exact argv/environment/FIFO/group handoff connection; no additional definite contradiction established, not proof all later runtime paths work.',scientific_result='No completed epochs/checkpoints/returned width/model; permanent consumed execution failure, no model-quality or performance advantage result.',new_execution_authority=False,source_scope='Read-only file hashes, original native local transcript byte offsets, AST/source predicates and finite arithmetic only; no project imports, fixture, raw data, scientific execution or process probes.',input_pins=[pin(B/'HANDOFF.json'),pin(B/'MANIFEST.json'),pin(B/'E24_FAILURE_INTAKE_REVIEW.json')],checks=checks,pin_results=pin_results,qualifications=qualifiers)
out=O/'RESUME08_HB20_F27_INTAKE.initial.json';out.write_text(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)+'\n');print(json.dumps(dict(path=str(out),sha256=H(out),checks=len(checks),passed=result['passed_count'],pin_count=len(pin_results),failures=[x for x in checks if not x['passed']],qualifications=qualifiers),ensure_ascii=False))
