"""Actual 120-epoch candidate/control/utility execution on generated fixtures.

All model work crosses a durable Journal call. Real rollout is separately locked.
"""
from dataclasses import dataclass
from pathlib import Path
import hashlib
import math
import sys
import numpy as np
import numerics as num
from frozen_costs import Costs
from durability import Journal
from tiny_synthetic import require_synthetic, run_real_data

ENDS = (20, 40, 60, 80, 100, 120)
CONFIG = dict(epochs=120, batch=128, lr=.003, schedule='constant', clip=5.,
              min_width=4, max_width=48, initial_width=8, probation=2,
              growth_margin=.002, se_multiplier=.5, deletion_tolerance=.002,
              width_penalty=.001, screened_keep=1)


def source_bindings():
    folder = Path(__file__).resolve().parent
    pinned = folder.parent / 'adapter_trace_v1'
    paths = [folder / name for name in ('engine.py', 'numerics.py', 'frozen_costs.py')]
    paths += [pinned / name for name in ('durability.py', 'synthetic.py', 'object_pool.py', 'io_bounds.py', 'attempts.py', 'evidence.py')]
    for path in paths:
        module = sys.modules.get(path.stem)
        if module is not None and Path(module.__file__).resolve() != path.resolve():
            raise RuntimeError('Loaded dependency is not the bound source: ' + path.stem)
    return {str(path): hashlib.sha256(path.read_bytes()).hexdigest() for path in paths}


def make_journal(root, data, *, control_dir=None, cap=None, deadline_seconds=300,
                 storage_limit=256 * 1024**2, fault_hook=None, seeds=(17,), execution=None):
    data.validate()
    num.verify_source_bindings()
    if not seeds or len(set(seeds)) != len(seeds):
        raise ValueError('Synthetic cohort must enroll unique model seeds')
    for seed in seeds:
        require_synthetic(data, seed)
    kwargs = dict(sources=source_bindings(), execution=execution, config={'task': 'R04-E07-witness-synthetic-only',
                  'algorithm': CONFIG, 'fixture': data.specification(), 'seeds': list(seeds)},
                  cap=int(cap if cap is not None else 10**15), storage_limit=storage_limit,
                  deadline_seconds=deadline_seconds, fault_hook=fault_hook)
    if control_dir is not None:
        kwargs['control_dir'] = control_dir
    return Journal(root, **kwargs)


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
    def __init__(self, data, journal, arm, seed, initial_width=8, *, test_extra_cap=None):
        require_synthetic(data, seed)
        if arm not in ('candidate', 'screened', 'scratch'):
            raise ValueError('Unknown procedure')
        if not 4 <= initial_width <= 48 or (arm != 'scratch' and initial_width != 8):
            raise ValueError('Frozen starting width violated')
        journal.guard()
        if data.specification() != journal.config['fixture']:
            raise ValueError('Fitting data differs from enrolled fixture')
        if int(seed) not in journal.config['seeds'] or 'cohort' in journal.completed_stages:
            raise ValueError('Unenrolled seed or fitting already certified')
        if arm == 'scratch':
            candidate = journal.load(f'fit/candidate/{int(seed)}/complete')['value']
            if candidate.get('status') != 'complete_failure_free' or width(candidate['selected_state']) != initial_width:
                raise ValueError('Scratch requires the completed candidate selected width before fitting')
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
        if test_extra_cap is not None:
            # Synthetic budget-fault fixture only; never a development setting.
            self.extra_cap = min(self.extra_cap, int(test_extra_cap))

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
            result = num.train_epoch(state, self.data.x, self.data.y, batches,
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
                    partition='gate', row_order='fixture_native_order')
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
                           partition='gate', row_order='fixture_native_order')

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
                result = num.rank_cached(s, self.data.x, self.data.y, event, CONFIG)
                actual = self.cost.rank_cached(h, e)
                if result[2]['fallback']:
                    actual += self.cost.rank_fallback(h, e)
                return result, actual
            ranked, _, rank_meta = self.call('cached_ranking_and_possible_fallback', reserved, rank, eligible=e)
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
                                 'fixture': self.data.specification()})
        try:
            result = self._run()
            self.journal.finish_stage(self.name, self.name + '/complete')
            return result
        except BaseException as exc:
            _fail_stage_preserving(self.journal, exc, lambda: self.ctx)
            raise

    def _run(self):
        def initialize():
            require_synthetic(self.data, self.seed)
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
            # Strict fresh-byte validation remains at that public entry.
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
                             partition='development', row_order='fixture_native_order')
        if self.journal.total - self.prefix != self.spent:
            raise RuntimeError('Local fit accounting does not reconcile to durable call receipts')
        payload = dict(status='complete_failure_free', arm=self.arm, seed=self.seed,
                       selected_state=result['selected_state'], selected_epoch=self.best_epoch,
                       terminal_epoch=120, terminal_step=terminal_step, history=self.history,
                       events=self.events, operations=self.operations, work=self.spent,
                       development=result['development'], fixture=self.data.specification(),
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


def run_fit(data, journal, arm, seed=17, initial_width=8, *, test_extra_cap=None):
    return Fitter(data, journal, arm, seed, initial_width, test_extra_cap=test_extra_cap).run()


def certify_complete_cohort(journal, fit_names, *, feasibility_passed):
    """Synthetic cohort receipt, independent of favorable feasibility outcomes."""
    journal.guard()
    values = [journal.load(name + '/complete')['value'] for name in fit_names]
    enrolled = {name for name in journal.completed_stages if name.startswith('fit/')}
    expected = {f'fit/{arm}/{seed}' for seed in journal.config['seeds']
                for arm in ('candidate', 'screened', 'scratch')}
    if set(fit_names) != enrolled or enrolled != expected:
        raise ValueError('Certification must include every enrolled fitting stage')
    if len(fit_names) != len(set(fit_names)) or not values:
        raise ValueError('Missing/duplicated cohort members')
    seeds = sorted({v['seed'] for v in values})
    if any({v['arm'] for v in values if v['seed'] == seed} != {'candidate', 'screened', 'scratch'} for seed in seeds):
        raise ValueError('Each synthetic cohort seed needs all three complete fitting arms')
    for seed in seeds:
        pair = {v['arm']: v for v in values if v['seed'] == seed}
        if len([v for v in values if v['seed'] == seed]) != 3:
            raise ValueError('Duplicate arms')
        if width(pair['candidate']['selected_state']) != width(pair['scratch']['selected_state']):
            raise ValueError('Scratch is not matched allocated width')
    if any(v['status'] != 'complete_failure_free' or v['terminal_epoch'] != 120 for v in values):
        raise ValueError('Incomplete cohort cannot launch utility')
    if any(v['fixture'] != values[0]['fixture'] for v in values):
        raise ValueError('Cohort fixture identity differs')
    record = {'fit_names': list(fit_names), 'status': 'complete_failure_free',
              'feasibility_passed': bool(feasibility_passed), 'synthetic_only': True}
    journal.begin_stage('cohort', {'fit_names': list(fit_names)})
    try:
        result = journal.call('cohort/fitting_complete', 0, {'instrumentation': 'cohort_terminal_receipt'},
                              lambda progress: (record, 0), state_provider=lambda: {})
        journal.finish_stage('cohort', 'cohort/fitting_complete')
        return result
    except BaseException as exc:
        _fail_stage_preserving(journal, exc)
        raise


def run_utilities(data, journal):
    """All units of every candidate/scratch, including failed feasibility gates."""
    journal.guard(); data.validate()
    if data.specification() != journal.config['fixture']:
        raise ValueError('Utility data differs from enrolled fixture')
    cohort = journal.load('cohort/fitting_complete')['value']
    if cohort['status'] != 'complete_failure_free':
        raise ValueError('No complete cohort')
    costs = cost_model(data)
    fits = [journal.load(name + '/complete')['value'] | {'name': name}
            for name in cohort['fit_names'] if '/screened/' not in name]
    for fit in fits:
        require_synthetic(data, fit['seed'])
        if fit['fixture'] != data.specification():
            raise ValueError('Utility data identity differs')
    total_budget = sum(costs.utility(width(fit['selected_state'])) for fit in fits)
    if journal.total + total_budget > journal.cap:
        # A durable rejected utility stage makes later subset execution impossible.
        journal.begin_stage('utility/reservation', {'full_cohort_reservation': total_budget})
        exc = RuntimeError('Complete utility reservation unavailable; no subset/replacement')
        _fail_stage_preserving(journal, exc)
        raise exc
    records = [_utility_model(data, journal, costs, fit, cohort['feasibility_passed']) for fit in fits]
    required = [name + '/complete' for name in cohort['fit_names']]
    required += ['cohort/fitting_complete']
    required += [f'utility/{fit["arm"]}/{fit["seed"]}/complete' for fit in fits]
    journal.complete(required)
    return records


def _utility_model(data, journal, costs, fit, feasibility_passed):
    seed = fit['seed']; selected = fit['selected_state']; h = width(selected)
    budget = costs.utility(h)
    prefix = f'utility/{fit["arm"]}/{seed}'
    context = {'selected': selected, 'continuation': None, 'deleted': None, 'endpoints': []}
    work = 0
    journal.begin_stage(prefix, {'fit': fit['name'], 'unit_ids': [int(x) for x in selected['ids']],
                                'full_reservation': budget})
    try:
        def call(label, bound, fn):
            nonlocal work
            request = {'operation': label, 'seed': seed}
            if label == 'continuation_development' or label.endswith(('/immediate', '/recovered')):
                request.update(partition='development', row_order='fixture_native_order')
            value = journal.call(prefix + '/' + label, int(bound), request,
                                 lambda progress: (fn(progress), int(bound)), state_provider=lambda: context)
            work += int(bound)
            return value
        streams = {e: call(f'stream/{e}', costs.stream(),
                           lambda progress, e=e: num.batches(seed, e, len(data.y), 128)) for e in (120, 121)}
        def copy_continuation(progress):
            context['continuation'] = num.clone(selected)
            return context['continuation']
        call('continuation_copy', costs.copy_state(h, h), copy_continuation)
        def refit(state, label):
            for e in (120, 121):
                def train(progress, e=e):
                    completed = costs.epoch_preamble(width(state))
                    def done(size):
                        nonlocal completed
                        completed += costs.train_batch(width(state), int(size)); progress(completed)
                    return num.train_epoch(state, data.x, data.y, streams[e], lr=.003, clip=5., progress=done)
                call(label + f'/epoch/{e}', costs.epoch(width(state)), train)
        refit(context['continuation'], 'continuation')
        continuation = call('continuation_development', costs.evaluate(h, len(data.dev_y), accuracy=False),
                            lambda progress: num.gate(context['continuation'], data.dev_x, data.dev_y))
        for j in range(h):
            def remove(progress, j=j):
                context['deleted'] = num.remove(selected, [j])
                return context['deleted']
            call(f'unit/{j}/remove', costs.copy_state(h, h - 1), remove)
            immediate = call(f'unit/{j}/immediate', costs.evaluate(h - 1, len(data.dev_y), accuracy=False),
                             lambda progress: num.gate(context['deleted'], data.dev_x, data.dev_y))
            refit(context['deleted'], f'unit/{j}/recovery')
            recovered = call(f'unit/{j}/recovered', costs.evaluate(h - 1, len(data.dev_y), accuracy=False),
                             lambda progress: num.gate(context['deleted'], data.dev_x, data.dev_y))
            context['endpoints'].append({'immediate': immediate['ce'], 'recovered': recovered['ce']})
        def bookkeeping(progress):
            units = []
            for j, endpoint in enumerate(context['endpoints']):
                a = endpoint['immediate'] - fit['development']['ce']
                b = endpoint['recovered'] - continuation['ce']
                if not math.isfinite(a) or not math.isfinite(b):
                    raise FloatingPointError('Nonfinite unit utility')
                units.append({'id': int(selected['ids'][j]), 'born': int(selected['born'][j]),
                              'immediate_delta': a, 'recovered_delta': b})
            return units
        units = call('endpoint_bookkeeping', costs.utility_bookkeeping(h), bookkeeping)
        record = {'fit': fit['name'], 'units': units, 'absolute_recovery_epochs': [120, 121],
                  'feasibility_passed': feasibility_passed, 'work': work,
                  'complete_unit_count': h, 'reserved_upper': budget}
        if work > budget:
            raise RuntimeError('Utility operation map exceeded full reservation')
        journal.call(prefix + '/complete', 0, {'instrumentation': 'utility_terminal_receipt'},
                     lambda progress: (record, 0), state_provider=lambda: context)
        journal.finish_stage(prefix, prefix + '/complete')
        return record
    except BaseException as exc:
        _fail_stage_preserving(journal, exc, lambda: context)
        raise
