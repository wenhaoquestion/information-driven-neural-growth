"""Read-only, bounded v2 Journal parser. Source-only E07; never a grant.

Callers supply a separately frozen exact file inventory and expected identity.
Hashes prove byte consistency only. External process supervision and numerical
operation fidelity are not established by this parser. No Journal/NumPy import.
"""
import codec_bounds
from pathlib import Path
import hashlib
import json
import math
import os
import stat
import struct


class Rejected(ValueError):
    """No partial accepted result is returned on malformed/incomplete input."""


def need(ok, why):
    if not ok:
        raise Rejected(why)


def keys(x, names):
    need(type(x) is dict and set(x) == set(names), 'unexpected fields/container')


def integer(x, lo=0, hi=2**63-1):
    need(type(x) is int and lo <= x <= hi, 'integer outside bounds')
    return x


def sha(raw):
    codec_bounds.take('array_hash')
    return hashlib.sha256(raw).hexdigest()


def hex64(x):
    need(type(x) is str and len(x) == 64 and all(c in '0123456789abcdef' for c in x), 'invalid digest')
    return x


def canonical(x):
    codec_bounds.take('codec')
    try:
        return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode()
    except (TypeError, ValueError, UnicodeError, RecursionError) as e:
        raise Rejected('noncanonical value') from e


def journal_canonical(x):
    # durability._json uses default ensure_ascii=True; Pool uses UTF-8.
    codec_bounds.take('codec')
    try: return json.dumps(x,sort_keys=True,separators=(',', ':'),allow_nan=False).encode('utf-8')
    except (TypeError,ValueError,UnicodeError,RecursionError) as e: raise Rejected('invalid Journal JSON') from e

def equal(a, b):
    need(canonical(a) == canonical(b), 'bound values differ')


def parse(raw, canonical_required=False):
    codec_bounds.take('codec')
    def pairs(items):
        result = {}
        for k, v in items:
            need(k not in result, 'duplicate JSON key')
            result[k] = v
        return result
    def constant(_):
        raise Rejected('nonfinite JSON token')
    try:
        value = json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)
        if canonical_required:
            need(canonical(value) == raw, 'noncanonical durable JSON')
        return value
    except (ValueError, UnicodeError, RecursionError, TypeError) as e:
        raise Rejected('invalid JSON') from e


class FrozenFiles:
    """Immutable in-memory view, verified against caller-supplied exact census.

    Persistent storage limit is distinct from process RSS. Reads retain up to
    max_bytes plus bounded JSON/decoded metadata; supervisor must cap actual RSS.
    """
    def __init__(self, root, inventory, *, max_bytes=32*1024**2, max_files=50000, allowed_empty_dirs=()):
        integer(max_bytes, 1); integer(max_files, 1)
        need(type(inventory) is dict and 0 < len(inventory) <= max_files, 'invalid sealed inventory')
        self.root = Path(root).absolute()
        need(str(self.root) == str(self.root.resolve()), 'symlink/noncanonical root')
        self.raw = {}; self.total_bytes = 0; self.inventory = inventory.copy()
        actual = set(); actual_dirs = set()
        for directory, dirs, files in os.walk(self.root, followlinks=False):
            for name in dirs + files:
                p = Path(directory) / name
                mode = p.lstat().st_mode
                need(not stat.S_ISLNK(mode), 'symlink')
                need(stat.S_ISREG(mode) or stat.S_ISDIR(mode), 'special file')
            actual.update(str((Path(directory) / n).relative_to(self.root)) for n in files)
            actual_dirs.update(str((Path(directory) / n).relative_to(self.root)) for n in dirs)
        need(actual == set(inventory), 'file census mismatch/orphan/missing')
        expected_dirs = {str(parent) for name in actual for parent in Path(name).parents if str(parent) != '.'}
        need(actual_dirs == expected_dirs | set(allowed_empty_dirs), 'empty/orphan directory')
        for rel in sorted(actual):
            need(type(rel) is str and rel and not Path(rel).is_absolute() and '..' not in Path(rel).parts, 'invalid relative path')
            p = self.root / rel; expected = hex64(inventory[rel]); s = p.lstat()
            need(s.st_nlink == 1 and stat.S_ISREG(s.st_mode), 'hardlink/nonregular file')
            self.total_bytes += s.st_size
            need(self.total_bytes <= max_bytes, 'sealed artifact byte bound exceeded')
            fd = os.open(p, os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0))
            with os.fdopen(fd, 'rb') as f:
                before = os.fstat(f.fileno()); raw = f.read(s.st_size + 1); after = os.fstat(f.fileno())
            need((before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) ==
                 (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns) ==
                 (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns), 'concurrent mutation')
            need(len(raw) == s.st_size and sha(raw) == expected, 'file hash/size mismatch')
            self.raw[rel] = raw
        # This view is sealed bytes, not an assertion that a live writer has exited.
        self.used = set()

    def get(self, path, bound=8*1024**2):
        need(path in self.raw and len(self.raw[path]) <= bound, 'missing/excessive member: ' + path)
        self.used.add(path)
        return self.raw[path]

    def json(self, path, bound=512*1024):
        return parse(self.get(path, bound))

    def consume(self):
        need(self.used == set(self.raw), 'unused durable file/orphan')


LIMIT_KEYS = ('max_objects max_array_bytes max_blob_bytes max_admission_bytes max_record_bytes max_tree_bytes max_metadata_bytes max_members max_nodes max_depth max_key_utf8_bytes max_string_utf8_bytes max_path_bytes max_dtype_bytes max_ndim max_dim max_guard_references max_int_bits').split()
DTYPES = {'<f8': 8, '<i8': 8, '|b1': 1}
DOMAIN = b'R04-E04-TYPED-ARRAY-v2\0'


class Pool:
    """E07 scientific subset of real v2 typed format; unsupported dtypes reject."""
    def __init__(self, files, limits):
        keys(limits, LIMIT_KEYS)
        for value in limits.values(): integer(value)
        self.limits = limits; self.entries = {}; self.seen = set(); self.ref_slots = 0
        fmt_raw = files.get('objects/FORMAT.json', limits['max_record_bytes'])
        equal(parse(fmt_raw, True), {'version': 2, 'directory': str(files.root / 'objects'),
              'limits': limits, 'domain': 'R04-E04-TYPED-ARRAY-v2-NUL'})
        self.pack = files.get('objects/objects.pack', limits['max_blob_bytes'])
        log = files.get('objects/admissions.jsonl', limits['max_admission_bytes'])
        chain = sha(fmt_raw); offset = 0; pending = None
        for line in log.splitlines(keepends=True):
            need(line.endswith(b'\n') and len(line) <= limits['max_record_bytes'], 'torn admission')
            r = parse(line[:-1], True)
            if pending is None:
                keys(r, ('version','event','seq','id','offset','header','previous_record_sha256'))
                equal([r['version'],r['event'],r['seq'],r['offset'],r['previous_record_sha256']],
                      [2,'open',len(self.entries)+1,offset,chain])
                integer(r['version']); integer(r['seq']); integer(r['offset'])
                identifier = hex64(r['id']); h = r['header']; self.header(h)
                need(identifier not in self.entries and len(self.entries) < limits['max_objects'], 'duplicate/excessive object')
                end = offset + h['nbytes']; need(end <= len(self.pack), 'dangling span')
                header = canonical(h)
                digest = hashlib.sha256(DOMAIN + struct.pack('>Q', len(header)) + header)
                digest.update(memoryview(self.pack)[offset:end])
                need(digest.hexdigest() == identifier, 'typed array hash mismatch')
                pending = (identifier, h, offset, r['seq'])
            else:
                keys(r, ('version','event','seq','id','open_record_sha256','previous_record_sha256'))
                identifier,h,start,seq = pending
                equal(r, dict(version=2,event='close',seq=seq,id=identifier,open_record_sha256=chain,previous_record_sha256=chain))
                self.entries[identifier] = (h,start)
                offset += h['nbytes']; pending = None
            chain = sha(line)
        need(pending is None and offset == len(self.pack), 'open object or unindexed tail')

    def header(self, h):
        keys(h, ('dtype','shape','order','nbytes'))
        need(h['dtype'] in DTYPES and h['order'] == 'C', 'unsupported scientific dtype/order')
        need(type(h['shape']) is list and len(h['shape']) <= self.limits['max_ndim'], 'rank')
        elements = 1
        for dim in h['shape']: elements *= integer(dim, 0, self.limits['max_dim'])
        integer(h['nbytes'], 0, self.limits['max_array_bytes'])
        need(elements * DTYPES[h['dtype']] == h['nbytes'], 'shape byte count')

    def ref(self, ref):
        keys(ref, ('id','dtype','shape','nbytes')); identifier = hex64(ref['id'])
        need(identifier in self.entries, 'dangling reference')
        equal({k:v for k,v in ref.items() if k != 'id'} | {'order':'C'}, self.entries[identifier][0])
        self.seen.add(identifier); self.ref_slots += 1
        need(self.ref_slots <= self.limits['max_guard_references'], 'whole-journal ref slots')
        return dict(ref)

    def read_member(self, identifier):
        codec_bounds.take('member_read')
        need(identifier in self.entries, 'unknown member')
        h, start = self.entries[identifier]
        return self.pack[start:start+h['nbytes']]

    def decode(self, envelope):
        keys(envelope, ('version','tree')); integer(envelope['version']); need(envelope['version'] == 2,'snapshot version')
        need(len(canonical(envelope)) <= min(self.limits['max_tree_bytes'], self.limits['max_metadata_bytes']), 'snapshot bytes')
        nodes = 0; members = 0
        def walk(node, depth):
            nonlocal nodes, members
            nodes += 1
            need(nodes <= self.limits['max_nodes'] and depth <= self.limits['max_depth'], 'snapshot tree bound')
            need(type(node) is dict and type(node.get('t')) is str, 'tagged node')
            kind = node['t']
            if kind in ('array','scalar'):
                keys(node,('t','ref')); members += 1
                need(members <= self.limits['max_members'], 'snapshot members')
                ref = self.ref(node['ref'])
                # rank_cached tolerance is an actual NumPy float64 scalar.
                # Preserve its object-pool reference in seen, decode exactly.
                if kind == 'scalar':
                    need(ref['dtype'] == '<f8' and ref['shape'] == [] and ref['nbytes'] == 8, 'unsupported scalar tag')
                    value = struct.unpack('<d', self.read_member(ref['id']))[0]
                    need(math.isfinite(value), 'nonfinite scalar')
                    return value
                return ref
            keys(node, ('t','v')); v = node['v']
            if kind == 'atom':
                need(v is None or type(v) in (str,int,float,bool), 'atom')
                if type(v) is float: need(math.isfinite(v),'nonfinite atom')
                if type(v) is int: need(v.bit_length() <= self.limits['max_int_bits'],'integer bits')
                if type(v) is str: need(len(v.encode()) <= self.limits['max_string_utf8_bytes'],'string bytes')
                return v
            need(kind in ('dict','tuple','list') and type(v) is list, 'unsupported tag/container')
            if kind == 'dict':
                out = {}; prior = None
                for pair in v:
                    need(type(pair) is list and len(pair) == 2 and type(pair[0]) is str, 'dict entry')
                    k = pair[0]; need(len(k.encode()) <= self.limits['max_key_utf8_bytes'] and (prior is None or k > prior),'dict ordering/key')
                    prior = k; out[k] = walk(pair[1], depth+1)
                return out
            return [walk(x,depth+1) for x in v]
        return walk(envelope['tree'], 0)

    def finish(self):
        need(self.seen == set(self.entries), 'orphan typed object')


def dirname(seq, name):
    need(type(name) is str and name, 'call/stage name')
    return '%08d_%s' % (seq, sha(name.encode())[:16])


def counters(x, delta=False):
    need(type(x) is dict, 'I/O counters container')
    for k, v in x.items():
        need(type(k) is str and type(v) in (int,float) and math.isfinite(v) and (delta or v >= 0), 'I/O counter type/bound')


def parse_journal(root, inventory, expected_identity, *, max_bytes=32*1024**2):
    """Return only consistent sealed records. Never create authority or receipts.

    Any failure raises Rejected with no accepted prefix. Separate prior-attempt
    records are mandatory at cohort assembly and are never subtracted from cost.
    """
    try:
        return _parse_journal(root, inventory, expected_identity, max_bytes)
    except (KeyError, TypeError, ValueError, IndexError, OverflowError, OSError, RecursionError, struct.error) as e:
        if isinstance(e, Rejected): raise
        raise Rejected('malformed/inaccessible durable journal: ' + type(e).__name__) from e


def _parse_journal(root, inventory, expected_identity, max_bytes):
    files = FrozenFiles(root, inventory, max_bytes=max_bytes)
    cohort = files.json('cohort.json'); keys(cohort, ('identity','created_epoch','deadline_epoch'))
    identity = cohort['identity']
    keys(identity, ('schema','root','sources','config','cap','storage_limit','deadline_seconds','control_dir','metadata_limit','index_limit','max_calls','max_stages','snapshot_limits'))
    equal(identity, expected_identity); need(identity['schema'] == 2 and type(identity['schema']) is int, 'schema')
    need(identity['root'] == str(files.root), 'root identity')
    for k in ('cap','storage_limit','metadata_limit','index_limit','max_calls','max_stages'):
        integer(identity[k], 1)
    need(type(identity['deadline_seconds']) in (int,float) and math.isfinite(identity['deadline_seconds']) and identity['deadline_seconds']>0,'deadline value')
    need(type(cohort['created_epoch']) in (int,float) and type(cohort['deadline_epoch']) in (int,float), 'deadline types')
    need(math.isfinite(cohort['created_epoch']) and cohort['deadline_epoch'] == cohort['created_epoch']+identity['deadline_seconds'], 'deadline identity')
    need(files.total_bytes <= identity['storage_limit'], 'declared storage limit')
    need(type(identity['sources']) is dict and identity['sources'], 'sources')
    for name, digest in identity['sources'].items():
        need(type(name) is str and Path(name).is_absolute(), 'source absolute path'); hex64(digest)
    need(type(identity['config']) is dict, 'config')
    cohort_hash = sha(files.raw['cohort.json'])
    plan = files.json('plan.json'); keys(plan,('cohort_sha256','plan'))
    need(plan['cohort_sha256'] == cohort_hash and type(plan['plan']) is dict,'plan binding')
    plan_hash = sha(files.raw['plan.json'])
    pool = Pool(files, identity['snapshot_limits'])
    if '.journal.lock' in files.raw: need(files.get('.journal.lock') == b'', 'nonempty lock')
    registry = files.json('registry.json', identity['index_limit']); keys(registry,('schema','entries'))
    need(type(registry['schema']) is int and registry['schema'] == 2 and type(registry['entries']) is list, 'registry')
    need(len(registry['entries']) <= identity['max_calls'], 'call count')
    calls = []; seen = set(); total = 0; previous = cohort_hash
    cumulative = [0]
    for seq, entry in enumerate(registry['entries'], 1):
        keys(entry,('sequence','name','core_sha256')); integer(entry['sequence'])
        need(entry['sequence'] == seq and type(entry['name']) is str and entry['name'] not in seen, 'duplicate/reordered call')
        name = entry['name']; seen.add(name); stem = 'calls/'+dirname(seq,name)+'/'
        intent = files.json(stem+'intent.json'); keys(intent,('core','core_sha256','phase','completed_lower_bound','receipt_sha256'))
        need(intent['phase'] == 'closed','incomplete call')
        core = intent['core']; keys(core,('schema','sequence','name','request','stage','request_sha256','reserved','committed_before','cohort_sha256','plan_sha256','sources_sha256','config_sha256','previous_closed_intent_sha256','before'))
        equal(entry,dict(sequence=seq,name=name,core_sha256=sha(journal_canonical(core))))
        equal([core['schema'],core['sequence'],core['name'],intent['core_sha256'],core['previous_closed_intent_sha256']], [2,seq,name,entry['core_sha256'],previous])
        integer(core['schema']); integer(core['sequence'])
        need(type(core['request']) is dict and type(core['stage']) is str, 'request/stage')
        equal([core['cohort_sha256'],core['plan_sha256'],core['sources_sha256'],core['config_sha256'],core['request_sha256']],
              [cohort_hash,plan_hash,sha(journal_canonical(identity['sources'])),sha(journal_canonical(identity['config'])),sha(journal_canonical(core['request']))])
        reserved = integer(core['reserved']); need(integer(core['committed_before']) == total and total+reserved <= identity['cap'],'reservation/accounting')
        before_raw = files.get(stem+'before.json', identity['metadata_limit']); equal(core['before'],{'json':sha(before_raw)})
        before = pool.decode(parse(before_raw))
        receipt_raw = files.get(stem+'receipt.json', identity['metadata_limit']); r = parse(receipt_raw)
        keys(r,('schema','core_sha256','name','sequence','actual_charge','completed_before','completed_after','output','io_call_delta_through_before_receipt','io_observed_through_before_receipt','io_scope'))
        equal([r['schema'],r['core_sha256'],r['name'],r['sequence'],intent['receipt_sha256']], [2,entry['core_sha256'],name,seq,sha(receipt_raw)])
        integer(r['schema']); integer(r['sequence'])
        actual = integer(r['actual_charge']); need(integer(intent['completed_lower_bound']) <= actual <= reserved,'charge bounds')
        need(integer(r['completed_before']) == total and integer(r['completed_after']) == total+actual,'receipt totals')
        counters(r['io_call_delta_through_before_receipt'], delta=True); counters(r['io_observed_through_before_receipt'])
        equal(r['io_scope'],'cumulative this process; excludes this receipt and subsequent close/fsync/validation; not numerical proxy work')
        output_raw = files.get(stem+'output.json',identity['metadata_limit']); equal(r['output'],{'json':sha(output_raw)})
        output = pool.decode(parse(output_raw)); keys(output,('state','value'))
        calls.append(dict(name=name,core=core,receipt=r,before=before,output=output,receipt_sha256=sha(receipt_raw)))
        total += actual; cumulative.append(total); previous = sha(files.raw[stem+'intent.json'])
    stage_reg = files.json('stage_registry.json', identity['index_limit']); keys(stage_reg,('schema','entries'))
    need(type(stage_reg['schema']) is int and stage_reg['schema']==2 and type(stage_reg['entries']) is list,'stage registry')
    need(len(stage_reg['entries']) <= identity['max_stages'],'stage count')
    stages = []; stage_seen = set(); consumed = 0; previous_stage = cohort_hash
    for seq, entry in enumerate(stage_reg['entries'],1):
        keys(entry,('sequence','name','core_sha256')); integer(entry['sequence'])
        need(entry['sequence']==seq and type(entry['name']) is str and entry['name'] not in stage_seen,'stage duplicate/reorder')
        name=entry['name']; stage_seen.add(name); stem='stages/'+dirname(seq,name)+'/'
        intent=files.json(stem+'intent.json'); keys(intent,('core','core_sha256','phase','receipt_sha256'))
        need(intent['phase']=='closed','incomplete stage'); core=intent['core']
        keys(core,('schema','sequence','name','request','request_sha256','cohort_sha256','plan_sha256','sources_sha256','config_sha256','committed_before','first_call_sequence','previous_closed_stage_sha256'))
        equal(entry,dict(sequence=seq,name=name,core_sha256=sha(journal_canonical(core))))
        equal([core['schema'],core['sequence'],core['name'],intent['core_sha256'],core['previous_closed_stage_sha256']], [2,seq,name,entry['core_sha256'],previous_stage])
        need(type(core['request']) is dict,'stage request'); integer(core['schema']); integer(core['sequence'])
        equal([core['cohort_sha256'],core['plan_sha256'],core['sources_sha256'],core['config_sha256'],core['request_sha256']], [cohort_hash,plan_hash,sha(journal_canonical(identity['sources'])),sha(journal_canonical(identity['config'])),sha(journal_canonical(core['request']))])
        need(integer(core['first_call_sequence'],1)==consumed+1 and integer(core['committed_before'])==cumulative[consumed],'stage prefix')
        raw=files.get(stem+'receipt.json',identity['metadata_limit']); r=parse(raw)
        keys(r,('schema','name','core_sha256','terminal_call','terminal_receipt_sha256','call_names','actual_charge','completed_before','completed_after'))
        need(type(r['call_names']) is list and r['call_names'],'empty stage')
        group=calls[consumed:consumed+len(r['call_names'])]
        need(len(group)==len(r['call_names']) and all(c['core']['stage']==name and c['name'].startswith(name+'/') for c in group),'stage ownership/contiguity')
        equal(r,dict(schema=2,name=name,core_sha256=entry['core_sha256'],terminal_call=group[-1]['name'],terminal_receipt_sha256=group[-1]['receipt_sha256'],call_names=[c['name'] for c in group],actual_charge=sum(c['receipt']['actual_charge'] for c in group),completed_before=cumulative[consumed],completed_after=cumulative[consumed+len(group)]))
        need(intent['receipt_sha256']==sha(raw),'stage receipt hash')
        stages.append(dict(name=name,request=core['request'],calls=group,receipt=r))
        consumed += len(group); previous_stage=sha(files.raw[stem+'intent.json'])
    need(consumed==len(calls) and stages,'unassigned call/empty cohort')
    completion=files.json('completion.json',identity['index_limit'])
    keys(completion,('schema','cohort_sha256','plan_sha256','last_closed_intent_sha256','registry_sha256','stage_registry_sha256','receipts','required_calls','total','io_observed_before_completion'))
    counters(completion['io_observed_before_completion'])
    equal({k:v for k,v in completion.items() if k not in ('required_calls','io_observed_before_completion')},dict(schema=2,cohort_sha256=cohort_hash,plan_sha256=plan_hash,last_closed_intent_sha256=previous,registry_sha256=sha(files.raw['registry.json']),stage_registry_sha256=sha(files.raw['stage_registry.json']),receipts={c['name']:c['receipt_sha256'] for c in calls},total=total))
    # Real Journal complete() lists terminal names; exact all-call inventory is
    # independently checked above, and exact stage-terminal list here.
    equal(completion['required_calls'],[s['calls'][-1]['name'] for s in stages])
    pool.finish(); files.consume()
    return dict(identity=identity,plan=plan['plan'],calls=calls,stages=stages,total=total,pool=pool,
                file_inventory=inventory.copy(),file_bytes=files.total_bytes,
                authority=False,scientific_acceptance=False,accepted_scientific_roots=[])
