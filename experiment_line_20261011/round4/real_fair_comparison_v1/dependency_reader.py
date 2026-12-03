"""Authentic accepted-candidate dependency for a separate scratch Journal.

No fake candidate terminal record is inserted into the scratch Journal. This
reader requires the actual candidate export and separately emitted independent
process/evidence acceptance, all pinned by the scratch attempt before launch.
"""
from dataclasses import dataclass
from pathlib import Path

from real_data import BASE, read_exact, parse, need, require_real, sha
from partial_export import PartialExport

_TOKEN = object()


@dataclass(frozen=True)
class CandidateDependency:
    seed: int
    selected_width: int
    selected_epoch: int
    selected_state: dict
    selected_state_sha256: str
    data: dict
    acceptance_sha256: str
    manifest_sha256: str
    algorithm_sources: dict
    _token: object


def _materialize(reader, value):
    if type(value) is dict:
        if set(value) == {'id','dtype','shape','nbytes'}:
            return reader.array(value)
        return {key:_materialize(reader,item) for key,item in value.items()}
    if type(value) is list:
        return [_materialize(reader,item) for item in value]
    return value


def _state_digest(state):
    import hashlib
    result=hashlib.sha256()
    for group in ('p','m','v','age'):
        for key in ('w','b','v','c'):
            a=state[group][key]
            result.update(group.encode()+key.encode()+str(a.shape).encode()+str(a.dtype).encode())
            result.update(a.tobytes(order='C'))
    for key in ('ids','born'):
        result.update(key.encode()+state[key].tobytes(order='C'))
    result.update(str((int(state['next_id']),int(state['step']))).encode())
    return result.hexdigest()


def read_accepted_candidate(capability, data):
    from attempts import WorkerSession, TrialCapability
    require_real(data,20114300)
    need(type(capability) is TrialCapability and capability._session is WorkerSession.current() and
         not capability.fixture and not capability._poisoned, 'live real scratch ownership required')
    session=capability._session;session._check_live();spec=session.claim['spec']
    need(spec['config']=={'task':'R04-E14-REAL-FAIR-FIRST-SEED01','scope':'incomplete_real_development_cohort',
         'arm':'scratch','seed':20114300},'scratch request differs')
    pin=spec.get('candidate_dependency')
    need(type(pin) is dict and set(pin)=={'acceptance_path','acceptance_sha256','export_root','manifest_sha256'},
         'candidate dependency not pinned before scratch launch')
    path=Path(pin['acceptance_path'])
    need(path==BASE/'acceptance/R04-E14-CANDIDATE01.json' and
         spec['sources'].get(str(path))==pin['acceptance_sha256'],'candidate acceptance pin/path differs')
    accepted=parse(read_exact(path,262144,pin['acceptance_sha256']))
    need(set(accepted)=={'schema','task','attempt_id','arm','seed','decision','independent_reviewer',
         'complete_fit','process_reaped','process_group_clear','unresolved_intents','failure_count',
         'full_grammar_and_numerical_audit_pass','data','algorithm','algorithm_sources','export_root',
         'manifest_sha256','selected_width','selected_epoch','selected_state_sha256','scientific_acceptance'},
         'candidate acceptance schema')
    need(accepted['schema']=='E14-accepted-partial-fit-v1' and accepted['task']=='R04-E14-REAL-FAIR-FIRST-SEED01'
         and accepted['attempt_id']=='FAIR01/main/20114300/candidate/attempt01' and accepted['arm']=='candidate' and
         accepted['seed']==20114300 and accepted['decision']=='accept_one_real_fit_only' and
         type(accepted['independent_reviewer']) is str and accepted['independent_reviewer'] not in ('','/root')
         and all(accepted[k] is True for k in ('complete_fit','process_reaped','process_group_clear',
                                              'full_grammar_and_numerical_audit_pass'))
         and type(accepted['unresolved_intents']) is int and accepted['unresolved_intents']==0
         and type(accepted['failure_count']) is int and accepted['failure_count']==0
         and accepted['scientific_acceptance'] is False,'candidate was not independently accepted')
    need(accepted['data']==data.specification(),'candidate/scratch data differs')
    from scientific_validator import CONFIG
    need(accepted['algorithm']==CONFIG,'candidate/scratch scientific algorithm differs')
    expected_paths={str(BASE/'engine.py'),str(BASE/'numerics.py'),
                    str(BASE.parent/'adapter_witness_bridge_v1/frozen_costs.py'),
                    str(BASE.parent/'adapter_witness_bridge_v1/scientific_validator.py')}
    need(type(accepted['algorithm_sources']) is dict and set(accepted['algorithm_sources'])==expected_paths,
         'candidate algorithm source coverage')
    for source,digest in accepted['algorithm_sources'].items():
        need(spec['sources'].get(source)==digest and sha(read_exact(source,1024**2))==digest,
             'candidate and scratch source differs')
    need(pin['export_root']==accepted['export_root'] and pin['manifest_sha256']==accepted['manifest_sha256'],
         'accepted candidate export pin differs')
    export_root=Path(pin['export_root'])
    need(export_root.is_absolute() and export_root.is_relative_to(BASE/'check_runs'), 'candidate export scope')
    reader=PartialExport(export_root,pin['manifest_sha256'])
    content=reader.manifest['content'];fit=content['fit'];terminal=content['terminal']
    need(fit['arm']=='candidate' and fit['seed']==20114300 and content['data']==data.specification() and
         terminal['status']=='complete_failure_free' and terminal['selected_state']==fit['selected_state'] and
         terminal['selected_epoch']==fit['selected_epoch'] and fit['terminal_epoch']==120,
         'actual candidate export identity/complete selected state differs')
    state=_materialize(reader,fit['selected_state'])
    # State structure was independently accepted; revalidate every physical field
    # again at this actual dependency boundary, without initialization/training.
    from numerics import validate_state
    validate_state(state,d=36,c=6)
    width=len(state['ids']);epoch=fit['selected_epoch'];state_sha=_state_digest(state)
    need(4<=width<=20 and type(epoch) is int and epoch in range(0,121,5) and
         (width,epoch,state_sha)==(accepted['selected_width'],accepted['selected_epoch'],
                                  accepted['selected_state_sha256']) and
         terminal['selected_state_sha256']==state_sha,'selected candidate dependency differs')
    session._check_live()
    return CandidateDependency(20114300,width,epoch,state,state_sha,data.specification(),
        pin['acceptance_sha256'],pin['manifest_sha256'],accepted['algorithm_sources'],_TOKEN)


def require_candidate_dependency(value,data,seed,initial_width):
    require_real(data,seed)
    need(type(value) is CandidateDependency and value._token is _TOKEN and value.seed==seed and
         type(initial_width) is int and value.selected_width==initial_width and value.data==data.specification()
         and len(value.selected_state['ids'])==initial_width and
         _state_digest(value.selected_state)==value.selected_state_sha256,
         'scratch lacks exact accepted candidate-selected full-state dependency')
    return value
