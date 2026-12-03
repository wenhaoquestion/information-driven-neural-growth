"""FAIR01 strict external-control metadata contract; no scientific certification.

Reads JSON metadata only. Does not import a learner or read arrays/data/receipts.
E14 must separately provide the independent state/stream/cost semantic validator.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent
PLAN = json.loads((ROOT / 'MANIFEST_TEMPLATE.json').read_text())
E14_ROOT = 'experiment_line_20261011/round4/real_fair_comparison_v1/'
REFERENCE_ROOTS = {
    'F19_acceptance_ref': ('formal_verification_20261011/round4/fair_F19/',),
    'executable_admission_ref': (E14_ROOT, 'research/continuous_20261012/reviews/'),
    'artifact': (E14_ROOT,),
}


def require(test, message):
    if not test:
        raise ValueError(message)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'duplicate JSON key: ' + key)
        result[key] = value
    return result


def exact_keys(value, keys, label):
    require(isinstance(value, dict) and set(value) == set(keys), label + ': exact keys')


def digest(value):
    require(isinstance(value, str) and len(value) == 64 and
            all(c in '0123456789abcdef' for c in value), 'invalid SHA256')


def reference(value, role='artifact'):
    exact_keys(value, ['path', 'sha256'], 'reference')
    p = value['path']
    require(isinstance(p, str) and bool(p) and '\\' not in p and
            not PurePosixPath(p).is_absolute() and
            str(PurePosixPath(p)) == p and '..' not in PurePosixPath(p).parts,
            'invalid normalized project-relative reference path')
    require(any(p.startswith(root) and len(p) > len(root)
                for root in REFERENCE_ROOTS[role]), 'reference outside allowed role root')
    require('sat.tst' not in p and 'test_prediction' not in p,
            'forbidden test reference')
    digest(value['sha256'])


def number(value, label, minimum=0, maximum=None):
    require(type(value) in (int, float) and math.isfinite(value) and value >= minimum,
            label + ': finite nonnegative numeric required')
    if maximum is not None:
        require(value <= maximum, label + ': maximum')


def integer(value, label):
    require(type(value) is int and value >= 0, label + ': nonnegative integer required')


def request_signature(req, source_sha, binding_sha):
    body = {'request': req, 'common': PLAN['common'],
            'cosine_formula': PLAN['cosine_formula'],
            'source_signature_sha256': source_sha, 'input_binding_sha256': binding_sha}
    return hashlib.sha256(json.dumps(body, sort_keys=True, separators=(',', ':'),
                                     allow_nan=False).encode()).hexdigest()


def validate(bundle, expected_design_sha):
    keys = ['schema', 'design_manifest_sha256', 'input_binding_sha256',
            'source_signature_sha256', 'F19_acceptance_ref', 'executable_admission_ref',
            'semantic_validator_ref', 'semantic_validation_receipt_ref',
            'main_manifest_ref',
            'records', 'physical_runs', 'unknown_overhead_components']
    exact_keys(bundle, keys, 'external controls')
    require(bundle['schema'] == 'fair01-external-controls-v1', 'wrong external kind/schema')
    digest(expected_design_sha)
    require(bundle['design_manifest_sha256'] == expected_design_sha, 'unreviewed design hash')
    binding_sha = hashlib.sha256((ROOT/'INPUT_BINDINGS.json').read_bytes()).hexdigest()
    require(bundle['input_binding_sha256'] == binding_sha, 'input binding changed')
    digest(bundle['source_signature_sha256'])
    for k in ['F19_acceptance_ref', 'executable_admission_ref', 'semantic_validator_ref',
              'semantic_validation_receipt_ref']:
        reference(bundle[k], k if k in REFERENCE_ROOTS else 'artifact')
    reference(bundle['main_manifest_ref'])
    require(isinstance(bundle['unknown_overhead_components'], list) and
            all(isinstance(x, str) and x for x in bundle['unknown_overhead_components']),
            'unknown overhead must be explicit list')
    expected = [x for x in PLAN['fit_execution_order'] if x['kind']=='external_fixed_control']
    require(isinstance(bundle['records'], list) and len(bundle['records']) == 8,
            'all eight controls required; partial is not complete')
    physical = bundle['physical_runs']
    require(isinstance(physical, list) and physical, 'physical execution ledger required')
    by_physical = {}
    for row in physical:
        exact_keys(row, ['physical_id', 'receipt_ref', 'incurred_fit_proxy',
                         'outer_seconds', 'artifact_bytes', 'failed', 'unresolved_intent'], 'physical run')
        require(isinstance(row['physical_id'], str) and row['physical_id'] and
                row['physical_id'] not in by_physical, 'duplicate/missing physical run')
        reference(row['receipt_ref'])
        integer(row['incurred_fit_proxy'], 'physical proxy')
        require(row['incurred_fit_proxy'] > 0, 'complete physical fit cannot have zero cost')
        integer(row['artifact_bytes'], 'physical bytes')
        number(row['outer_seconds'], 'outer seconds')
        require(row['failed'] is False and row['unresolved_intent'] is False,
                'failed/unresolved run cannot certify complete controls')
        by_physical[row['physical_id']] = row
    seen_physical = set()
    for req, row in zip(expected, bundle['records']):
        exact_keys(row, ['logical_id', 'kind', 'seed', 'control_id', 'width', 'schedule',
                        'candidate_dependency', 'status', 'request_signature_sha256',
                        'physical_id', 'alias_of', 'alias_equivalence_ref',
                        'standalone_fit_proxy', 'selected', 'terminal', 'checkpoints',
                        'completed_epochs', 'accepted_births', 'accepted_deletions',
                        'query_counts', 'stream_manifest_ref', 'cost_ledger_ref'], 'control record')
        for field in ['logical_id', 'kind', 'seed', 'control_id', 'width', 'schedule', 'candidate_dependency']:
            require(row[field] == req[field], 'control request/order mismatch: ' + field)
        require(row['candidate_dependency'] is None, 'forged scratch prerequisite forbidden')
        require(row['status'] == 'complete_failure_free', 'incomplete/failed control')
        require(row['request_signature_sha256'] == request_signature(
            req, bundle['source_signature_sha256'], binding_sha), 'request signature mismatch')
        require(row['physical_id'] in by_physical, 'missing physical execution')
        require(row['physical_id'] not in seen_physical, 'distinct controls cannot share a physical run')
        seen_physical.add(row['physical_id'])
        if row['alias_of'] is None:
            require(row['alias_equivalence_ref'] is None, 'unexpected alias evidence')
        else:
            require(req['control_id'] == 'fixed8_constant' and
                    row['alias_of'] == str(req['seed']) + '/scratch',
                    'only same-seed fixed8 to scratch alias is allowed')
            reference(row['alias_equivalence_ref'])
        integer(row['standalone_fit_proxy'], 'standalone full fit proxy')
        require(row['standalone_fit_proxy'] > 0, 'standalone fit cannot become free via alias')
        require(type(row['completed_epochs']) is int and row['completed_epochs'] == 120,
                'full 120-epoch tail required')
        require(type(row['accepted_births']) is int and row['accepted_births'] == 0 and
                type(row['accepted_deletions']) is int and row['accepted_deletions'] == 0,
                'fixed control edited architecture')
        cps = row['checkpoints']
        require(isinstance(cps, list) and len(cps) == 25, '25 checkpoints required')
        for epoch, cp in zip(PLAN['common']['checkpoint_epochs'], cps):
            exact_keys(cp, ['epoch', 'gate_ce', 'state_ref'], 'checkpoint')
            require(type(cp['epoch']) is int and cp['epoch'] == epoch, 'checkpoint epoch/order')
            number(cp['gate_ce'], 'gate CE'); reference(cp['state_ref'])
        best = min(cps, key=lambda x: (x['gate_ce'], x['epoch']))
        for name in ['selected', 'terminal']:
            item = row[name]
            fields = ['epoch', 'width', 'allocated_parameters', 'state_ref']
            if name == 'selected': fields += ['development_ce', 'development_accuracy']
            exact_keys(item, fields, name)
            require(item['width'] == req['width'] and type(item['width']) is int,
                    'fixed width changed')
            require(type(item['allocated_parameters']) is int and
                    item['allocated_parameters'] == 43*req['width']+6, 'allocated parameter mismatch')
            reference(item['state_ref'])
            if name == 'selected':
                number(item['development_ce'], 'development CE')
                number(item['development_accuracy'], 'development accuracy', maximum=1)
            require(type(item['epoch']) is int, 'epoch integer required')
        require(row['selected']['epoch'] == best['epoch'] and
                row['selected']['state_ref'] == best['state_ref'], 'earliest selected checkpoint mismatch')
        require(row['terminal']['epoch'] == 120 and row['terminal']['state_ref'] == cps[-1]['state_ref'],
                'terminal state mismatch')
        exact_keys(row['query_counts'], ['fit', 'gate', 'development', 'structural'], 'query counts')
        for n in row['query_counts'].values(): integer(n, 'query count')
        require(row['query_counts']['gate'] == 25 and row['query_counts']['structural'] == 0
                and row['query_counts']['development'] == 1,
                'fixed checkpoint/adaptive query mismatch')
        for name in ['stream_manifest_ref', 'cost_ledger_ref']: reference(row[name])
    require(seen_physical == set(by_physical), 'unreferenced physical runs in control ledger')
    require(sum(p['incurred_fit_proxy'] for p in physical) <= 200_000_000_000,
            'control ledger alone exceeds study fitting ceiling')
    return {'metadata_passed': True, 'controls': 8, 'scientific_acceptance': False,
            'semantic_validation_performed': False, 'receipt_contents_rehashed': False,
            'warning': 'Shape/signature checks only; independent E14 full semantic validation and admission required.'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('--expected-design-sha', required=True)
    args = parser.parse_args()
    obj = json.loads(args.manifest.read_text(), object_pairs_hook=unique_object,
                     parse_constant=lambda s: (_ for _ in ()).throw(ValueError(s)))
    print(json.dumps(validate(obj, args.expected_design_sha), indent=2))
