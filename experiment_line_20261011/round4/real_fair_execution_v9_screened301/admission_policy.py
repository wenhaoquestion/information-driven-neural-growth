"""E19 screened prospective admission document limits; creates no approval."""
from pathlib import Path
import json
import re
BASE = Path(__file__).absolute().parent
PROJECT = BASE.parents[2]
TASK = 'R04-E26-SCREENED301-INTEGRATION01'
SLOT = 'FAIR01/main/20114301/screened/attempt01'
DOC_CAPS = {'runtime_spec':131072,'review':1048576,'entry':131072,'grant':16384,'coordinator':131072}
SOURCE_COUNT = 128
SOURCE_MAP_BYTES = 65536
SOURCE_BYTES = 16777216
PATH_BYTES = 4096
FUTURE_PATH_BYTES = 512
FIXED_PATHS = {'runtime_spec':BASE/'admissions/RUNTIME_SPEC.json',
 'review':BASE/'review/SCREENED301_EXECUTABLE_RESOURCE_REVIEW.json',
 'entry':BASE/'admissions/ENTRY_APPROVAL.json','grant':BASE/'admissions/RUNTIME_ADMISSION.json',
 'coordinator':BASE/'review/COORDINATOR_ACCEPTANCE.json'}
REVIEW_KEYS = {'schema','reviewer_role','reviewer','review_task','task','slot','decision','acceptance_id',
 'execution_admission_granted','design_manifest_sha256','protocol_sha256','F19_approval_sha256',
 'operational_addendum_sha256','bindings','conditions','resource_envelope_sha256'}
CONDITIONS = frozenset(('prospective_design_frozen','independent_F19_design_pass',
 'independent_executable_pass','independent_resource_pass','exact_runtime_environment_pass',
 'outside_observer_pass','strict_reader_export_pass','failure_paths_pass','source_cost_bounds_pass',
 'real_data_provenance_pass','operational_addendum_pass','incremental_contract_pass','shared_compute_phase_pass'))
ENTRY_KEYS = {'schema','task','seed','arms','decision','conditions','reviewer','acceptance_id',
 'design_manifest','design_approval','execution_review','theory_addendum','runtime_spec',
 'raw_read_allowlist','source_bindings'}
COORDINATOR_KEYS = {'schema','task','slot','decision','stage2_authorized','runtime_spec','execution_review','entry_execution','host_execution'}
ENTRY_EXECUTION = {'schema':'E20-entry-execution-policy-v1','publisher_path':str(BASE/'entry_dispatch.py'),
 'whole_seconds':900,'once_commit_before_entry':True,'no_retry_on_unknown':True,
 'historical_residual_policy':'acknowledged_unknown_no_global_clearance_claim','external_whole_receipt_required':True}
HOST_EXECUTION = {'schema':'E21-finite-host-policy-v1',
 'journal_and_supervisor_path':str(BASE/'host_boundary.py'),'whole_seconds':900,
 'durable_intent_before_host':True,'no_retry_on_unknown':True,'external_tool_receipt_required':True,
 'trusted_boundary':'coordinator_journal_single_stdlib_supervisor',
 'timing_coverage_required_for_pass':True,'final_admin_cost_separate':True}

def need(ok, message):
 if not ok: raise RuntimeError(message)

def validate_pin(pin, kind=None):
 need(type(pin) is dict and set(pin)=={'path','sha256'},'exact prospective pin')
 path=pin['path'];digest=pin['sha256']
 need(type(path) is str and len(path.encode())<=PATH_BYTES and Path(path).is_absolute() and '..' not in Path(path).parts and str(Path(path))==path,'pin path envelope')
 need(type(digest) is str and re.fullmatch('[0-9a-f]{64}',digest) is not None,'pin digest envelope')
 if kind is not None:
  need(path==str(FIXED_PATHS[kind]) and len(path.encode())<=FUTURE_PATH_BYTES and len(json.dumps(path).encode())<=4096,'fixed future document path')
 return pin

def validate_sources(bindings):
 need(type(bindings) is dict and 1<=len(bindings)<=SOURCE_COUNT,'source count envelope')
 for path,digest in bindings.items(): validate_pin({'path':path,'sha256':digest})
 need(len(json.dumps(bindings,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode())<=SOURCE_MAP_BYTES,'source-map byte envelope')
 return bindings

def validate_conditions(conditions):
 need(type(conditions) is dict and set(conditions)==CONDITIONS and
      all(value is True for value in conditions.values()),'an exact independent condition remains open')
 return conditions

def validate_entry(entry):
 need(type(entry) is dict and set(entry)==ENTRY_KEYS,'exact entry approval schema')
 need(entry['schema']=='E15-data-entry-approval-v1' and entry['task']==TASK and
      type(entry['seed']) is int and entry['seed']==20114301 and entry['arms']==['screened'] and
      entry['decision']=='pass_independent_execution_admission','entry decision/slot identity')
 for key in ('reviewer','acceptance_id'):
  need(type(entry[key]) is str and 1<=len(entry[key].encode())<=128 and entry[key]!='/root','entry independent identity')
 validate_conditions(entry['conditions']);validate_sources(entry['source_bindings'])
 validate_pin(entry['execution_review'],'review');validate_pin(entry['runtime_spec'],'runtime_spec')
 for key in ('design_manifest','design_approval','theory_addendum'):validate_pin(entry[key])
 need(type(entry['raw_read_allowlist']) is dict and len(entry['raw_read_allowlist'])==2,'raw allowlist count')
 validate_sources(entry['raw_read_allowlist'])
 return entry

def validate_review(review):
 need(type(review) is dict and set(review)==REVIEW_KEYS,'exact screened review schema fields')
 need(review['schema']=='E15-executable-admission-review-v1' and review['review_task']=='R04-F28-SCREENED301-EXECUTABLE-REVIEW01' and
      review['task']==TASK and review['slot']==SLOT and review['decision']=='accepted_exact_e26_screened301_execution' and
      review['reviewer_role']=='formal' and review['execution_admission_granted'] is True,'actual allocated screened review decision required')
 for key in ('reviewer','acceptance_id'):need(type(review[key]) is str and 1<=len(review[key].encode())<=128 and review[key]!='/root','review identity length')
 validate_sources(review['bindings']);validate_conditions(review['conditions'])
 for key in ('design_manifest_sha256','protocol_sha256','F19_approval_sha256','operational_addendum_sha256','resource_envelope_sha256'):
  need(type(review[key]) is str and re.fullmatch('[0-9a-f]{64}',review[key]) is not None,'review digest envelope')
 return review

def validate_coordinator(record,spec_pin,review_pin):
 validate_pin(spec_pin,'runtime_spec');validate_pin(review_pin,'review')
 need(type(record) is dict and set(record)==COORDINATOR_KEYS,'exact Stage2 coordinator schema')
 need(record['schema']=='E26-screened301-stage2-acceptance-v1' and record['task']==TASK and record['slot']==SLOT and
      record['decision']=='accepted_for_original_once' and record['stage2_authorized'] is True and
      record['runtime_spec']==spec_pin and record['execution_review']==review_pin,'coordinator Stage2 acceptance absent')
 policy=record['entry_execution']
 need(type(policy) is dict and set(policy)==set(ENTRY_EXECUTION) and
      all(type(policy[k]) is type(value) and policy[k]==value for k,value in ENTRY_EXECUTION.items()),
      'exact whole-invocation once-entry policy required')
 host=record['host_execution']
 need(type(host) is dict and set(host)==set(HOST_EXECUTION) and
      all(type(host[k]) is type(value) and host[k]==value for k,value in HOST_EXECUTION.items()),
      'exact finite host-boundary policy required')
 return record
