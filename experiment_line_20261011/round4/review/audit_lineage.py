"""Independent exact v3/v4 lineage reconstruction; no model or test reader."""
from pathlib import Path
LEGACY={'tune_cached','tune_screened','tune_grow_only','tune_fixed'}
STAGES=LEGACY|{'select_dynamic','pilot_dynamic','tune_conditional','select_fixed','pilot_fixed'}
LINEAGE_SHA='7adbca7ff51cedb9ec9ee52d88cf2b1cb3c84f446af3a995eaca9c9f42aea786'
CLEARANCE_SHA='bad80ae10d79ec3291230250d65618c6bb453b7dda6efb10cca779f79a1b2210'
DECISION_SHA='bed7fc9882d1c2e1731d53b8ebd4a10a206405ad050281ba2de5f72eba51ac14'
SNAPSHOT_V4_SHA='0bf609791b9ac402319f84a34507d0218a96a1725396f7b12f4d0280f1540fc6'

def lineage_evidence(root,signature,read,sha):
 root=Path(root);project=root.parents[1]
 if 'pretest_lineage_sha256' not in signature:return {'stage_signatures':{s:signature for s in STAGES},'artifacts':{},'legacy_signature':None}
 assert signature['pretest_lineage_sha256']==LINEAGE_SHA==sha(root/'PRETEST_LINEAGE_v4.json')
 lineage=read(root/'PRETEST_LINEAGE_v4.json');assert lineage['schema_version']==1 and lineage['amendment']=='resource-only-v4' and set(lineage['completed_stages'])==LEGACY
 legacy=lineage['legacy_signature'];artifacts={str((root/'PRETEST_LINEAGE_v4.json').relative_to(project)):LINEAGE_SHA}
 def add(name,expected):
  name=Path(name);assert not name.is_absolute() and '..' not in name.parts
  p=project/name;assert p.resolve().is_relative_to(project.resolve()) and sha(p)==expected
  artifacts[str(name)]=expected;return p
 oldp=add(lineage['legacy_clearance']['path'],CLEARANCE_SHA);assert lineage['legacy_clearance']['sha256']==CLEARANCE_SHA and oldp==root/'resource_amendment_v4/original_v3/REVIEW_CLEARANCE.json'
 old=read(oldp);assert old['signature']==legacy and old['decision']=='cleared' and old['reviewer_role']=='theory';add(old['review_artifact'],old['review_sha256'])
 ref=lineage['legacy_snapshot'];assert ref=={'path':old['reviewed_manifest_path'],'sha256':old['reviewed_manifest_sha256']}
 snap=add(ref['path'],ref['sha256']);manifest=read(snap);assert manifest['signature']==legacy
 required=legacy['sources']|{str((root/'PROTOCOL.md').relative_to(project)):legacy['protocol_sha256'],str((root/'configs/satellite_split.json').relative_to(project)):legacy['split_sha256']}
 assert all(manifest['files'].get(name)==h for name,h in required.items())
 for name,h in manifest['files'].items():add(str((snap.parent/'files'/name).relative_to(project)),h)
 decision=read(add(lineage['resource_decision']['path'],DECISION_SHA));assert lineage['resource_decision']=={'path':'research/continuous_20261012/reviews/HB02_STORAGE_DECISION.json','sha256':DECISION_SHA}
 assert decision['decision']=='approved_resource_only_pending_exact_lineage_review' and decision['cumulative_artifact_limit_bytes']==2147483648 and decision['new_artifact_limit_per_stage_bytes']==1073741824 and decision['training_search_proxy_ceiling']==1_500_000_000_000 and decision['stage_wall_time_limit_seconds']==1800 and decision['numerical_or_scientific_changes_authorized'] is False
 new_snapshot=root/'pretest_snapshot_v4/MANIFEST.json';assert sha(new_snapshot)==SNAPSHOT_V4_SHA;new=read(new_snapshot);assert new['signature']==signature and new['legacy_signature']==legacy and new['legacy_completed_stages']==lineage['completed_stages']
 for name,h in new['files'].items():assert sha(new_snapshot.parent/'files'/name)==h
 runner=str((root/'code/study.py').relative_to(project));assert set(signature['sources'])==set(legacy['sources'])
 assert all(h==signature['sources'][n] for n,h in legacy['sources'].items() if n!=runner)
 assert signature['split_sha256']==legacy['split_sha256'] and signature['declared_test_sha256']==legacy['declared_test_sha256']
 stages={s:legacy if s in LEGACY else signature for s in STAGES}
 for s,item in lineage['completed_stages'].items():
  d=root/'results'/s;assert sha(d/'freeze.json')==item['freeze_sha256'] and sha(d/'completion.json')==item['completion_sha256'];assert read(d/'freeze.json')['signature']==legacy
 for p in (root/'results').glob('*/freeze.json'):
  assert p.parent.name in stages;f=read(p);assert f['stage']==p.parent.name and f['signature']==stages[p.parent.name]
 return {'stage_signatures':stages,'artifacts':artifacts,'legacy_signature':legacy,'lineage_sha256':LINEAGE_SHA}

def verify_lock_lineage(lock,evidence):
 if evidence['legacy_signature'] is not None:
  assert lock['legacy_signature']==evidence['legacy_signature'] and lock['lineage_sha256']==evidence['lineage_sha256'] and lock['lineage_artifacts']==evidence['artifacts']
