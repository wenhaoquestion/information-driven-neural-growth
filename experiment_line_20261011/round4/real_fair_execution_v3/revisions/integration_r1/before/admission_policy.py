"""E16 prospective admission document limits; creates no approval."""
from pathlib import Path
import json
import re
BASE = Path(__file__).absolute().parent
PROJECT = BASE.parents[2]
TASK = 'R04-E16-BOUNDED-IO-SCREENED01'
SLOT = 'FAIR01/main/20114300/screened/attempt01'
DOC_CAPS = {'runtime_spec':131072,'review':1048576,'entry':131072,'grant':16384,'coordinator':131072}
SOURCE_COUNT = 128
SOURCE_MAP_BYTES = 65536
SOURCE_BYTES = 16777216
PATH_BYTES = 4096
FUTURE_PATH_BYTES = 512
FIXED_PATHS = {'runtime_spec':BASE/'admissions/RUNTIME_SPEC.json',
 'review':PROJECT/'formal_verification_20261011/round4/execution_F22/EXECUTABLE_RESOURCE_REVIEW.json',
 'entry':BASE/'admissions/ENTRY_APPROVAL.json','grant':BASE/'admissions/RUNTIME_ADMISSION.json',
 'coordinator':PROJECT/'research/continuous_20261012/reviews/FAIR01_E16_STAGE2_ACCEPTANCE.json'}
REVIEW_KEYS = {'schema','reviewer_role','reviewer','review_task','task','slot','decision','acceptance_id',
 'execution_admission_granted','design_manifest_sha256','protocol_sha256','F19_approval_sha256',
 'operational_addendum_sha256','bindings','conditions','resource_envelope_sha256'}
COORDINATOR_KEYS = {'schema','task','slot','decision','stage2_authorized','runtime_spec','execution_review'}

def need(ok, message):
 if not ok: raise RuntimeError(message)

def validate_pin(pin, kind=None):
 need(type(pin) is dict and set(pin)=={'path','sha256'},'exact prospective pin')
 path=pin['path'];digest=pin['sha256']
 need(type(path) is str and len(path.encode())<=PATH_BYTES and Path(path).is_absolute() and '..' not in Path(path).parts,'pin path envelope')
 need(type(digest) is str and re.fullmatch('[0-9a-f]{64}',digest) is not None,'pin digest envelope')
 if kind is not None:
  need(path==str(FIXED_PATHS[kind]) and len(path.encode())<=FUTURE_PATH_BYTES and len(json.dumps(path).encode())<=4096,'fixed future document path')
 return pin

def validate_sources(bindings):
 need(type(bindings) is dict and 1<=len(bindings)<=SOURCE_COUNT,'source count envelope')
 for path,digest in bindings.items(): validate_pin({'path':path,'sha256':digest})
 need(len(json.dumps(bindings,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode())<=SOURCE_MAP_BYTES,'source-map byte envelope')
 return bindings

def validate_review(review):
 need(type(review) is dict and set(review)==REVIEW_KEYS,'exact F22 schema fields')
 need(review['schema']=='E15-executable-admission-review-v1' and review['review_task']=='R04-F22-RESOURCE-DELTA-REVIEW01' and
      review['task']==TASK and review['slot']==SLOT and review['decision']=='accepted_exact_e16_execution' and
      review['reviewer_role']=='formal' and review['execution_admission_granted'] is True,'actual F22 decision required')
 for key in ('reviewer','acceptance_id'):need(type(review[key]) is str and 1<=len(review[key].encode())<=128,'review identity length')
 validate_sources(review['bindings'])
 for key in ('design_manifest_sha256','protocol_sha256','F19_approval_sha256','operational_addendum_sha256','resource_envelope_sha256'):
  need(type(review[key]) is str and re.fullmatch('[0-9a-f]{64}',review[key]) is not None,'review digest envelope')
 return review

def validate_coordinator(record,spec_pin,review_pin):
 need(type(record) is dict and set(record)==COORDINATOR_KEYS,'exact Stage2 coordinator schema')
 need(record['schema']=='E16-stage2-acceptance-v1' and record['task']==TASK and record['slot']==SLOT and
      record['decision']=='accepted_for_original_once' and record['stage2_authorized'] is True and
      record['runtime_spec']==spec_pin and record['execution_review']==review_pin,'coordinator Stage2 acceptance absent')
 return record
