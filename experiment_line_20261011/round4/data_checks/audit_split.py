"""Independent training-only split/preprocessing reconstruction; no model imports."""
import os
for name in ('OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[name] = '1'
import sys
sys.dont_write_bytecode = True
from pathlib import Path
import hashlib
import io
import json
import math
import time
import numpy as np

HERE = Path(__file__).resolve().parent
ROUND = HERE.parent
PROJECT = ROUND.parents[1]
CONTROL = PROJECT/'research/continuous_20261012'


def guard():
    if (CONTROL/'STOP.json').exists():
        raise RuntimeError('STOP present: audit stopped')
    control = json.loads((CONTROL/'CONTROL.json').read_text())
    if control.get('mode') != 'active' or control.get('round') != 'round04':
        raise RuntimeError('Expected active round04 control')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def array_sha(array):
    return sha(np.ascontiguousarray(array).tobytes())


def main():
    guard()
    started = time.perf_counter()
    train_path = ROUND/'data_provenance/sat.trn'
    split_path = ROUND/'configs/satellite_split.json'
    manifest_path = ROUND/'pretest_snapshot_v2/MANIFEST.json'
    archived_split_path = ROUND/'pretest_snapshot_v2/files/experiment_line_20261011/round4/configs/satellite_split.json'
    # Explicit allowlist: sat.tst is never opened, hashed, decoded, or counted.
    paths = (train_path, split_path, manifest_path, archived_split_path)
    contents = {p:p.read_bytes() for p in paths}
    source_hashes = {str(p.relative_to(PROJECT)):sha(contents[p]) for p in paths}
    split = json.loads(contents[split_path])
    manifest = json.loads(contents[manifest_path])
    frozen_split_key = 'experiment_line_20261011/round4/configs/satellite_split.json'
    checks = []
    def verify(condition, description):
        if not condition:
            raise AssertionError(description)
        checks.append(description)
    verify(sha(contents[split_path]) == manifest['signature']['split_sha256'], 'working split matches snapshot signature')
    verify(sha(contents[split_path]) == manifest['files'][frozen_split_key], 'working split matches snapshot file inventory')
    verify(contents[split_path] == contents[archived_split_path], 'working and archived split bytes identical')
    verify(sha(contents[train_path]) == split['source_sha256'], 'training bytes match frozen split source hash')
    verify(split['seed'] == 20114001, 'split seed exactly 20114001')
    labels = [1,2,3,4,5,7]
    verify(split['labels'] == labels, 'class vocabulary exactly [1,2,3,4,5,7]')

    raw = np.loadtxt(io.BytesIO(contents[train_path]), dtype=np.float64)
    verify(raw.shape == (4435,37), 'official training shape 4435 by 37')
    verify(np.isfinite(raw).all() and np.array_equal(raw,np.floor(raw)), 'all training entries finite integers')
    features = raw[:,:-1]
    original_y = raw[:,-1].astype(np.int64)
    verify(np.unique(original_y).tolist() == labels, 'observed training class vocabulary exactly matches')
    encoded_y = np.array([labels.index(int(label)) for label in original_y],dtype=np.int64)
    verify(np.unique(encoded_y).tolist() == list(range(6)), 'labels encode bijectively to 0 through 5')
    verify(features.min() >= 0 and features.max() <= 255, 'training features inside documented byte range')

    # This reconstruction uses only the declared seed/rule, not stored indices.
    # One PCG64 generator, classes in the declared ascending vocabulary order.
    generator = np.random.default_rng(20114001)
    reconstructed = [[],[],[]]
    class_rows = []
    for label in labels:
        indices = np.flatnonzero(original_y == label)
        permuted = generator.permutation(indices)
        fit_n = math.floor(.70*len(indices))
        gate_n = math.floor(.15*len(indices))
        blocks = (permuted[:fit_n],permuted[fit_n:fit_n+gate_n],permuted[fit_n+gate_n:])
        for target, block in zip(reconstructed,blocks):
            target.extend(map(int,block))
        class_rows.append(dict(label=label,total=len(indices),fit=len(blocks[0]),gate=len(blocks[1]),outer_development=len(blocks[2])))
    reconstructed = [sorted(indices) for indices in reconstructed]
    verify(reconstructed == split['parts'], 'seeded per-class floor70/floor15/rest reconstruction exactly equals every saved index')
    sizes = [len(indices) for indices in reconstructed]
    verify(sizes == split['sizes'] == [3102,662,671], 'partition sizes exactly 3102/662/671')
    verify(sorted(sum(reconstructed,[])) == list(range(len(raw))), 'partitions cover every training row exactly once')
    verify(all(not(set(reconstructed[i]) & set(reconstructed[j])) for i in range(3) for j in range(i+1,3)), 'partitions pairwise disjoint by row index')
    counts = [[int(np.sum(original_y[indices] == label)) for label in labels] for indices in reconstructed]
    verify(counts == split['class_counts'], 'all saved partition class counts match independent reconstruction')

    fit_features = features[reconstructed[0]]
    mean = fit_features.mean(axis=0)
    population_sd = fit_features.std(axis=0,ddof=0)
    sd = population_sd.copy()
    sd[sd == 0] = 1.
    verify(np.array_equal(mean,np.array(split['mean'])), 'all 36 stored means exactly equal fit-only means')
    verify(np.array_equal(sd,np.array(split['std'])), 'all 36 stored SDs exactly equal fit-only population SDs with zero replacement')
    verify(np.isfinite(mean).all() and np.isfinite(sd).all() and np.all(sd > 0), 'preprocessing scale finite and positive')
    standardized = (features-mean)/sd
    verify(np.isfinite(standardized).all(), 'every standardized training/gate/development value finite')
    fit_z = standardized[reconstructed[0]]
    verify(np.max(np.abs(fit_z.mean(axis=0))) < 1e-12, 'standardized fit means zero within 1e-12')
    varying = population_sd != 0
    verify(np.max(np.abs(fit_z.std(axis=0,ddof=0)[varying]-1)) < 1e-12, 'standardized fit population SDs one within 1e-12')
    # Parameter counting uses shapes only; no network initialization or forward.
    parameter_counts = {str(h):36*h+h+h*6+6 for h in (4,5,8,12,16,24,32,48)}
    verify(all(count == 43*int(h)+6 for h,count in parameter_counts.items()), 'shape count agrees with P=43h+6')
    guard()
    verify(all(p.read_bytes() == contents[p] for p in paths), 'all four read-only inputs unchanged during audit')

    result = dict(status='passed',scope='independent training-only split and preprocessing audit',
        model_imports=0,model_initializations=0,model_training_calls=0,test_file_opens=0,
        seed=20114001,rng='numpy.random.default_rng / PCG64',numpy_version=np.__version__,
        script_sha256=sha(Path(__file__).read_bytes()),source_hashes=source_hashes,
        hash_chain_note='Snapshot directly seals split JSON. The split JSON seals raw training bytes through source_sha256; the manifest does not list raw training as a separate file.',
        labels=labels,encoded_labels=list(range(6)),training_shape=list(raw.shape),
        training_feature_min=float(features.min()),training_feature_max=float(features.max()),
        class_counts=class_rows,partition_sizes=sizes,partition_class_counts=counts,
        partitions=[dict(name=name,rows=len(indices),index_sha256=array_sha(np.array(indices,dtype=np.int64)),
            standardized_shape=list(standardized[indices].shape),standardized_sha256=array_sha(standardized[indices]),
            encoded_labels_sha256=array_sha(encoded_y[indices]),all_finite=bool(np.isfinite(standardized[indices]).all()))
            for name,indices in zip(('fit','gate','outer_development'),reconstructed)],
        preprocessing=dict(mean_exact_match=True,population_sd_exact_match=True,zero_sd_replacements=int(np.sum(population_sd == 0)),
            minimum_population_sd=float(population_sd.min()),maximum_population_sd=float(population_sd.max()),
            fit_standardized_max_abs_mean=float(np.max(np.abs(fit_z.mean(axis=0)))),
            fit_standardized_max_abs_sd_minus_one=float(np.max(np.abs(fit_z.std(axis=0,ddof=0)[varying]-1))),
            mean_sha256=array_sha(mean),sd_sha256=array_sha(sd)),
        parameter_formula='P=(36+6+1)*h+6=43*h+6',shape_only_parameter_counts=parameter_counts,
        rank_identity='For one-hot Y and row-normalized softmax P, R=P-Y obeys R*1_6=0. Thus 1_6^T R^T X=0 and rank(R^T X)<=5. This algebraic identity is not a claim of rank exactly five or a predictive result.',
        checks=checks,check_count=len(checks),seconds=time.perf_counter()-started,
        limitations=['Row-index disjointness does not establish spatial independence among neighboring 3x3 patches.',
            'No official-test content, row count, labels, predictions, or metrics were accessed.',
            'The audit verifies deterministic preprocessing and hash consistency; it does not establish new-scene generalization or predictive quality.',
            'No gate or outer-development values enter the reconstructed normalization fit, but their labels are used in the declared stratified split.',
            'Array byte hashes specify this NumPy float64 computation and native byte representation; numerical equivalence elsewhere need not imply the same bytes.'])
    (HERE/'SPLIT_AUDIT.json').write_text(json.dumps(result,indent=2,allow_nan=False))
    print(json.dumps({key:result[key] for key in ('status','check_count','partition_sizes','seconds')}))


if __name__ == '__main__':
    main()
