from pathlib import Path
import json, hashlib, os, ast, math, datetime
ROOT=Path.cwd()
Q=ROOT/'research/continuous_20261012'
F=ROOT/'formal_verification_20261011/round4/execution_F26'
V=ROOT/'experiment_line_20261011/round4/real_fair_execution_v8_candidate'
E=ROOT/'experiment_line_20261011/round4/administrative_receipt_retention_E23'
REC=ROOT/'experiment_line_20261011/round4/real_fair_execution_v2/coordination/records'
TASK='RESUME08-HB18-F26-INTAKE01'
checks=[]; pins={}; typed_links=[]
def ck(name, ok, detail=None):
 checks.append({'name':name,'passed':bool(ok),'detail':detail})
def read(p): return json.loads(Path(p).read_text())
def digest(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''): h.update(b)
 return h.hexdigest()
def pin(ref,label):
 p=Path(ref['path'])
 if ref.get('kind')=='symlink_not_followed':
  ok=p.is_symlink() and os.readlink(p)==ref['link_target'] and hashlib.sha256(os.readlink(p).encode()).hexdigest()==ref['sha256'] and len(os.readlink(p).encode())==ref['bytes']
  ck(label,ok);typed_links.append(ref);return ok
 ok=p.is_file() and not p.is_symlink()
 if ok:
  actual={'path':str(p),'bytes':p.stat().st_size,'sha256':digest(p)}
  ok=actual['sha256']==ref['sha256'] and ('bytes' not in ref or actual['bytes']==ref['bytes'])
  if ok: pins[str(p)]=actual
 ck(label,ok,ref if not ok else None)
 return ok
def manifest(p,label):
 d=read(p); rs=d.get('files',d.get('payloads'))
 ck(label+':declared_count',len(rs)==d.get('count',d.get('payload_count')))
 ck(label+':declared_bytes',sum(x['bytes'] for x in rs)==d.get('bytes',d.get('payload_bytes',d.get('payload_logical_bytes'))))
 for i,r in enumerate(rs): pin(r,label+':payload:'+str(i))
 for l in d.get('preserved_fixture_symlinks',[]):
  pp=Path(l['path']); ck(label+':typed_link',pp.is_symlink() and os.readlink(pp)==l['target']); typed_links.append(l)
 return d
h=read(F/'HANDOFF.json'); report=read(F/'ADMIN_RETENTION_DELTA_REVIEW.json')
pin(h['manifest'],'F26manifest_identity');pin(h['closure'],'F26closure_identity');pin(h['report'],'F26report_identity')
m=manifest(F/'MANIFEST.json','F26')
cm=manifest(F/'review/resource/MANIFEST.json','F26child')
em=manifest(E/'MANIFEST.json','E23')
source=read(V/'SOURCE_MANIFEST.json')
for k,p in report['frozen_bindings'].items(): pin(p,'frozen:'+k)
for k,p in report['evidence'].items(): pin(p,'review_evidence:'+k)
for p in source['files']: pin(p,'current_source:'+p['path'])
ck('source_123',len(source['files'])==123)
ck('source_map_exact',source['source_files']=={r['path']:r['sha256'] for r in source['files']})
ck('source_bytes',sum(r['bytes'] for r in source['files'])==2254812)
ck('source128_reserved_caps',source['source_bounds']['combined_count']==128 and source['source_bounds']['combined_reserved_bytes']==3712988 and source['source_bounds']['combined_reserved_bytes']<=16777216)
ck('source_map_under_cap',len(json.dumps(source['source_files'],sort_keys=True,separators=(',',':'),ensure_ascii=False).encode())<=65536)
v7=manifest(Path(source['baseline_v7_manifest']['path']),'v7')
ck('44root_modules_42_unchanged',len(source['production_modules'])==44 and sum(x['byte_identical'] for x in source['production_modules'])==42)
for x in source['production_modules']:
 pin(x['baseline'],'baseline_root:'+x['name']);pin(x['current'],'current_root:'+x['name'])
 a=Path(x['baseline']['path']).read_bytes();b=Path(x['current']['path']).read_bytes()
 ck('root_delta:'+x['name'],(a==b) if x['byte_identical'] else a.replace(b'R04-F25-RUNTIME-PARENTS-DELTA-REVIEW01',b'R04-F26-ADMIN-RETENTION-DELTA-REVIEW01')==b if x['name']=='admission_policy.py' else a.replace(b'F25',b'F26')==b)
canonical=read(ROOT/'formal_verification_20261011/round4/execution_F24/CANONICAL_PRESERVATION.json')
ck('canonical27',len(canonical['checks'])==27)
for r in canonical['checks']:pin(r,'canonical:'+r['path'])
for p in h['published_approvals']:pin(p,'published_approval')
review=read(V/'review/CANDIDATE_EXECUTABLE_RESOURCE_REVIEW.json');entry=read(V/'admissions/ENTRY_APPROVAL.json')
constants={}
for n in ast.parse((V/'admission_policy.py').read_text()).body:
 if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name):
  k=n.targets[0].id
  if k in ['REVIEW_KEYS','ENTRY_KEYS','DOC_CAPS','TASK','SLOT','SOURCE_COUNT','SOURCE_MAP_BYTES','SOURCE_BYTES']:
   constants[k]=ast.literal_eval(n.value)
  if k=='CONDITIONS':constants[k]=frozenset(ast.literal_eval(n.value.args[0]))
ck('review_keys',set(review)==constants['REVIEW_KEYS']);ck('entry_keys',set(entry)==constants['ENTRY_KEYS'])
ck('genuine_review_identity',review['review_task']=='R04-F26-ADMIN-RETENTION-DELTA-REVIEW01' and review['reviewer_role']=='formal' and review['reviewer']!='field-placeholder' and review['reviewer']!='root')
ck('original_task_slot',review['task']==constants['TASK']==entry['task'] and review['slot']==constants['SLOT'] and entry['seed']==20114300 and entry['arms']==['candidate'])
ck('machine_review_decision',review['schema']=='E15-executable-admission-review-v1' and review['decision']=='accepted_exact_e19_candidate_execution' and review['execution_admission_granted'] is True)
ck('machine_entry_decision',entry['schema']=='E15-data-entry-approval-v1' and entry['decision']=='pass_independent_execution_admission')
ck('same_actual_acceptance',review['acceptance_id']==entry['acceptance_id']==read(F/'DECISION_BASIS.json')['acceptance_id'])
for label,d in [('review',review),('entry',entry),('report',report)]:
 ck(label+':exact13conditions',set(d['conditions'])==constants['CONDITIONS'] and len(d['conditions'])==13 and all(x is True for x in d['conditions'].values()))
ck('source_binding_equality',entry['source_bindings']==source['source_files'] and review['bindings']==dict(source['source_files'],**{entry['runtime_spec']['path']:entry['runtime_spec']['sha256']}))
for k in ['design_manifest','design_approval','execution_review','theory_addendum']:pin(entry[k],'entry_pin:'+k)
ck('review_design_pins',review['design_manifest_sha256']==entry['design_manifest']['sha256'] and review['F19_approval_sha256']==entry['design_approval']['sha256'] and review['operational_addendum_sha256']==entry['theory_addendum']['sha256'])
ck('resource_envelope_pin',review['resource_envelope_sha256']==digest(V/'RESOURCE_ENVELOPE.json'))
for k,name in [('review','review/CANDIDATE_EXECUTABLE_RESOURCE_REVIEW.json'),('entry','admissions/ENTRY_APPROVAL.json')]:
 p=V/name;ck(k+':actual_cap',p.stat().st_size<=constants['DOC_CAPS'][k])
ck('staged_review_matches_actual',(F/'STAGED_EXECUTABLE_REVIEW.json').read_bytes()==(V/'review/CANDIDATE_EXECUTABLE_RESOURCE_REVIEW.json').read_bytes())
ck('staged_entry_matches_actual',(F/'STAGED_ENTRY_APPROVAL.json').read_bytes()==(V/'admissions/ENTRY_APPROVAL.json').read_bytes())
template=read(V/'RUNTIME_SPEC_TEMPLATE.json')
prospective=(json.dumps(template['spec'],sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode()
phash=hashlib.sha256(prospective).hexdigest()
ck('future_spec_exact_pretty_serialization',len(prospective)==39793==template['materialized_spec_bytes'] and phash==h['prospective_runtime_spec']['sha256']==entry['runtime_spec']['sha256'])
ck('future_spec_absent_not_materialized',not Path(entry['runtime_spec']['path']).exists())
ck('future_spec_within_cap',len(prospective)<=constants['DOC_CAPS']['runtime_spec'])
ck('template_map_matches_sources',template['spec']['source_files']==source['source_files'])
for k,s in source['future_documents_absent'].items():
 pp=Path(s)
 ck('future_document_state:'+k,pp.is_file() and not pp.is_symlink() if k in ['review','entry'] else not os.path.lexists(pp))
for s in ['outer_runs','runs','overhead','host_inputs','HOST_ONCE.json','ACTIVE.json']:
 ck('no_real_runtime_preparation:'+s,not os.path.lexists(V/s))
for n in ['prepare.provider.json','verify.provider.json']:ck('no_real_receipt:'+n,not os.path.lexists(E/n))
ck('no_other_authority',(read(F/'APPROVAL_PUBLICATION.json')['other_experimental_writes']==[] and read(F/'APPROVAL_PUBLICATION.json')['created_runtime_spec_grant_or_coordinator'] is False))
policy=read(Q/'RESUME08_HB17_REVIEW_POLICY.json')
ck('published_under_declared_F26_authority','R04-F26-ADMIN-RETENTION-DELTA-REVIEW01' in json.dumps(policy) and 'v8/admissions/ENTRY_APPROVAL.json' in policy['task_allocations']['R04-F26-ADMIN-RETENTION-DELTA-REVIEW01']['scope'])
rootcheck=read(F/'ROOT_INTAKE_VERIFICATION.json')
failed=[x for x in rootcheck['checks'] if not x['passed']]
qual=read(F/'ROOT_INTAKE_ENCODING_QUALIFICATION.json')
ck('initial_false_predicate_retained_and_narrowly_corrected',len(failed)==1 and failed[0]['name']=='runtime_spec_exact_size' and qual['verified'] is True and qual['materialized'] is False and qual['prospective_runtime_spec']['sha256']==phash)
child=read(F/'review/resource/RESOURCE_SOURCE_FIXTURE_REVIEW.json')
for i,p in enumerate(child['bindings']):pin(p,'child_binding:'+str(i))
childpins=read(F/'review/resource/PIN_RECEIPT_CHECKS.json')
ck('child296actual_checks',len(childpins['checks'])==296 and all(c['pass'] for c in childpins['checks']))
sc=read(F/'review/resource/SCALAR_RESOURCE_CHECKS.json')
ck('child31actual_scalar_checks',len(sc['scalar_rows'])==31 and all(c['pass'] and c['derived']==c['declared'] for c in sc['scalar_rows']))
C=65536;I=2*C+4096;N=4096;S=16384
derived=[I,I+2*8192+2*C,(2*N+1)+4*(N+1),I+4*C,5,12*S+16,C+12*S+16,2*C,2*(C+1),2*(C+1),2*(C+2),4,13,68,68,4*I,2*C,2*C,4*I+2,83+2+1,2*C,2*C+2*1048576,4*1048576-(2*C+2*1048576),30474240,48*1048576-30474240,76*1048576,2*90646174,6+4,58+13,150+68,16384+4096]
for row,val in zip(sc['scalar_rows'],derived):ck('independent_scalar:'+row['name'],val==row['declared'])
ck('request_lengths_distinct_from_transfers',sc['supplementary_request_lengths']['write_requested_bytes_upper']==C*(C+1) and sc['supplementary_request_lengths']['read_requested_bytes_upper']==C*(C+3))
ck('scope_and_qualifiers_retained',child['execution_admission'] is False and report['F25_OPEN01_disposition']=='CLOSED_PROSPECTIVELY_FOR_EXACT_E23_V8' and report['findings']==[] and bool(child['qualification']['stale_transport_text']) and bool(child['qualification']['followup']))
ck('no_target_admission_or_execution',read(F/'DECISION_BASIS.json')['stage2_target_authorized'] is False and read(F/'DECISION_BASIS.json')['target_allocation_seconds']==0 and all(x==0 for x in report['no_execution'].values()))
cost=read(F/'RECEIPT_RECONCILIATION.json'); receipt_rows=[]
for row in cost['receipts']:
 pin(row['receipt'],'actual_F26_receipt:'+row['lease_id']); r=read(row['receipt']['path'])
 charge=math.ceil(r['elapsed_seconds'])+1
 ck('closed_F26:'+row['lease_id'],r['task']=='R04-F26-ADMIN-RETENTION-DELTA-REVIEW01' and r['role']=='formal' and r['phase']=='closure' and r.get('end_unix') is not None and r['child_reaped'] is True and r['child_cleanup_unknown'] is False and charge==r['conservative_command_charge_seconds']==row['charged_seconds'])
 receipt_rows.append({'id':row['lease_id'],'charge':charge,'elapsed_seconds':r['elapsed_seconds'],'returncode':r['returncode'],'pin':row['receipt']})
fp=Path(h['final_external_receipt']['path']);fr=read(fp)
pin({'path':str(fp),'sha256':digest(fp),'bytes':fp.stat().st_size},'final_external_receipt')
ck('final_actual_closed',fr['id']=='05acf53d3f5c4d0c8cd64fe0edda2379' and fr['returncode']==0 and fr['child_reaped'] is True and fr['child_cleanup_unknown'] is False and fr['conservative_command_charge_seconds']==2)
receipt_rows.append({'id':fr['id'],'charge':fr['conservative_command_charge_seconds'],'elapsed_seconds':fr['elapsed_seconds'],'returncode':fr['returncode'],'pin':pins[str(fp)]})
ck('F26_unique22_charge44_retired256',len(receipt_rows)==22 and len({x['id'] for x in receipt_rows})==22 and sum(x['charge'] for x in receipt_rows)==44 and cost['child_closed_charge']==18 and cost['root_closed_charge']==24)
fails=[r['id'] for r in receipt_rows if r['returncode']!=0]
ck('three_failed_commands_preserved',set(fails)=={'616c70dbfa6a419cb153a4185872f1ed','d34ab764dabe46b5988b916791880ca8','a66acc73da784bbc889f06ce71af8981'})
phase=ROOT/'experiment_line_20261011/round4/real_fair_execution_v2/coordination/PHASE.json'
ck('historical_PHASE_immutable',digest(phase)=='c4985e0a6702f0e907ee143c4d1a21b02b93461f73328decd54260818ce79b91')
ck('no_live_STOP',not (Q/'STOP.json').exists())
our=[]
for p in REC.glob('*.json'):
 d=read(p)
 if d.get('task')==TASK and d.get('end_unix') is not None:
  our.append({'path':str(p),'sha256':digest(p),'id':d['id'],'charge':d['conservative_command_charge_seconds'],'returncode':d['returncode'],'child_reaped':d.get('child_reaped'),'child_cleanup_unknown':d.get('child_cleanup_unknown')})
ourcharge=sum(x['charge'] for x in our)+2
output={'schema':'RESUME08-HB18-independent-F26-intake-v1','task':TASK,'reviewer':'/root/resume08_hb18_f26_intake','at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'all_pass':all(c['passed'] for c in checks),'checks_passed':sum(c['passed'] for c in checks),'check_count':len(checks),'checks':checks,'summary':{'F26_payloads':len(m['files']),'unique_stable_pins':len(pins),'E23_payloads':len(em['payloads']),'v7_payloads':len(v7.get('payloads',v7.get('files',[]))),'current_sources':123,'future_reserved':5,'present_allowed_approvals':2,'other_future_absent':3,'effective_sources':128,'canonical_anchors':27,'F26_unique_receipts':22,'F26_actual_charged_seconds':44,'F26_retired_seconds':256,'F26_measured_elapsed_sum':sum(x['elapsed_seconds'] for x in receipt_rows),'F26_failures':fails,'future_runtime_spec_sha256':phash,'future_runtime_spec_bytes':len(prospective)},'pins':list(pins.values()),'typed_historical_symlinks':typed_links,'F26_receipts':receipt_rows,'scope':'Independent stable evidence, exact schema/source/13 condition and finite resource review intake. Recommend accepting F26 preexecution PASS and prospective OPEN01 closure only if coordinator concurs. This is not coordinator approval or target allocation.','qualifications':['Initial F26 203/204 intake is retained; exact pretty future spec serialization independently recomputed, absent file not falsely materialized.','Stale heredoc/stdin text remains in old contract paragraphs and COMMANDS.input; explicit final correction/actual argv recipe precedence retained. No universal metadata consistency claim.','Resource child is scoped static review with six historical fake fixture groups; not production/provider lifecycle evidence.','Actual runtime authority, precommit persistence, one-use intent, timing, cleanup, full numeric and scientific results remain future obligations.','Author cross-chat auto-review denial belongs to original tool history; no denial payload was found in package; coordinator separately observes original history. No message is sent by this intake.','Own diagnostic E23 and v7 manifest KeyErrors, oversized argv administrative gate refusal, initial verifier false predicates for typed symlinks/relative policy/future spec binding, and output truncation retained in canonical records; no omitted output relied on.'],'own_ledger':{'allocation_seconds':120,'closed_before_final_count':len(our),'closed_before_final_charge':ourcharge,'manual_charge_seconds':2,'manual_charge_reason':'Tool chunk 8b1fa8: initial code-saving python -c exceeded gate argv envelope before receipt; no child/application executed. Corrected same authorized code-save to python stdin; not an approval rejection.','receipts':our,'final_external_receipt_id':os.environ.get('E15_COMMAND_LEASE_ID'),'final_external_receipt_path':str(REC/(os.environ.get('E15_COMMAND_LEASE_ID','unknown')+'.json')),'actual_final_total':'closed charge plus actual final canonical charge after this process exits','retired':'120 minus actual final total; no recursive republishing','all_unused_retired':True},'prohibited_work_performed':{'application_imports':0,'fixtures':0,'raw_data':0,'model':0,'production_preparation':0,'approval_writes':0,'target':0}}
out=Q/'reviews/RESUME08_HB18_F26_INTAKE.json'
out.write_text(json.dumps(output,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
ledger=Q/'reviews/RESUME08_HB18_F26_INTAKE_LEDGER.json'
ledger.write_text(json.dumps(output['own_ledger'],ensure_ascii=False,indent=2,sort_keys=True)+'\n')
print(json.dumps({'all_pass':output['all_pass'],'counts':output['summary'],'checks':len(checks),'failed':[c for c in checks if not c['passed']],'report_sha256':digest(out),'own_closed_charge':ourcharge,'final_receipt':os.environ.get('E15_COMMAND_LEASE_ID')},ensure_ascii=False))
