"""Audit public Pendigits provenance and format; no model or predictions are used."""
from pathlib import Path
from datetime import datetime, timezone
from zipfile import ZipFile
import hashlib
import json
import subprocess
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    exclude = ['-g', '!.venv/**', '-g', '!**/.git/**',
               '-g', '!experiment_line_20261011/round2/**',
               '-g', '!theory_line_20261011/round2/**']
    term = r'pendigits|pen[- ]based recognition|pen[- ]based.*digit|letter[-_ ]recognition'
    cmd = ['rg', '-n', '-i', '--hidden', *exclude, term, '.']
    search = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True)
    paths_cmd = ['rg', '--files', '--hidden', *exclude]
    paths = subprocess.run(paths_cmd, cwd=ROOT, text=True, capture_output=True)
    matching_paths = [p for p in paths.stdout.splitlines()
                      if any(x in p.lower() for x in ['pendig', 'letter'])]
    archive_names = {}
    archive_errors = {}
    for rel in paths.stdout.splitlines():
        path = ROOT / rel
        if path.suffix.lower() == '.zip':
            try:
                with ZipFile(path) as z:
                    archive_names[rel] = [p for p in z.namelist()
                                          if any(x in p.lower() for x in ['pendig', 'letter'])]
            except Exception as exc:
                archive_errors[rel] = str(exc)
    search_record = {
        'utc_created': datetime.now(timezone.utc).isoformat(),
        'project': str(ROOT), 'text_search_command_argv': cmd,
        'text_search_exit_code': search.returncode,
        'text_search_stdout': search.stdout, 'text_search_stderr': search.stderr,
        'path_search_command_argv': paths_cmd,
        'path_search_exit_code': paths.returncode,
        'path_search_stderr': paths.stderr,
        'path_search_file_count': len(paths.stdout.splitlines()),
        'matching_dataset_paths': matching_paths,
        'archive_members_checked': archive_names,
        'archive_errors': archive_errors,
        'limitations': 'Excludes new round2 directories; scans ordinary text and archive member names, not anonymous binary arrays or unrecorded external use.'
    }
    (HERE / 'PRIOR_USE_SEARCH.json').write_text(json.dumps(search_record, indent=2) + '\n')
    train = np.loadtxt(HERE / 'pendigits.tra', delimiter=',', dtype=np.float64)
    test = np.loadtxt(HERE / 'pendigits.tes', delimiter=',', dtype=np.float64)
    report = {}
    for name, data, expected in [('train', train, 7494), ('test', test, 3498)]:
        assert data.shape == (expected, 17), (name, data.shape)
        assert np.isfinite(data).all() and (data == np.floor(data)).all()
        assert data[:, :16].min() >= 0 and data[:, :16].max() <= 100
        labels, counts = np.unique(data[:, -1], return_counts=True)
        assert np.array_equal(labels, np.arange(10))
        report[name] = {
            'shape_including_target': list(data.shape),
            'features': 16, 'labels': labels.astype(int).tolist(),
            'class_counts': counts.tolist(),
            'all_finite': bool(np.isfinite(data).all()),
            'all_values_integer': bool((data == np.floor(data)).all()),
            'feature_minima': data[:, :16].min(axis=0).astype(int).tolist(),
            'feature_maxima': data[:, :16].max(axis=0).astype(int).tolist(),
            'distinct_feature_rows': len(set(map(tuple, data[:, :16]))),
            'distinct_feature_and_label_rows': len(set(map(tuple, data))),
            'audit_float64_bytes': data.nbytes
        }
    report['cross_split_unique_exact_feature_overlap'] = len(
        set(map(tuple, train[:, :16])) & set(map(tuple, test[:, :16])))
    report['cross_split_unique_exact_feature_and_label_overlap'] = len(
        set(map(tuple, train)) & set(map(tuple, test)))
    report['predictive_evaluation'] = 'None: no model loaded, trained, or used for predictions.'
    report['test_access'] = 'Only shape, finite/integer status, feature ranges, labels/counts, and exact row overlap.'
    report['archive_url'] = 'https://archive.ics.uci.edu/static/public/81/pen%2Bbased%2Brecognition%2Bof%2Bhandwritten%2Bdigits.zip'
    report['retrieval_note'] = 'Default sandbox curl failed DNS. Authorized require_escalated curl succeeded on 2026-10-11.'
    with ZipFile(HERE / 'pendigits.zip') as z:
        report['archive_members'] = [dict(name=i.filename, size=i.file_size) for i in z.infolist()]
    report['sha256'] = {n: sha256(HERE / n)
                        for n in ['SELECTION.md', 'pendigits.zip', 'pendigits.names',
                                  'pendigits.tra', 'pendigits.tes', 'audit_data.py',
                                  'PRIOR_USE_SEARCH.json']}
    (HERE / 'FORMAT_AUDIT.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'train': report['train'], 'test': report['test'],
                      'overlap': report['cross_split_unique_exact_feature_overlap'],
                      'search_exit': search.returncode,
                      'matching_paths': matching_paths,
                      'archives_scanned': len(archive_names),
                      'archive_errors': archive_errors,
                      'sha256': report['sha256']}, indent=2))


if __name__ == '__main__':
    main()
