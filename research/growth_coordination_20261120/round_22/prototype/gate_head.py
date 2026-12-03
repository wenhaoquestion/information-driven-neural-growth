"""Original direct-A tree forecasts with a same-history test of the fitted parent."""
from dataclasses import replace
import math
from pathlib import Path
import sys

if not (Path(__file__).resolve().parent / 'a_head.py').is_file():
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'round_21/prototype'))
import a_head as previous

old = previous.old
predict_a, predict, lift_joint = previous.predict_a, previous.predict, previous.lift_joint
OFFSETS, ZERO = previous.OFFSETS, previous.ZERO
MATCHED = ('unguarded', 'guarded', 'unguarded_no_fallback', 'guarded_no_fallback')
MODES = ('base', 'warm_root', 'warm_tree', 'topology', 'immediate', 'original', *MATCHED, 'root', 'bank')
WHOLE = math.log(20.)
INCREMENT = math.log(10.)
USES_PARENT = ('guarded', 'unguarded', 'guarded_no_fallback')
EXTRA = (
    'operating_parent_issue_rows audit_parent_issue_rows operating_parent_new_forecast_rows '
    'audit_parent_new_forecast_rows operating_parent_forecast_bytes audit_parent_forecast_bytes '
    'operating_parent_loss_rows audit_parent_loss_rows operating_parent_new_loss_rows audit_parent_new_loss_rows '
    'split_stages_priced incremental_gain_subtractions parent_gain_subtractions '
    'matched_split_closures assessor_dispositions operating_dispositions unmatched_original_closures '
    'split_installs parent_installs retained_split_reviews terminal_split_choices terminal_parent_choices '
    'matched_service_rows matched_service_extra_forecast_rows matched_service_extra_forecast_bytes '
    'matched_service_loss_slots matched_service_extra_loss_rows retained_service_panels'
).split()


def split_dispositions(gain_ti, gain_tp, gain_pi):
    """Choose T, P or I for each matched policy at an authoritative closure."""
    whole = gain_ti >= WHOLE
    guarded = whole and gain_tp >= INCREMENT
    fallback = 'P' if gain_pi >= WHOLE else 'I'
    return dict(unguarded='T' if whole else fallback,
                guarded='T' if guarded else fallback,
                unguarded_no_fallback='T' if whole else 'I',
                guarded_no_fallback='T' if guarded else 'I')


def _close(gain, threshold, used, known, terminal, issued):
    if known and gain >= threshold:
        return 'upper'
    if known and gain <= -threshold:
        return 'lower'
    if used == 4:
        return 'horizon'
    if terminal and used == issued:
        return 'terminal_censored'
    return None


class _Engine(previous._Engine):
    def __init__(self, width, mode, delay, warm_blocks, allowed_predicates):
        predecessor = 'a_support' if mode == 'original' or mode in MATCHED else mode
        super().__init__(width, predecessor, delay, warm_blocks, allowed_predicates)
        self.policy = mode
        self._next_matched = []
        for work in (self._warm, self._cut, self._scored):
            work.update(dict.fromkeys(EXTRA, 0))

    def issue(self, block_id, q, features, *, m=None):
        panel = super().issue(block_id, q, features, m=m)
        pending = self._pending[block_id]
        work = self._warm if block_id < self.warm_blocks else self._scored
        n = pending['rows']
        if panel.parent_tree is not None:
            kind = 'operating' if self.policy in USES_PARENT else 'audit'
            work[kind + '_parent_issue_rows'] += n
            if panel.parent_a_probabilities is not panel.a_probabilities:
                work[kind + '_parent_new_forecast_rows'] += n
                work[kind + '_parent_forecast_bytes'] += panel.parent_a_probabilities.nbytes + panel.parent_probabilities.nbytes

        if not (panel.service_comparisons or self._next_matched):
            return panel

        # Preserve every ndarray already paid for by the R21 issuer, including
        # controls whose intermediate warm split differs from the final warm tree.
        arrays = [pending[k] for k in ('q', 'x', 'p', 'a', 's', 'sa', 'p0', 'pa') if pending[k] is not None]
        cache = {panel.tree: (panel.probabilities, panel.a_probabilities)}
        for tree, joint, scalar in ((panel.shadow_tree, panel.shadow_probabilities, panel.shadow_a_probabilities),
                                   (panel.parent_tree, panel.parent_probabilities, panel.parent_a_probabilities)):
            if tree is not None:
                cache.setdefault(tree, (joint, scalar))
        warm = iter(self.commission_receipt['warm_rankings']) if block_id == self.warm_blocks else iter(())
        records = []
        for prior in panel.service_comparisons:
            cache.setdefault(prior['tree'], (prior['probabilities'], prior['a_probabilities']))
            cache.setdefault(prior['parent_tree'], (prior['parent_probabilities'], prior['parent_a_probabilities']))
            arrays.extend(prior[key] for key in ('probabilities', 'a_probabilities', 'parent_probabilities', 'parent_a_probabilities'))
            rank = next(warm) if prior['source'] == 'warm' else panel.immediate_edit
            records.append((prior['origin'], prior['source'], 'T', rank['incumbent_tree'], prior['parent_tree'], prior['tree'], prior))
        for origin, source, role, incumbent, parent, nominee in self._next_matched:
            records.append((origin, source, role, incumbent, parent, nominee, None))
        self._next_matched = []

        def get(tree):
            if tree not in cache:
                joints, scalars = self._tree_out(tree, q_array, m_array, features_array, work)
                cache[tree] = joints, scalars
                work['matched_service_extra_forecast_rows'] += n
                work['matched_service_extra_forecast_bytes'] += joints.nbytes + scalars.nbytes
            return cache[tree]

        q_array = previous.np.asarray(q, float)
        m_array = previous._input_m(q_array, m)
        features_array = previous.np.asarray(features, bool)
        service = []
        for origin, source, role, inc, parent, nominee, prior in records:
            ip, ia = get(inc)
            pp, pa = get(parent) if prior is None else (prior['parent_probabilities'], prior['parent_a_probabilities'])
            tp, ta = get(nominee) if prior is None else (prior['probabilities'], prior['a_probabilities'])
            entry = dict(origin=origin, block_id=block_id, source=source, decision_role=role, tree=nominee,
                         incumbent_tree=inc, nominee_tree=nominee, parent_tree=parent, served_tree=panel.tree,
                         probabilities=tp, a_probabilities=ta, incumbent_probabilities=ip, incumbent_a_probabilities=ia,
                         nominee_probabilities=tp, nominee_a_probabilities=ta, parent_probabilities=pp, parent_a_probabilities=pa)
            service.append(entry)
            arrays.extend((ip, ia, pp, pa, tp, ta))
            work['matched_service_rows'] += n
            work['retained_service_panels'] += int(source == 'retained')
            if prior is None:
                work['service_comparisons'] += 1
        size = sum(v.nbytes for v in {id(a): a for a in arrays}.values())
        extra = size - pending['bytes']
        pending.update(bytes=size, service=tuple(dict(rec) for rec in service))
        self._pa += extra
        work['pending_payload_bytes_written'] += extra
        self._peaks()
        return replace(panel, service_comparisons=tuple(service))

    def _settle(self, t, e, counts, score, terminal, w):
        # The inherited release has a loss cache keyed by the frozen A ndarray.
        # Cache hits cost no new logarithms, including across review and service.
        current_stage, review = self._advance(t, e, counts, score, terminal, w)
        for service in e['service']:
            roles = {}
            extra = 0
            for role in ('incumbent', 'parent', 'nominee'):
                before = w['original_a_score_rows']
                roles[role] = score(service[role + '_a_probabilities'])
                extra += w['original_a_score_rows'] - before
            i, p, n = roles['incumbent'], roles['parent'], roles['nominee']
            service.update(incumbent_loss=i, parent_loss=p, nominee_loss=n, gain_ti=i-n, gain_tp=p-n, gain_pi=i-p)
            w['matched_service_loss_slots'] += 3*counts['known_a_count']
            w['matched_service_extra_loss_rows'] += extra
        return current_stage, review

    def _advance(self, t, e, counts, score, terminal, w):
        if e['origin'] is None:
            return None, None
        r = self._review
        used = r is not None and r['origin'] == e['origin']
        stage = dict(block_id=t, origin=e['origin'], shadow_index=e['index'], used=used, discarded=not used,
                     terminal=terminal, **counts)
        empty = ('gain incumbent_loss parent_loss nominee_loss cumulative_gain panels_used cumulative_known_a '
                 'cumulative_complete cumulative_discordant gain_ti gain_tp gain_pi cumulative_gain_ti '
                 'cumulative_gain_tp cumulative_gain_pi').split()
        stage.update(dict.fromkeys(empty))
        if not used:
            w['discarded_shadow_panels'] += 1
            w['discarded_shadow_rows'] += e['rows']
            return stage, None

        known = counts['known_a_count']
        split = r['edit'] == 'split'
        i = score(e['a'])
        n = score(e['sa'])
        ti = i - n
        p = tp = pi = None
        if split:
            kind = 'operating' if self.policy in USES_PARENT else 'audit'
            before = w['original_a_score_rows']
            p = score(e['pa'])
            w[kind + '_parent_new_loss_rows'] += w['original_a_score_rows'] - before
            w[kind + '_parent_loss_rows'] += known
            w['parent_comparison_loss_rows'] += known
            w['split_stages_priced'] += 1
            w['incremental_gain_subtractions'] += 1
            w['parent_gain_subtractions'] += 1
            tp, pi = p - n, i - p
            r['parent_loss'] += p
            r['cumulative_gain_tp'] = r.get('cumulative_gain_tp', 0.) + tp
            r['cumulative_gain_pi'] = r.get('cumulative_gain_pi', 0.) + pi
        w['used_shadow_panels'] += 1
        w['comparison_loss_rows'] += 2*known
        r['panels_used'] += 1
        r['incumbent_loss'] += i
        r['nominee_loss'] += n
        r['cumulative_gain'] += ti
        for k in ('known_a', 'complete', 'discordant'):
            r['cumulative_' + k] += counts[k + '_count']
        gti, gtp, gpi = r['cumulative_gain'], r.get('cumulative_gain_tp'), r.get('cumulative_gain_pi')
        stage.update(incumbent_loss=i, parent_loss=p, nominee_loss=n, gain=ti, gain_ti=ti, gain_tp=tp, gain_pi=pi,
                     cumulative_gain_ti=gti, cumulative_gain_tp=gtp, cumulative_gain_pi=gpi, panels_used=r['panels_used'])
        stage.update({k: v for k, v in r.items() if k.startswith('cumulative_')})
        matched = split and self.policy in MATCHED
        threshold = WHOLE if matched else INCREMENT
        status = (r['panels_used'], r['cumulative_known_a'], terminal, len(r['issued']))
        reason = _close(gti, threshold, *status)
        if reason is None:
            return stage, None
        matched_reason = dispositions = None
        if split:
            matched_reason = reason if matched else _close(gti, WHOLE, *status)
            if matched_reason in ('upper', 'lower', 'horizon'):
                dispositions = split_dispositions(gti, gtp, gpi)
                w['matched_split_closures'] += 1
                w['operating_dispositions'] += int(matched)
                w['assessor_dispositions'] += 4 - int(matched)
            else:
                dispositions = dict.fromkeys(MATCHED, 'censored' if matched_reason == 'terminal_censored' else 'pending')
                w['unmatched_original_closures'] += int(not matched)
        role = ('censored' if reason == 'terminal_censored' else dispositions[self.policy] if matched else
                'T' if reason == 'upper' else 'I')
        chosen = {'I': r['incumbent_tree'], 'P': r['parent_tree'], 'T': r['nominee_tree'], 'censored': None}[role]
        qualified = role in ('T', 'P')
        install = qualified and not terminal
        if install:
            self.tree = chosen
            w['installs'] += 1
        if split and reason != 'terminal_censored':
            w['split_installs'] += int(install and role == 'T')
            w['parent_installs'] += int(install and role == 'P')
            w['retained_split_reviews'] += int(role == 'I' and not terminal)
            w['terminal_split_choices'] += int(terminal and role == 'T')
            w['terminal_parent_choices'] += int(terminal and role == 'P')
            if not terminal:
                source = {'T': 'confirmed', 'P': 'fallback', 'I': 'retained'}[role]
                self._next_matched.append((r['origin'], source, role, r['incumbent_tree'], r['parent_tree'], r['nominee_tree']))
        review = {k: v for k, v in r.items() if k != 'issued'}
        review.update(block_id=t, issued_issue_ids=list(r['issued']), discarded_issue_ids=list(r['issued'][r['panels_used']:]),
                      reason=reason, matched_close_reason=matched_reason, qualified=qualified, installed=install,
                      effective_issue_id=self._next if install else None, terminal=terminal, whole_threshold=threshold,
                      incremental_threshold=INCREMENT if split else None, dispositions=dispositions, decision_role=role,
                      decision_tree=chosen, installed_role=role if install else None, installed_tree=chosen if install else None,
                      post_tree=self.tree, gain_ti=gti, gain_tp=gtp, gain_pi=gpi, split_gain_over_parent=gtp)
        w['confirmations'] += 1
        w[{'upper':'upper_crossings', 'lower':'lower_crossings', 'horizon':'horizon_stops', 'terminal_censored':'terminal_censored'}[reason]] += 1
        w['terminal_qualified_uninstalled'] += int(terminal and qualified)
        self._review = None
        return stage, review


class GateHead:
    def __init__(self, width, mode, delay, warm_blocks, *, allowed_predicates=None):
        if mode not in MODES:
            raise ValueError('unsupported split-gate policy')
        self.mode = mode
        self._engine = _Engine(width, mode, delay, warm_blocks, allowed_predicates)

    def issue(self, block_id, q, features, *, m=None):
        return self._engine.issue(block_id, q, features, m=m)

    def release(self, block_id, labels, *, terminal=False):
        return self._engine.release(block_id, labels, terminal=terminal)

    def accounting(self):
        return self._engine.accounting()

    def __getattr__(self, name):
        return getattr(object.__getattribute__(self, '_engine'), name)
