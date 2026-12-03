"""Actual 120-epoch first-seed real development fits, under exact E15 screened admission.

All model work crosses a durable Journal call. No fixed-control or utility entry is provided.
"""
from dataclasses import dataclass
from pathlib import Path
import hashlib
import math
import sys
import numpy as np
import numerics as num
from observation import observe_epoch, observe_rank
from frozen_costs import Costs
from durability import Journal
from real_data import require_real

ENDS = (20, 40, 60, 80, 100, 120)
CONFIG = dict(epochs=120, batch=128, lr=.003, schedule='constant', clip=5.,
              min_width=4, max_width=48, initial_width=8, probation=2,
              growth_margin=.002, se_multiplier=.5, deletion_tolerance=.002,
              width_penalty=.001, screened_keep=1)


def cost_model(data):
    return Costs(d=data.x.shape[1], c=6, n=len(data.y), g=len(data.gate_y),
                 v=len(data.dev_y), batch=128, epochs=120)


def state_digest(state):
    digest = hashlib.sha256()
    for group in ('p', 'm', 'v', 'age'):
        for key in ('w', 'b', 'v', 'c'):
            a = state[group][key]
            digest.update(group.encode() + key.encode() + str(a.shape).encode() + str(a.dtype).encode())
            digest.update(a.tobytes(order='C'))
    for key in ('ids', 'born'):
        digest.update(key.encode() + state[key].tobytes(order='C'))
    digest.update(str((int(state['next_id']), int(state['step']))).encode())
    return digest.hexdigest()


def width(state):
    return len(state['ids'])


@dataclass
class FitResult:
    name: str
    arm: str
    seed: int
    selected_state: dict
    selected_epoch: int
    terminal_step: int
    history: list
    events: list
    work: int
    development: dict


class Fitter:
    def __init__(self, data, journal, arm, seed, initial_width=8, *, candidate_dependency=None):
        require_real(data, seed)
        if arm not in ('candidate', 'screened', 'scratch'):
            raise ValueError('Unknown procedure')
        if not 4 <= initial_width <= 48 or (arm != 'scratch' and initial_width != 8):
            raise ValueError('Frozen starting width violated')
        journal.guard()
        if data.specification() != journal.config['data']:
            raise ValueError('Fitting data differs from enrolled real dataset')
        if int(seed) not in journal.config['seeds'] or 'cohort' in journal.completed_stages:
            raise ValueError('Unenrolled seed or fitting already certified')
        if arm == 'scratch':
            from dependency_reader import require_candidate_dependency
            require_candidate_dependency(candidate_dependency, data, int(seed), initial_width)
        elif candidate_dependency is not None:
            raise ValueError('Only scratch consumes a candidate dependency')
        self.data, self.journal, self.arm, self.seed = data, journal, arm, int(seed)
        self.cost = cost_model(data)
        self.h0 = initial_width
        self.name = f'fit/{arm}/{seed}'
        self.prefix = journal.total
        self.work = 0
        self.counter = 0
        self.ctx = {'current': None, 'best': None, 'alternatives': []}
        self.history, self.events, self.operations = [], [], []
        self.best_ce, self.best_epoch = math.inf, None
        self.largest, self.extra_used = initial_width, 0
        self.cap = 115 * self.cost.fixed(16) // 100 if arm == 'candidate' else None
        self.extra_cap = 15 * self.cost.fixed(16) // 100

    @property
    def spent(self):
        return self.work

    def call(self, category, bound, fn, **request):
        self.counter += 1
        name = f'{self.name}/{self.counter:05d}/{category}'
        bound = int(bound)
        if self.cap is not None and self.spent + bound > self.cap:
            def failed(_):
                raise RuntimeError('Unexpected fitting reservation overrun; no tail truncation')
            return self.journal.call(name, 0, {'category': category, 'requested_bound': bound}, failed,
                                     state_provider=lambda: self.ctx)
        actual = None
        def measured(progress):
            nonlocal actual
            value, actual = fn(progress)
            return value, actual
        value = self.journal.call(name, bound, {'category': category, 'arm': self.arm,
                                  'seed': self.seed, **request}, measured, state_provider=lambda: self.ctx)
        self.work += actual
        self.operations.append({'name': name, 'category': category, 'reserved': bound,
                                'committed_total': self.spent})
        return value

    def simple(self, category, cost, fn, **request):
        return self.call(category, cost, lambda progress: (fn(), int(cost)), **request)

    def stream(self, epoch):
        return self.simple('epoch_stream', self.cost.stream(),
                           lambda: num.batches(self.seed, epoch, len(self.data.y), 128), epoch=epoch)

    def train(self, state, batches, epoch, branch):
        h = width(state)
        def execute(progress):
            completed = self.cost.epoch_preamble(h)
            def batch_done(size):
                nonlocal completed
                completed += self.cost.train_batch(h, int(size))
                progress(completed)
            result = observe_epoch(state, self.data.x, self.data.y, batches,
                                     lr=.003, clip=5., progress=batch_done)
            return result, self.cost.epoch(h)
        return self.call('train_' + branch, self.cost.epoch(h), execute, epoch=epoch,
                         learning_rate=.003, width=h)

    def checkpoint(self, epoch):
        s = self.ctx['current']; h = width(s)
        def execute():
            metrics = num.shared_metrics(s, self.data.gate_x, self.data.gate_y)
            saved = num.clone(s)
            improved = metrics['ce'] < self.best_ce
            if improved:
                self.best_ce, self.best_epoch = metrics['ce'], epoch
                self.ctx['best'] = saved
            record = {'epoch': epoch, 'ce': metrics['ce'], 'accuracy': metrics['accuracy'],
                      'width': h, 'step': int(s['step']), 'state_sha256': state_digest(saved),
                      'new_best': improved}
            self.history.append(record)
            return {'record': record, 'checkpoint': saved,
                    'gate_losses': metrics['losses'], 'gate_correct': metrics['correct']}
        self.simple('checkpoint', self.cost.checkpoint(h), execute, epoch=epoch, width=h,
                    partition='gate', row_order='development_native_order')
        self.largest = max(self.largest, h)

    def copy(self, source, hp, fn, label):
        def copied():
            value = fn()
            self.ctx['alternatives'].append(value)
            return value
        return self.simple(label, self.cost.copy_state(width(source), hp), copied,
                           source_width=width(source), target_width=hp)

    def gate(self, state, purpose):
        return self.simple(purpose, self.cost.gate(width(state)),
                           lambda: num.gate(state, self.data.gate_x, self.data.gate_y), width=width(state),
                           partition='gate', row_order='development_native_order')

    def candidate_event(self, end):
        s = self.ctx['current']; h = width(s); slot = ENDS.index(end); event = end // 5
        def decide():
            if slot % 2 == 0:
                k = min(4, 5, 48 - h)
                return {'kind': 'grow', 'amount': k, 'hp': h + k,
                        'legal': k > 0 and k <= min(self.cost.d, self.cost.c)}
            eligible = [i for i, born in enumerate(s['born']) if event - int(born) >= 2]
            return {'kind': 'delete', 'amount': 1, 'hp': h - 1, 'legal': h > 4 and bool(eligible)}
        choice = self.simple('opportunity_decision', self.cost.decision(h), decide, end_epoch=end)
        self.extra_used += self.cost.decision(h)
        hp = choice['hp']; kind = choice['kind']; w = max(h, hp)
        extra = self.cost.contest_extra(h, hp, kind) if choice['legal'] else 0
        future_decisions = sum(q > end for q in ENDS) * self.cost.decision(48)
        full = (2 * (self.cost.epoch(h) + self.cost.stream()) + extra + self.cost.checkpoint(w) +
                self.cost.candidate_tail(w, end, max(self.largest, w)))
        admitted = (choice['legal'] and self.spent + full <= self.cap and
                    self.extra_used + extra + future_decisions <= self.extra_cap)
        event_record = {'end_epoch': end, 'event_clock': event, 'kind': kind, 'width_before': h,
                        'proposed_width': hp, 'admitted': bool(admitted), 'predecision_spent': self.spent,
                        'reservation': full, 'total_cap': self.cap, 'extra_cap': self.extra_cap}
        if not admitted:
            for epoch in (end - 2, end - 1):
                self.train(s, self.stream(epoch), epoch, 'ordinary_after_refusal')
            event_record.update(action='continue', width_after=h)
            self.events.append(event_record)
            return
        # Proposal/norm formation occurs only after the complete reservation.
        if kind == 'grow':
            out, proposal = self.simple('residual_svd_qr_proposal', self.cost.proposal(h, choice['amount']),
                lambda: num.proposal(s, self.data.x, self.data.y, choice['amount'], event, self.seed), event=event)
            challenger = self.copy(s, hp, lambda: num.grow(s, out, event), 'growth_copy')
        else:
            norms = self.simple('all_row_deletion_norms', self.cost.norm(h), lambda: num.norms(s))
            eligible = [i for i, born in enumerate(s['born']) if event - int(born) >= 2]
            chosen = min(eligible, key=lambda i: (float(norms[i]), int(s['ids'][i])))
            challenger = self.copy(s, hp, lambda: num.remove(s, [chosen]), 'deletion_copy')
        continuation = self.copy(s, h, lambda: num.clone(s), 'continuation_copy')
        streams = {epoch: self.stream(epoch) for epoch in (end - 2, end - 1)}
        for branch, state in [('continue', continuation), (kind, challenger)]:
            for epoch in (end - 2, end - 1):
                self.train(state, streams[epoch], epoch, branch)
        rows = []
        for order, (branch, state) in enumerate([('continue', continuation), (kind, challenger)]):
            rows.append(dict(kind=branch, state=state, width=width(state), order=order,
                             **self.gate(state, 'candidate_final_gate')))
        selected = self.simple('paired_selection', self.cost.selection_pair(h, hp),
                               lambda: num.select_pair(rows[0], rows[1]))
        self.ctx['current'] = selected['state']
        event_record.update(action=selected['kind'], width_after=width(selected['state']),
                            paired_mean_gain=rows[1]['mean_gain'], paired_se=rows[1]['empirical_se'])
        self.extra_used += extra
        self.ctx['alternatives'] = []
        self.events.append(event_record)

    def screened_event(self, end):
        s = self.ctx['current']; h = width(s); event = end // 5
        def decision():
            return {'amounts': sorted({min(k, 5, 48 - h) for k in (4, 8)} - {0}),
                    'eligible': int(np.count_nonzero(event - s['born'] >= 2))}
        plan = self.simple('screened_decision', self.cost.decision(h), decision, event=event)
        continuation = self.copy(s, h, lambda: num.clone(s), 'continuation_copy')
        alternatives = [('continue', continuation)]
        if plan['amounts']:
            k = max(plan['amounts'])
            out, _ = self.simple('residual_svd_qr_proposal', self.cost.proposal(h, k),
                                 lambda: num.proposal(s, self.data.x, self.data.y, k, event, self.seed), event=event)
            for amount in plan['amounts']:
                alternatives.append(('grow', self.copy(s, h + amount,
                    lambda amount=amount: num.grow(s, out[:amount], event), 'growth_copy')))
        rank_meta = None
        if h > 4:
            e = plan['eligible']
            reserved = self.cost.rank_cached(h, e) + self.cost.rank_fallback(h, e)
            def rank(progress):
                result = observe_rank(s, self.data.x, self.data.y, event, CONFIG)
                actual = self.cost.rank_cached(h, e)
                if result['summary'][2]['fallback']:
                    actual += self.cost.rank_fallback(h, e)
                return result, actual
            rank_result = self.call('cached_ranking_and_possible_fallback', reserved, rank, eligible=e)
            ranked, _, rank_meta = rank_result['summary']
            for amount in sorted({min(k, len(ranked), h - 4) for k in (1, 4)} - {0}):
                indices = [r[1] for r in ranked[:amount]]
                alternatives.append(('delete', self.copy(s, h - amount,
                    lambda indices=indices: num.remove(s, indices), 'deletion_copy')))
        streams = {epoch: self.stream(epoch) for epoch in (end - 2, end - 1)}
        rows = []
        for order, (kind, state) in enumerate(alternatives):
            self.train(state, streams[end - 2], end - 2, kind)
            row = dict(kind=kind, state=state, width=width(state), order=order)
            if order:
                row.update(self.gate(state, 'structural_midpoint_gate'))
            rows.append(row)
        def shortlist():
            for row in rows[1:]:
                row['score'] = row['ce'] + .001 * row['width']
                if not math.isfinite(row['score']):
                    raise FloatingPointError('Nonfinite structural midpoint score')
            ranking = sorted(rows[1:], key=lambda row: (row['score'], row['width'], row['order']))
            return [rows[0]] + ranking[:1]
        survivors = self.simple('screening_sort', self.cost.screen_sort(len(rows) - 1), shortlist)
        survivor_orders = [row['order'] for row in survivors]
        for row in survivors:
            self.train(row['state'], streams[end - 1], end - 1, row['kind'])
            row.update(self.gate(row['state'], 'candidate_final_gate'))
        selected = self.simple('screened_full_selector', self.cost.selection_screened([r['width'] for r in survivors]),
                               lambda: num.select_screened(survivors))
        self.ctx['current'] = selected['state']
        self.events.append({'end_epoch': end, 'event_clock': event, 'width_before': h,
                            'width_after': width(selected['state']), 'action': selected['kind'],
                            'screened_keep': 1, 'survivor_orders': survivor_orders,
                            'rank': rank_meta, 'structural_midpoint_count': len(rows) - 1})
        self.ctx['alternatives'] = []

    def run(self):
        self.journal.begin_stage(self.name, {'arm': self.arm, 'seed': self.seed,
                                 'initial_width': self.h0, 'extra_cap': self.extra_cap,
                                 'data': self.data.specification()})
        try:
            result = self._run()
            self.journal.finish_stage(self.name, self.name + '/complete')
            return result
        except BaseException as exc:
            _fail_stage_preserving(self.journal, exc, lambda: self.ctx)
            raise

    def _run(self):
        def initialize():
            require_real(self.data, self.seed)
            self.ctx['current'] = num.init(self.seed, self.h0, self.data.x.shape[1], 6)
            for x, y in ((self.data.x, self.data.y), (self.data.gate_x, self.data.gate_y),
                         (self.data.dev_x, self.data.dev_y)):
                num._data(self.ctx['current'], x, y)
            return self.ctx['current']
        self.simple('initialization_input_validation', self.cost.init(self.h0), initialize)
        self.checkpoint(0)
        epoch = 0
        while epoch < 120:
            # Each branch below reaches Journal.call before its numerical callback.
            # E15 checks newly appended bytes; final full readback remains mandatory.
            if self.arm == 'candidate' and epoch + 2 in ENDS:
                self.candidate_event(epoch + 2); epoch += 2
            elif self.arm == 'screened' and (epoch + 2) % 5 == 0:
                self.screened_event(epoch + 2); epoch += 2
            else:
                self.train(self.ctx['current'], self.stream(epoch), epoch, 'ordinary'); epoch += 1
            if epoch % 5 == 0:
                self.checkpoint(epoch)
        terminal_step = int(self.ctx['current']['step'])
        h = width(self.ctx['best'])
        def output():
            selected = num.clone(self.ctx['best'])
            metrics = num.shared_metrics(selected, self.data.dev_x, self.data.dev_y)
            return {'selected_state': selected, 'development': metrics}
        result = self.simple('restore_and_development', self.cost.output(h), output, selected_epoch=self.best_epoch,
                             partition='development', row_order='development_native_order')
        if self.journal.total - self.prefix != self.spent:
            raise RuntimeError('Local fit accounting does not reconcile to durable call receipts')
        payload = dict(status='complete_failure_free', arm=self.arm, seed=self.seed,
                       selected_state=result['selected_state'], selected_epoch=self.best_epoch,
                       terminal_epoch=120, terminal_step=terminal_step, history=self.history,
                       events=self.events, operations=self.operations, work=self.spent,
                       development=result['development'], data=self.data.specification(),
                       selected_state_sha256=state_digest(result['selected_state']))
        self.journal.call(self.name + '/complete', 0, {'instrumentation': 'fit_terminal_receipt'},
                          lambda progress: (payload, 0), state_provider=lambda: {})
        return FitResult(self.name, self.arm, self.seed, result['selected_state'], self.best_epoch,
                         terminal_step, self.history, self.events, self.spent, result['development'])


def _fail_stage_preserving(journal, exc, state_provider=lambda: {}):
    """A secondary dump failure must never replace the original exception."""
    try:
        journal.fail_stage(exc, state_provider)
    except BaseException:
        pass  # Original open call/stage evidence remains the global blocker.


def run_fit(data, journal, arm, seed, initial_width=8, *, candidate_dependency=None):
    return Fitter(data, journal, arm, seed, initial_width, candidate_dependency=candidate_dependency).run()

