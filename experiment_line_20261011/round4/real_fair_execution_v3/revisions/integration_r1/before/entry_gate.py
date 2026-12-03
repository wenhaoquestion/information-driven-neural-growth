"""Prospective data-entry gate. No approval is created by this module.

ENTRY_APPROVAL.json must be emitted only after independent executable/resource
review, bind the exact prospective design and F19 approval, and appear in the
owned attempt's already verified source map. Source-only E14 has no such file.
"""
from dataclasses import dataclass
from pathlib import Path
import os

from real_data import BASE, PROJECT, read_exact, parse, sha, need

import admission_policy as policy
from bounded_events import EVENTS

TASK = 'R04-E16-BOUNDED-IO-SCREENED01'
OWNER = '01a162e0-7b20-7833-96d1-9d90d0579895'
CONTROL = PROJECT / 'research/continuous_20261012'
APPROVAL = BASE / 'admissions/ENTRY_APPROVAL.json'
_CONDITIONS = frozenset(('prospective_design_frozen', 'independent_F19_design_pass',
    'independent_executable_pass', 'independent_resource_pass', 'exact_runtime_environment_pass',
    'outside_observer_pass', 'strict_reader_export_pass', 'failure_paths_pass',
    'source_cost_bounds_pass', 'real_data_provenance_pass', 'operational_addendum_pass',
    'incremental_contract_pass', 'shared_compute_phase_pass'))
_TOKEN = object()


def _live():
    EVENTS.take('control_read')
    need(not any(os.path.lexists(CONTROL / name) for name in ('STOP', 'STOP.json')), 'live STOP')
    control = parse(read_exact(CONTROL / 'CONTROL.json', 2*1024**2))
    need(control.get('mode') == 'active' and any(
        worker.get('role') == 'experiments' and worker.get('task_id') == TASK and
        worker.get('thread_id') == OWNER for worker in control.get('workers', [])), 'active task/owner differs')


def _pin(pin, allowed_root):
    need(type(pin) is dict and set(pin) == {'path','sha256'}, 'approval evidence pin schema')
    path = Path(pin['path'])
    need(path.is_absolute() and path.is_relative_to(allowed_root) and path.suffix == '.json',
         'approval evidence path scope')
    record = parse(read_exact(path, 2 * 1024**2, pin['sha256']))
    return record


@dataclass(frozen=True)
class DataEntryGrant:
    capability: object
    arm: str
    seed: int
    approval_sha256: str
    _token: object

    def check(self):
        from attempts import WorkerSession, TrialCapability
        need(self._token is _TOKEN and type(self.capability) is TrialCapability, 'unowned data-entry grant')
        cap = self.capability
        session = WorkerSession.current()
        need(session is cap._session and not cap.fixture and not cap._poisoned,
             'data entry requires the current unpoisoned real trial')
        session._check_live()
        _live()
        spec = session.claim['spec']
        need(spec.get('mock_process_fixture', False) is False and spec['config'] ==
             {'task': TASK, 'scope': 'incomplete_real_development_cohort', 'arm': self.arm, 'seed': self.seed},
             'real first-seed attempt configuration differs')
        need(spec['sources'].get(str(APPROVAL)) == self.approval_sha256, 'entry approval not source-bound')
        record = parse(read_exact(APPROVAL, policy.DOC_CAPS['entry'], self.approval_sha256))
        need(set(record) == {'schema','task','seed','arms','decision','conditions','reviewer','acceptance_id',
             'design_manifest','design_approval','execution_review','theory_addendum','runtime_spec',
              'raw_read_allowlist','source_bindings'},
             'entry approval schema differs')
        need(record['schema'] == 'E15-data-entry-approval-v1' and record['task'] == TASK and
             record['seed'] == 20114300 and record['arms'] == ['screened'] and
             record['decision'] == 'pass_independent_execution_admission' and
             type(record['reviewer']) is str and record['reviewer'] not in ('', '/root') and
             type(record['acceptance_id']) is str and record['acceptance_id'], 'entry approval identity/decision')
        need(type(record['conditions']) is dict and set(record['conditions']) == _CONDITIONS and
             all(value is True for value in record['conditions'].values()), 'an independent execution gate remains open')
        from real_data import TRAIN, SPLIT, TRAIN_SHA, SPLIT_SHA
        need(record['raw_read_allowlist'] == {str(TRAIN):TRAIN_SHA, str(SPLIT):SPLIT_SHA}, 'data access allowlist differs')
        design = _pin(record['design_manifest'], PROJECT / 'theory_line_20261011/round4/fair_fixed_comparison_v1')
        reviewed_design = _pin(record['design_approval'], PROJECT / 'formal_verification_20261011/round4/fair_F19')
        policy.validate_pin(record['execution_review'],'review')
        executable = policy.validate_review(parse(read_exact(Path(record['execution_review']['path']),policy.DOC_CAPS['review'],record['execution_review']['sha256'])))
        addendum = _pin(record['theory_addendum'], PROJECT / 'theory_line_20261011/round4/real_execution_contract_v1')
        policy.validate_pin(record['runtime_spec'],'runtime_spec')
        frozen_spec = parse(read_exact(Path(record['runtime_spec']['path']),policy.DOC_CAPS['runtime_spec'],record['runtime_spec']['sha256']))
        need(addendum.get('id') == 'FAIR01-E15-OPERATIONAL-ADDENDUM01' and
             addendum.get('state') == 'frozen_pre_outcome_ready_for_F21' and
             addendum.get('execution_admission') is False,
             'common pre-outcome900 addendum binding differs')
        addendum_path = PROJECT / addendum['path']
        need(addendum_path.is_relative_to(PROJECT / 'theory_line_20261011/round4/real_execution_contract_v1'),
             'operational addendum outside theory ownership')
        read_exact(addendum_path, 262144, addendum['sha256'])
        need(frozen_spec.get('task') == TASK and frozen_spec.get('slot') ==
             'FAIR01/main/20114300/screened/attempt01', 'exact execution spec differs')
        need(design.get('schema')=='fair01-design-freeze-v1' and
             design.get('task_id')=='R04-T-FAIR-FIXED-DESIGN01' and
             design.get('state')=='frozen_pre_outcome_pending_F19_acceptance' and
             type(design.get('files')) is list and 1<=len(design['files'])<=128,
             'exact frozen prospective design identity')
        design_files={}
        for row in design['files']:
            need(type(row) is dict and set(row)=={'path','sha256','bytes'} and
                 type(row['path']) is str and type(row['bytes']) is int and
                 0<=row['bytes']<=2*1024**2, 'design payload envelope')
            relative=Path(row['path'])
            need(not relative.is_absolute() and '..' not in relative.parts and
                 relative.as_posix()==row['path'] and row['path'] not in design_files,
                 'design payload normalized unique relative path')
            path=PROJECT/relative
            need(path.is_relative_to(PROJECT/'theory_line_20261011/round4/fair_fixed_comparison_v1'),
                 'design payload outside frozen theory package')
            payload=read_exact(path,2*1024**2,row['sha256'])
            need(len(payload)==row['bytes'],'design payload byte count differs')
            design_files[row['path']]=row['sha256']
        protocol_path='theory_line_20261011/round4/fair_fixed_comparison_v1/design_v1/PROTOCOL.md'
        protocol_sha=design_files.get(protocol_path)
        need(type(protocol_sha) is str,'prospective protocol absent from frozen design')
        need(reviewed_design.get('acceptance_id')=='R04-F19-DESIGN-APPROVAL01' and
             reviewed_design.get('task_id')=='R04-F19-FAIR-CLAIM-AUDIT01' and
             reviewed_design.get('passed') is True and
             reviewed_design.get('decision')=='approve_prospective_scientific_design_only' and
             reviewed_design.get('execution_admission_granted') is False and
             reviewed_design.get('design_manifest_sha256')==record['design_manifest']['sha256'] and
             reviewed_design.get('design_manifest')=={
                 'path':str(Path(record['design_manifest']['path']).relative_to(PROJECT)),
                 'sha256':record['design_manifest']['sha256']} and
             reviewed_design.get('protocol_sha256')==protocol_sha,
             'F19 approval does not approve this exact frozen design/protocol')
        need(executable.get('schema')=='E15-executable-admission-review-v1' and
             executable.get('task')==TASK and
             executable.get('decision')=='accepted_exact_e16_execution' and
             executable.get('reviewer')==record['reviewer'] and
             executable.get('acceptance_id')==record['acceptance_id'] and
             executable.get('design_manifest_sha256')==record['design_manifest']['sha256'] and
             executable.get('protocol_sha256')==protocol_sha and
             executable.get('F19_approval_sha256')==record['design_approval']['sha256'] and
             executable.get('conditions')==record['conditions'] and
              executable.get('reviewer_role')=='formal' and executable.get('execution_admission_granted') is True and
             all(executable.get('bindings',{}).get(path)==digest for path,digest in record['source_bindings'].items()) and
              executable.get('bindings',{}).get(record['runtime_spec']['path'])==record['runtime_spec']['sha256'] and
              executable.get('operational_addendum_sha256')==record['theory_addendum']['sha256'],
             'independent executable review does not bind exact design/F19/conditions/source')
        policy.validate_sources(record['source_bindings'])
        for filename in ('real_data.py','entry_gate.py','engine.py','numerics.py','journal_bridge.py',
                         'dependency_reader.py','partial_export.py','relation_audit.py','observation.py'):
            path = str(BASE / filename)
            expected = record['source_bindings'].get(path)
            need(type(expected) is str and expected == spec['sources'].get(path), 'required executable source not enrolled')
        for path, expected in record['source_bindings'].items():
            need(spec['sources'].get(path) == expected and sha(read_exact(path, 16 * 1024**2)) == expected,
                 'entry/executable source changed')
        return self


def authorize_data_entry(capability, *, arm, seed, approval_path, approval_sha256):
    need(type(arm) is str and arm == 'screened' and
         type(seed) is int and seed == 20114300, 'unadmitted arm/seed')
    need(Path(approval_path) == APPROVAL, 'entry approval path differs')
    need(type(approval_sha256) is str and len(approval_sha256) == 64 and
         all(c in '0123456789abcdef' for c in approval_sha256), 'approval digest malformed')
    return DataEntryGrant(capability, arm, seed, approval_sha256, _TOKEN).check()
