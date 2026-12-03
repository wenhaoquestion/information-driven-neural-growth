"""Prospective strict per-fit normalized export and bounded readback.

An export is incomplete real development evidence. Hash consistency does not
establish numerical or process acceptance. Its separate independent acceptance
receipt is required for a dependent scratch fit. No full-cohort validator is
replaced, disabled or called with forged missing fits by this module.
"""
from pathlib import Path
import hashlib
import json
import math
import os
import stat
import struct

from real_data import read_exact, parse, need, sha, ARRAY_SHA, INDEX_SHA

SCHEMA = 'E14-partial-export-v1'
DOMAIN = b'R04-E04-TYPED-ARRAY-v2\0'
MAX_EXPORT_BYTES = 32 * 1024**2
MAX_MANIFEST_BYTES = 4 * 1024**2
MAX_ARRAY_BYTES = 2 * 1024**2
MAX_FILES = 12000
DTYPES = {'<f8':8, '<i8':8, '|b1':1}


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False,
                      allow_nan=False).encode('utf8')


def header(ref):
    need(type(ref) is dict and set(ref) == {'id','dtype','shape','nbytes'}, 'typed member schema')
    need(ref['dtype'] in DTYPES and type(ref['shape']) is list and len(ref['shape']) <= 3,
         'typed member dtype/rank')
    size = DTYPES[ref['dtype']]
    for dim in ref['shape']:
        need(type(dim) is int and 0 <= dim <= 3102, 'typed member dimension')
        size *= dim
    need(type(ref['nbytes']) is int and 0 <= size == ref['nbytes'] <= MAX_ARRAY_BYTES,
         'typed member byte bound')
    need(type(ref['id']) is str and len(ref['id']) == 64 and
         all(c in '0123456789abcdef' for c in ref['id']), 'typed member digest')
    return dict(dtype=ref['dtype'], shape=ref['shape'], nbytes=ref['nbytes'], order='C')


def typed_sha(h, raw):
    encoded = canonical(h)
    digest = hashlib.sha256(DOMAIN + struct.pack('>Q', len(encoded)) + encoded)
    digest.update(raw)
    return digest.hexdigest()


def walk_refs(value):
    """Bounded normalized tree walk; unknown dicts are metadata, not inferred arrays."""
    refs = {}; nodes = 0
    def visit(node, depth):
        nonlocal nodes
        nodes += 1
        need(nodes <= 200000 and depth <= 32, 'normalized tree quota')
        if type(node) is dict:
            need(len(node) <= 12000 and all(type(k) is str and len(k.encode()) <= 4096 for k in node),
                 'normalized dictionary quota')
            if set(node) == {'id','dtype','shape','nbytes'}:
                header(node)
                need(node['id'] not in refs or refs[node['id']] == node, 'inconsistent duplicate member')
                refs[node['id']] = node
            else:
                for v in node.values(): visit(v, depth + 1)
        elif type(node) is list:
            need(len(node) <= 12000, 'normalized list quota')
            for v in node: visit(v, depth + 1)
        elif type(node) is str:
            need(len(node.encode()) <= 16384, 'normalized string quota')
        elif type(node) is float:
            need(math.isfinite(node), 'nonfinite normalized scalar')
        else:
            need(node is None or type(node) in (int, bool), 'unsupported normalized value')
    visit(value, 0)
    need(len(refs) < MAX_FILES, 'normalized member count')
    return refs


def build_export(bridge_result, raw, data, *, bindings, put_bytes):
    """Write through an already admitted exclusive pre-write-budgeted callback.

    put_bytes(relative, bytes) must reserve complete temporary/final bytes and
    fsync the file and parent. This function is not an independent writer grant.
    The callback must additionally enforce the surrounding attempt quota.
    """
    need(bridge_result['schema'] == 'E14-real-partial-fit-v1' and
         bridge_result['scientific_acceptance'] is False and bridge_result['complete_main_cohort'] is False,
         'one-fit bridge schema/scope')
    fit = bridge_result['fit']
    need(fit['seed'] == 20114300 and fit['arm'] in ('screened','candidate','scratch'), 'unadmitted fit')
    # Retain references to the immutable journal rather than duplicating its
    # much larger all-minibatch observations into the normalized projection.
    content = dict(fit=fit, terminal=bridge_result['terminal'], data=bridge_result['data'],
        actual_total=bridge_result['actual_total'], counts=bridge_result['counts'], relation_audit=bridge_result['relation_audit'],
        metric_provenance=bridge_result['metric_provenance'], journal_inventory=bridge_result['file_inventory'],
        bindings=bindings)
    files = {}; written = 0
    def put(ref, payload):
        nonlocal written
        h = header(ref)
        need(type(payload) is bytes and len(payload) == ref['nbytes'] and typed_sha(h,payload) == ref['id'],
             'export typed bytes differ')
        rel = 'arrays/' + ref['id'] + '.bin'
        if rel in files:
            return
        need(written + len(payload) <= MAX_EXPORT_BYTES - MAX_MANIFEST_BYTES and len(files) < MAX_FILES - 1,
             'export data quota')
        put_bytes(rel, payload)
        files[rel] = dict(sha256=sha(payload), bytes=len(payload))
        written += len(payload)
    for ref in walk_refs(content).values():
        put(ref, raw.read(ref))
    partitions = {}
    arrays = data.arrays()
    for j, name in enumerate(('fit','gate','development')):
        row = {}
        for label, array in (('x',arrays[2*j]),('y',arrays[2*j+1]),('indices',data.indices[j])):
            payload = array.tobytes(order='C')
            h = dict(dtype=array.dtype.str, shape=list(array.shape), order='C', nbytes=len(payload))
            ref = {k:v for k,v in h.items() if k != 'order'} | {'id':typed_sha(h,payload)}
            put(ref,payload); row[label] = ref
        partitions[name] = row
    manifest = dict(schema=SCHEMA, scope='incomplete_real_development_cohort',
        complete_main_cohort=False, utilities_complete=False, scientific_acceptance=False,
        public_scientific_validator_called=False, data_partitions=partitions,
        content=content, files=files)
    payload = canonical(manifest)
    need(len(payload) <= MAX_MANIFEST_BYTES and written + len(payload) <= MAX_EXPORT_BYTES, 'export manifest quota')
    put_bytes('MANIFEST.json', payload)
    return dict(manifest_sha256=sha(payload), bytes=written+len(payload), files=len(files)+1,
                complete_main_cohort=False, scientific_acceptance=False)


class PartialExport:
    def __init__(self, root, expected_manifest_sha256):
        self.root = Path(root).absolute()
        need(str(self.root) == str(self.root.resolve()), 'export root symlink/noncanonical')
        payload = read_exact(self.root/'MANIFEST.json',MAX_MANIFEST_BYTES,expected_manifest_sha256)
        self.manifest_sha256 = sha(payload)
        m = parse(payload)
        need(canonical(m) == payload and set(m) == {'schema','scope','complete_main_cohort','utilities_complete',
            'scientific_acceptance','public_scientific_validator_called','data_partitions','content','files'},
            'export manifest canonical/schema')
        need(m['schema']==SCHEMA and m['scope']=='incomplete_real_development_cohort' and
             all(m[k] is False for k in ('complete_main_cohort','utilities_complete','scientific_acceptance',
                                        'public_scientific_validator_called')), 'export promotion or wrong scope')
        need(type(m['files']) is dict and len(m['files']) < MAX_FILES, 'export file inventory quota')
        actual = set(); directories = set()
        for parent, dirs, names in os.walk(self.root,followlinks=False):
            for name in dirs + names:
                path = Path(parent)/name
                mode = path.lstat().st_mode
                need(not stat.S_ISLNK(mode) and (stat.S_ISDIR(mode) or stat.S_ISREG(mode)), 'export special/symlink')
            actual.update(str((Path(parent)/name).relative_to(self.root)) for name in names)
            directories.update(str((Path(parent)/name).relative_to(self.root)) for name in dirs)
            need(len(actual) <= MAX_FILES and len(directories) <= 1, 'export census quota')
        need(actual == set(m['files']) | {'MANIFEST.json'} and directories == {'arrays'}, 'export orphan/missing file')
        refs = walk_refs([m['content'],m['data_partitions']])
        need(set(m['files']) == {'arrays/'+key+'.bin' for key in refs}, 'unreferenced/absent exported array')
        self._bytes = {}; total = len(payload)
        for identifier, ref in refs.items():
            relative = 'arrays/'+identifier+'.bin'; row=m['files'][relative]
            need(type(row) is dict and set(row)=={'bytes','sha256'} and type(row['bytes']) is int and
                 row['bytes']==ref['nbytes'], 'export file envelope')
            total += row['bytes'];need(total<=MAX_EXPORT_BYTES,'export total byte quota')
            raw=read_exact(self.root/relative,MAX_ARRAY_BYTES,row['sha256'])
            need(len(raw)==row['bytes'] and typed_sha(header(ref),raw)==identifier,'export typed hash differs')
            self._bytes[identifier]=raw
        self.manifest=m;self.total_bytes=total;self._refs=refs
        self._validate_partitions()
        self._validate_projection()

    def read(self, ref):
        header(ref)
        need(ref['id'] in self._bytes and self._refs[ref['id']]==ref and
             len(self._bytes[ref['id']])==ref['nbytes'], 'unknown/different exported member')
        return self._bytes[ref['id']]

    def array(self, ref):
        import numpy as np
        a=np.frombuffer(self.read(ref),dtype=ref['dtype']).reshape(ref['shape'])
        need(bool(np.isfinite(a).all()),'nonfinite exported member')
        return a

    def _validate_partitions(self):
        partitions=self.manifest['data_partitions']
        need(type(partitions) is dict and set(partitions)=={'fit','gate','development'},'partition schema')
        for j,(name,n) in enumerate((('fit',3102),('gate',662),('development',671))):
            row=partitions[name];need(set(row)=={'x','y','indices'},'partition fields')
            for key,shape,dtype,digest in (('x',[n,36],'<f8',ARRAY_SHA[2*j]),
                ('y',[n],'<i8',ARRAY_SHA[2*j+1]),('indices',[n],'<i8',INDEX_SHA[j])):
                ref=row[key]
                need(ref['dtype']==dtype and ref['shape']==shape and sha(self.read(ref))==digest,
                     'actual exported data/native-row provenance differs')

    def _validate_projection(self):
        content=self.manifest['content']
        need(type(content) is dict and set(content)=={'fit','terminal','data','actual_total','counts',
             'relation_audit','metric_provenance','journal_inventory','bindings'},'normalized projection schema')
        fit=content['fit'];terminal=content['terminal']
        need(type(fit) is dict and set(fit)=={'arm','seed','initial_state','terminal_state','terminal_epoch',
             'checkpoints','selected_epoch','selected_state','development','events','calls','streams'},
             'normalized fit schema')
        need(fit['seed']==20114300 and fit['arm'] in ('screened','candidate','scratch') and
             fit['terminal_epoch']==120 and fit['selected_epoch'] in range(0,121,5),'normalized fit identity/horizon')
        need(type(fit['checkpoints']) is list and len(fit['checkpoints'])==25 and
             [row['epoch'] for row in fit['checkpoints']]==list(range(0,121,5)), 'all checkpoint epochs required')
        need(type(fit['streams']) is list and len(fit['streams'])==120 and
             sorted(row['epoch'] for row in fit['streams'])==list(range(120)), 'all absolute epoch streams required')
        need(terminal['status']=='complete_failure_free' and terminal['arm']==fit['arm'] and
             terminal['seed']==fit['seed'] and terminal['data']==content['data'] and
             terminal['selected_epoch']==fit['selected_epoch'] and terminal['selected_state']==fit['selected_state'] and
             terminal['work']==content['actual_total'], 'normalized terminal facts differ')
        selected=[row for row in fit['checkpoints'] if row['epoch']==fit['selected_epoch']]
        need(len(selected)==1 and selected[0]['state']==fit['selected_state'], 'selected checkpoint state differs')
        need(type(content['actual_total']) is int and content['actual_total']>=0 and
             type(content['relation_audit']) is dict and set(content['relation_audit'])=={'epochs','metrics','ranks','proposals'},
             'cost/audit projection schema')
        need(type(content['journal_inventory']) is dict and content['journal_inventory'] and
             type(content['bindings']) is dict and content['bindings'], 'missing actual journal/outside bindings')
        # Semantic truth is deliberately not inferred from these JSON assertions.
        # It requires the original journal/operation audit and independent outer
        # acceptance bound to this exact manifest.
