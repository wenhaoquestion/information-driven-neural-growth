"""Fixed-domain residual search on original as-issued bank probabilities."""
from collections import Counter
from itertools import combinations
from pathlib import Path
from types import MappingProxyType
import hashlib
import math
import sys

import numpy as np

_R24 = Path(__file__).resolve().parents[2] / 'round_24' / 'prototype'
if str(_R24) not in sys.path:
    sys.path.insert(0, str(_R24))
import residual_head as r24

MODES = (*r24.MODES, 'immediate_band')
OFFSETS = r24.OFFSETS
ZERO = r24.ZERO
SUPPORT = r24.SUPPORT
predict_a = r24.predict_a
lift_joint = r24.lift_joint
disposition = r24.disposition


class DomainContractError(ValueError):
    def __init__(self, record):
        self.record = record.copy()
        super().__init__(f"issue {record['block_id']}, row {record['row_index']}: undeclared full feature vector {record['vector']}")


def _catalog(width, predicates, domain):
    features = [(), *((j,) for j in predicates), *combinations(predicates, 2)]
    patterns = {}
    entries = {}
    work = Counter()
    scratch = 0
    for fs in features:
        if domain is None:
            reach = tuple(range(1 << len(fs)))
            pid = len(entries)
        else:
            codes = r24._cells(fs, domain).astype(np.uint8)
            unique, first = np.unique(codes, return_index=True)
            reach = tuple(map(int, unique)) if fs else (0,)
            mapping = np.zeros(4, np.uint8)
            mapping[unique[np.argsort(first)]] = np.arange(len(unique), dtype=np.uint8)
            key = mapping[codes].tobytes()
            pid = patterns.setdefault(key, len(patterns))
            work['projection_feature_values'] += len(domain) * len(fs)
            work['partition_row_codes'] += len(codes)
            scratch = max(scratch, len(codes) * 24 + (len(patterns) + 1) * len(key))
        entry = dict(reachable_cells=reach, reachable_mask=sum(1 << i for i in reach),
                     reachable_leaves=len(reach), partition_id=pid)
        entries[fs] = MappingProxyType(entry)
    work['catalog_entries'] = len(entries)
    work['distinct_catalog_partitions'] = len({v['partition_id'] for v in entries.values()})
    work['certificate_rows'] = 0 if domain is None else len(domain)
    work['certificate_values'] = 0 if domain is None else domain.size
    # Separate inclusive metadata scope, including immutable record mappings.
    metadata = r24._metadata_bytes({fs: dict(v) for fs, v in entries.items()})
    metadata += sum(sys.getsizeof(v) for v in entries.values()) + sys.getsizeof(MappingProxyType(entries))
    return MappingProxyType(entries), work, scratch, metadata


def _make_certificate(domain, width):
    if domain is None:
        return None, None, None
    raw = np.asarray(domain)
    if raw.ndim != 2 or raw.shape[1] != width or not np.all((raw == 0) | (raw == 1)):
        raise ValueError('expected a binary, full-width certificate matrix')
    packed = np.packbits(raw.astype(bool), axis=1, bitorder='little')
    keys = [row.tobytes() for row in packed]
    lookup = frozenset(keys)
    if len(lookup) != len(keys):
        raise ValueError('expected distinct full certificate rows')
    # Immutable backing bytes also protect against output views made writable.
    ordered = sorted(lookup)
    buf = b''.join(ordered)
    bits = np.frombuffer(buf, np.uint8).reshape(len(ordered), (width + 7) // 8)
    values = np.unpackbits(bits, axis=1, count=width, bitorder='little')
    matrix = np.frombuffer(values.tobytes(), np.uint8).reshape(len(ordered), width)
    digest = hashlib.sha256(f'{width}|{len(ordered)}|'.encode() + buf).hexdigest()
    return matrix, lookup, digest


def _decorate(record, spec):
    record.update(spec)
    state = record['state']
    record['nonneutral_leaves'] = None if state is None else sum(state[1][i] != 5 for i in spec['reachable_cells'])
    return record


class _DomainFit(r24._Fit):
    def __init__(self, history, head, work):
        super().__init__(history, head.width, work)
        self.specs = head.catalog
        self.band = head.mode == 'immediate_band'

    def fit(self, fs, *, require_support):
        if fs in self.cache:
            self.w['reused_fits'] += 1
            return self.cache[fs]
        spec = self.specs[fs]
        reach = spec['reachable_cells']
        nominal = 1 << len(fs)
        arity_ok = (len(reach) == 3 if self.band else len(reach) >= 3) if len(fs) == 2 else len(reach) == nominal
        if require_support:
            self.w['nominal_candidate_cells'] += nominal
            self.w['reachable_candidate_cells'] += len(reach)
        if len(reach) == nominal and (arity_ok or not require_support):
            rec = super().fit(fs, require_support=require_support)
            rec['ineligible_reason'] = None if rec['eligible'] else 'released_support'
            return _decorate(rec, spec)
        raw = r24._cells(fs, self.x)
        counts = np.bincount(raw, minlength=nominal)
        supported = arity_ok and all(counts[i] >= SUPPORT for i in reach)
        rec = dict(features=fs, cell_counts=tuple(map(int, counts)), eligible=not require_support or supported,
                   state=None, data_loss=None, penalty=None, objective=None, ineligible_reason=None)
        self.w['support_rows'] += len(raw) * len(fs)
        if require_support:
            self.w['structural_candidates'] += 1
            self.w['candidate_cells'] += len(reach)
            self.w['eligible_candidates' if supported else 'ineligible_candidates'] += 1
            if not supported:
                rec['ineligible_reason'] = 'reachable_arity' if not arity_ok else 'released_support'
                self.cache[fs] = _decorate(rec, spec)
                return rec
        # Evaluate precisely the reachable cells. No objective or penalty term is
        # allocated to the fourth slot of a certified three-region partition.
        remap = np.zeros(nominal, np.intp)
        remap[list(reach)] = np.arange(len(reach))
        cells = remap[raw]
        tab = self.loss
        rough = np.stack([np.bincount(cells, weights=tab[:, k], minlength=len(reach))
                          for k in range(len(r24.GRID))], axis=1) + r24.PENALTY
        selected = [5] * nominal
        for j, code in enumerate(reach):
            n = int(counts[code])
            if not n:
                continue
            row = rough[j]
            margin = (8. * n + 16.) * np.finfo(float).eps * max(1., float(row.max()))
            shortlist = [k for k in r24.PREFERRED if row[k] <= row.min() + margin]
            members = cells == j
            selected[code] = min(shortlist, key=lambda k: math.fsum(tab[members, k]) + float(r24.PENALTY[k]))
            self.w['exact_leaf_score_rows'] += n * len(shortlist)
        offsets = np.asarray(selected)[raw]
        loss = math.fsum(tab[self.rows, offsets])
        penalty = math.fsum(float(r24.PENALTY[selected[i]]) for i in reach)
        rec.update(state=(fs, tuple(selected)), data_loss=loss, penalty=penalty, objective=loss + penalty)
        self.w[('global_fits', 'stump_fits', 'pair_fits')[len(fs)]] += 1
        self.w['grouped_loss_row_offsets'] += tab.size
        self.w['scored_leaf_offset_options'] += len(reach) * len(r24.GRID)
        self.w['candidate_objective_rows'] += len(raw)
        self.w['penalty_terms'] += len(reach)
        self.max_temp = max(self.max_temp, self.x.nbytes + tab.nbytes + self.rows.nbytes + 3 * raw.nbytes
                            + counts.nbytes + 2 * rough.nbytes + len(raw) * 17 + remap.nbytes)
        self.cache[fs] = _decorate(rec, spec)
        return rec


def _families(mode, fs, js, band_pairs):
    if mode == 'immediate_band':
        return band_pairs
    if mode == 'immediate_stump':
        return [(j,) for j in js]
    if mode == 'immediate_pair':
        return list(combinations(js, 2))
    if mode in ('global', 'bank') or len(fs) == 2:
        return []
    if fs:
        return [p for p in combinations(js, 2) if fs[0] in p]
    return [(j,) for j in js] + (list(combinations(js, 2)) if mode == 'direct' else [])


def _best(records):
    return min(records, key=lambda r: (r['objective'], r['reachable_leaves'], r['features']), default=None)


def _ranking(head, mode, history, prior, t, w, diagnostic):
    fit = _DomainFit(history, head, w)
    gated = mode in r24.GATED
    refit = fit.fit(prior[0], require_support=False) if gated else None
    candidates = [fit.fit(fs, require_support=True) for fs in _families(mode, prior[0], head.predicates, head.band_pairs)]
    eligible = [r for r in candidates if r['eligible']]
    best = _best(eligible)
    distinct = len({r['partition_id'] for r in candidates})
    distinct_eligible = len({r['partition_id'] for r in eligible})
    w['raw_partition_attempts'] += len(candidates)
    w['distinct_partitions'] += distinct
    w['eligible_distinct_partitions'] += distinct_eligible
    w['duplicate_eligible_raw_fits'] += len(eligible) - distinct_eligible
    # This second view requires only a separate catalog read/rank, never a
    # second fit. Its ranking and receipt cost are kept outside deployment work.
    legacy = [r for r in eligible if len(r['features']) < 2 or r['reachable_leaves'] == 4]
    four = _best(legacy)
    diagnostic['openings'] += 1
    diagnostic['eligible_rows_filtered'] += len(eligible)
    diagnostic['four_cell_nominees_ranked'] += len(legacy)
    comparison = dict(four_cell_state=four['state'] if four else None, domain_state=best['state'] if best else None,
                      four_cell_objective=four['objective'] if four else None, domain_objective=best['objective'] if best else None)
    nested = {}
    if gated:
        roles = {'I': prior, 'R': refit['state']}
        if best:
            roles['T'] = best['state']
            if not prior[0] and len(best['features']) == 2:
                for k, j in enumerate(best['features']):
                    name = f'S{k}'
                    nested[name] = fit.fit((j,), require_support=False)
                    roles[name] = nested[name]['state']
        selection = prior
    else:
        if not best:
            refit = fit.fit((), require_support=False)
        selection = (best or refit)['state']
        roles = {'I': selection}
    record = dict(block_id=t, **fit.info, incumbent_state=prior, refit_state=refit['state'] if refit else None,
                  challenger_state=best['state'] if best else None, selected_state=selection, role_states=roles,
                  refit=refit, candidates=candidates, nested=nested, attempted_candidates=len(candidates),
                  eligible_candidates=len(eligible), ineligible_candidates=len(candidates) - len(eligible),
                  distinct_partitions=distinct, eligible_distinct_partitions=distinct_eligible, comparison=comparison)
    return record, fit.max_temp


class DomainHead(r24.ResidualHead):
    def __init__(self, width, mode, delay, warm_blocks, *, domain=None, band_pairs=(), allowed_predicates=None):
        if mode not in MODES:
            raise ValueError('unknown residual mode')
        super().__init__(width, 'immediate_pair' if mode == 'immediate_band' else mode, delay,
                         warm_blocks, allowed_predicates=allowed_predicates)
        self.mode = mode
        raw_pairs = tuple(tuple(p) for p in band_pairs)
        if any(len(p) != 2 or any(not r24._integer(j) or j not in self.predicates for j in p)
               or p[0] == p[1] for p in raw_pairs):
            raise ValueError('band pairs must contain distinct allowed predicate IDs')
        self.band_pairs = tuple(sorted(tuple(sorted(map(int, pair))) for pair in raw_pairs))
        if len(set(self.band_pairs)) != len(self.band_pairs):
            raise ValueError('duplicate band pair')
        self.domain, self._lookup, self.domain_sha256 = _make_certificate(domain, self.width)
        self.catalog, self._catalog_work, self._catalog_scratch, self._catalog_bytes = _catalog(self.width, self.predicates, self.domain)
        self._lookup_bytes = 0 if self._lookup is None else sys.getsizeof(self._lookup) + sum(sys.getsizeof(k) for k in self._lookup)
        self.last_domain_error = None
        self._error_count = 0
        self._validation_peak = 0
        self._diagnostic = Counter()

    def issue(self, block_id, b, features, *, joint=None):
        x = np.asarray(features)
        certified = self._lookup is not None
        if certified and x.ndim == 2 and x.shape[1] == self.width and np.all((x == 0) | (x == 1)):
            packed = np.packbits(x.astype(bool, copy=False), axis=1, bitorder='little')
            for i, row in enumerate(packed):
                if row.tobytes() not in self._lookup:
                    rec = dict(block_id=int(block_id) if r24._integer(block_id) else None, row_index=i,
                               vector=tuple(map(int, x[i])), domain_sha256=self.domain_sha256)
                    self.last_domain_error = rec
                    self._error_count += 1
                    raise DomainContractError(rec)
        panel = super().issue(block_id, b, x, joint=joint)
        if certified:
            w = self._warm if block_id < self.warm_blocks else self._scored
            w['certificate_validated_rows'] += len(x)
            w['certificate_validated_values'] += x.size
            w['certificate_packed_bytes'] += packed.nbytes
            self._validation_peak = max(self._validation_peak, packed.nbytes + x.size * 3 + (self.width + 7) // 8)
        return panel

    def _open(self, t, w):
        r, temp = _ranking(self, self.mode, self._history, self.state, t, w, self._diagnostic)
        if self.mode in r24.GATED:
            roles = r['role_states']
            self._review = dict(origin=t, role_states=dict(roles), issued=[], panels_used=0, cumulative_known_a=0,
                                cumulative_a_zero=0, cumulative_a_one=0, role_losses=dict.fromkeys(roles, 0.))
            w['review_blocks_opened'] += 1
        else:
            self.state = r['selected_state']
            w['immediate_selections'] += 1
            w['immediate_global_fallbacks'] += int(r['challenger_state'] is None)
        w['openings'] += 1
        w['rankings'] += 1
        self._scratch = max(self._scratch, temp)
        self._ranking_metadata = max(self._ranking_metadata, r24._metadata_bytes(r))
        return r

    def accounting(self):
        base = super().accounting()
        matrix_bytes = 0 if self.domain is None else self.domain.nbytes
        return dict(**base, band_pairs=self.band_pairs, domain_sha256=self.domain_sha256, domain_errors=self._error_count,
                    last_domain_error=None if self.last_domain_error is None else self.last_domain_error.copy(),
                    certificate_array_bytes=matrix_bytes, certificate_lookup_metadata_bytes=self._lookup_bytes,
                    catalog_metadata_bytes=self._catalog_bytes, catalog_work=dict(self._catalog_work),
                    peak_catalog_build_workspace_estimate_bytes=self._catalog_scratch,
                    peak_validation_workspace_estimate_bytes=self._validation_peak,
                    peak_state_with_certificate_bytes=self._peak_state + matrix_bytes + self._lookup_bytes + self._catalog_bytes,
                    diagnostic_work=dict(self._diagnostic))


def audit_opening(original_head, certificate_head):
    t = original_head._next
    if (original_head.mode != certificate_head.mode or original_head.width != certificate_head.width
            or original_head.predicates != certificate_head.predicates or original_head.mode == 'bank'):
        raise ValueError('audit requires matching residual mode, width and dictionary')
    if (original_head._terminal or t < original_head.warm_blocks or original_head._due <= t - original_head.delay
            or (t - original_head.warm_blocks) % (3 + original_head.delay)):
        raise ValueError('audit after original due release immediately before an opening')
    work = Counter()
    if certificate_head._lookup is not None:
        for block_id, _, x, _ in original_head._history:
            packed = np.packbits(x, axis=1, bitorder='little')
            for i, row in enumerate(packed):
                if row.tobytes() not in certificate_head._lookup:
                    raise DomainContractError(dict(block_id=block_id, row_index=i, vector=tuple(map(int, x[i])),
                                                   domain_sha256=certificate_head.domain_sha256))
            work['audit_certificate_validated_rows'] += len(x)
            work['audit_certificate_validated_values'] += x.size
            work['audit_certificate_packed_bytes'] += packed.nbytes
    diagnostic = Counter()
    rank, scratch = _ranking(certificate_head, original_head.mode, original_head._history, original_head.state, t, work, diagnostic)
    work.update({'comparison_' + k: v for k, v in diagnostic.items()})
    work['openings'] += 1
    work['rankings'] += 1
    work['peak_group_workspace_bytes'] = scratch
    work['returned_metadata_bytes'] = r24._metadata_bytes(rank)
    return dict(ranking=rank, work=dict(work))
