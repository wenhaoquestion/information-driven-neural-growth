"""Independent saved-state equations and observed-factor identities for E13.

No learner, RNG, SVD, QR, numerical kernel or selector is replayed. Audit
arithmetic runs inside the sole target and is separate from its operation proxy.
"""
import math
import numpy as np
from journal_reader import need, equal
from numerical_audit import materialize, same, forward
from factor_audit import check_proposal
from frozen_costs import Costs


def exact_state(a, b, label):
    need(set(a) == set(b), label + ' fields')
    for group in ('p', 'm', 'v', 'age'):
        need(set(a[group]) == set(b[group]), label + ' group fields')
        for key in ('w', 'b', 'v', 'c'):
            x, y = a[group][key], b[group][key]
            need(x.dtype == y.dtype and x.shape == y.shape and np.array_equal(x, y),
                 label + '/' + group + '/' + key)
    for key in ('ids', 'born'):
        x, y = a[key], b[key]
        need(x.dtype == y.dtype and x.shape == y.shape and np.array_equal(x, y), label + '/' + key)
    for key in ('step', 'next_id'):
        need(type(a[key]) == type(b[key]) and a[key] == b[key], label + '/' + key)


def close(a, b, label):
    need(math.isfinite(float(a)) and math.isfinite(float(b)) and
         math.isclose(float(a), float(b), rel_tol=1e-13, abs_tol=1e-14), label)


def update_equations(raw, before, after, data, ids, actual_value):
    """Check one saved update with coordinate ages; return clipping diagnostics."""
    s, target = materialize(raw, before), materialize(raw, after)
    x, y = data.x[ids], data.y[ids]
    hidden, residual, _, _ = forward(s, x, y)
    residual[np.arange(len(y)), y] -= 1
    residual /= len(y)
    dh = (residual @ s['p']['v'].T) * (1 - hidden * hidden)
    grads = dict(w=x.T @ dh, b=dh.sum(0), v=hidden.T @ residual, c=residual.sum(0))
    norm = float(np.sqrt(sum(np.sum(grads[k] * grads[k]) for k in ('w', 'b', 'v', 'c'))))
    need(math.isfinite(norm), 'independent gradient norm finite')
    mult = min(1., 5. / max(norm, 1e-300))
    for k in ('w', 'b', 'v', 'c'):
        grad = grads[k] * mult
        m = .9 * s['m'][k] + .1 * grad
        v = .999 * s['v'][k] + (.001 * grad) * grad
        age = s['age'][k] + 1
        p = s['p'][k] - (.003 * (m / (1 - .9**age))) / (np.sqrt(v / (1 - .999**age)) + 1e-8)
        for group, value in (('p', p), ('m', m), ('v', v), ('age', age)):
            same(value, target[group][k], group + '/' + k)
    need(target['step'] == s['step'] + 1 and target['next_id'] == s['next_id'], 'step/next_id audit')
    for k in ('ids', 'born'):
        need(np.array_equal(s[k], target[k]), 'update identity audit')
    equal(actual_value, [1, int(mult < 1.)])
    return dict(gradient_norm=norm, clip_multiplier=mult, clipped=bool(mult < 1.))


def audit(raw, parsed, fit, terminal, returned, data, plan):
    initial = materialize(raw, fit['initial_state'])
    shapes = dict(w=(6, 8), b=(8,), v=(8, 6), c=(6,))
    for group in ('p', 'm', 'v', 'age'):
        for key, shape in shapes.items():
            a = initial[group][key]
            need(a.shape == shape and a.dtype == (np.int64 if group == 'age' else np.float64)
                 and np.isfinite(a).all(), 'initial shape/dtype/finite')
            if group != 'p' or key in ('b', 'c'):
                need(not np.any(a), 'initial optimizer/bias zero')
    need(initial['step'] == 0 and initial['next_id'] == 8, 'initial metadata')
    for key in ('ids', 'born'):
        need(initial[key].dtype == np.int64 and initial[key].shape == (8,), 'initial identity geometry')
    need(np.array_equal(initial['ids'], np.arange(8, dtype=np.int64)) and not np.any(initial['born']),
         'initial stable identities')
    # Initial random values are observed, finite and shape checked. Their RNG
    # provenance remains source-only; this audit deliberately does not redraw.
    events = terminal['events']
    need(len(events) == 6 and [e['end_epoch'] for e in events] == [20, 40, 60, 80, 100, 120],
         'six opportunity order')
    actions = [e['action'] for e in events]
    paths = [p for p in plan['width_paths'] if p['actions'] == actions]
    need(len(paths) == 1, 'unique literal width path')
    path = paths[0]
    event_map = {e['end_epoch']: e for e in events}
    projections = {e['end_epoch']: e for e in path['admission_projections']}
    streams = {s['epoch']: raw.array(s['indices']) for s in fit['streams']}
    need(sorted(streams) == list(range(120)), '120 distinct shared epoch streams')
    for stream in streams.values():
        need(stream.dtype == np.int64 and stream.shape == (4,)
             and np.array_equal(np.sort(stream), np.arange(4)), 'full single-batch epoch permutation')
    update_rows, decisions, growths, deletions, clones, selections, gate_rows, factor_checks = ([] for _ in range(8))
    admission_checks = []
    main_epochs, paired_epochs = [], {}
    parameters = spent = extra_used = 0
    largest = 8
    current_end = chosen_index = before_edit = proposal_value = None
    pending_gates = []
    costs = Costs(d=6, c=6, n=4, g=2, v=2)
    for pos, row in enumerate(parsed['calls']):
        req, before, after, value = row['core']['request'], row['before'], row['output']['state'], row['output']['value']
        cat = req.get('category', '')
        spent += row['receipt']['actual_charge']
        if cat == 'opportunity_decision':
            current_end = req['end_epoch']
            state = materialize(raw, before['current'])
            h = len(state['ids'])
            growth = current_end in (20, 60, 100)
            eligible = [i for i, born in enumerate(state['born']) if current_end // 5 - int(born) >= 2]
            k = min(4, 5, 48 - h)
            expected = dict(kind='grow' if growth else 'delete', amount=k if growth else 1,
                hp=h+k if growth else h-1, legal=(k > 0 and k <= 6) if growth else (h > 4 and bool(eligible)))
            equal(value, expected)
            equal(before, after)
            need(expected['legal'], 'all E13 opportunity geometries legal')
            extra_used += costs.decision(h)
            hp, kind = expected['hp'], expected['kind']
            extra = costs.contest_extra(h, hp, kind)
            w = max(h, hp)
            full = (2 * (costs.epoch(h) + costs.stream()) + extra + costs.checkpoint(w)
                    + costs.candidate_tail(w, current_end, max(largest, w)))
            future = sum(q > current_end for q in (20, 40, 60, 80, 100, 120)) * costs.decision(48)
            admitted = spent + full <= 4607108 and extra_used + extra + future <= 600927
            observed_projection = dict(end_epoch=current_end, kind=kind, width_before=h, proposed_width=hp,
                admitted=admitted, spent_after_decision=spent, reservation=full,
                projected_total=spent+full, projected_extra=extra_used+extra+future)
            equal(observed_projection, projections[current_end])
            event = event_map[current_end]
            for key, expected_value in dict(kind=kind, event_clock=current_end//5, width_before=h,
                    proposed_width=hp, admitted=admitted, predecision_spent=spent, reservation=full,
                    total_cap=4607108, extra_cap=600927).items():
                equal(event[key], expected_value)
            if admitted:
                extra_used += extra
                paired_epochs[current_end] = []
            else:
                need(current_end == 120 and kind == 'delete' and h == 20
                     and observed_projection['projected_extra'] == 602814, 'only lawful final deletion refusal')
                equal([event['action'], event['width_after']], ['continue', h])
            admission_checks.append(observed_projection)
            decisions.append(dict(end=current_end, **expected))
            pending_gates, before_edit, chosen_index, proposal_value = [], None, None, None
        elif cat.startswith('train_'):
            branch, ep = cat[len('train_'):], req['epoch']
            if branch in ('ordinary', 'ordinary_after_refusal'):
                old, new = before['current'], after['current']
                equal(before['alternatives'], after['alternatives'])
                main_epochs.append(ep)
                if branch == 'ordinary_after_refusal':
                    need(current_end == 120 and not event_map[current_end]['admitted'], 'refused final branch only')
            else:
                need(branch in ('continue', 'grow', 'delete') and current_end in paired_epochs, 'known paired branch')
                slot = 1 if branch == 'continue' else 0
                need(len(before['alternatives']) == len(after['alternatives']) == 2, 'both physical branches retained')
                old, new = before['alternatives'][slot], after['alternatives'][slot]
                equal(before['current'], after['current'])
                equal(before['alternatives'][1-slot], after['alternatives'][1-slot])
                paired_epochs[current_end].append((branch, ep))
            equal(before['best'], after['best'])
            need(old['step'] == ep and new['step'] == ep+1, 'absolute branch epoch')
            need(req['width'] == len(raw.array(old['ids'])), 'actual branch width')
            clip = update_equations(raw, old, new, data, streams[ep], value)
            count = sum(raw.array(x).size for x in old['p'].values())
            need(count == 13 * req['width'] + 6, 'actual parameter geometry')
            parameters += count
            update_rows.append(dict(epoch=ep, branch=branch, width=req['width'], parameters=count, **clip))
        elif cat == 'residual_svd_qr_proposal':
            need(current_end in (20, 60, 100) and event_map[current_end]['admitted'], 'admitted growth proposal')
            equal(req['event'], current_end//5)
            factor_checks.append(check_proposal(raw, before['current'], value, data, current_end//5, 4))
            equal(before, after)
            proposal_value, before_edit = value, before['current']
        elif cat == 'growth_copy':
            need(proposal_value is not None and before_edit is not None, 'observed proposal precedes growth')
            equal(before['current'], before_edit)
            source, grown = materialize(raw, before_edit), materialize(raw, value)
            out = raw.array(proposal_value[0])
            need(out.shape == (4, 6) and out.dtype == np.float64, 'growth direction geometry')
            expected = materialize(raw, before_edit)
            for group in ('p', 'm', 'v', 'age'):
                for key, shape, axis in (('w', (6, 4), 1), ('b', (4,), 0), ('v', (4, 6), 0)):
                    extra = out if group == 'p' and key == 'v' else np.zeros(shape, dtype=source[group][key].dtype)
                    expected[group][key] = np.concatenate([source[group][key], extra], axis=axis)
            expected['ids'] = np.concatenate([source['ids'], np.arange(source['next_id'], source['next_id']+4, dtype=np.int64)])
            expected['born'] = np.concatenate([source['born'], np.full(4, current_end//5, dtype=np.int64)])
            expected['next_id'] += 4
            exact_state(grown, expected, 'full physical growth and initialized new blocks')
            equal(after, dict(current=before['current'], best=before['best'], alternatives=before['alternatives']+[value]))
            growths.append(dict(end=current_end, before_width=len(source['ids']), after_width=len(grown['ids']),
                new_ids=grown['ids'][-4:].tolist(), born_clock=current_end//5, step=source['step'],
                new_coordinate_ages_zero=True, survivor_arrays_exact=True, observed_directions_consumed=True))
        elif cat == 'all_row_deletion_norms':
            need(current_end in (40, 80, 120) and event_map[current_end]['admitted'], 'admitted deletion norms')
            before_edit = before['current']
            state = materialize(raw, before_edit)
            observed = raw.array(value)
            same(observed, np.sum(state['p']['v'] * state['p']['v'], axis=1), 'physical outgoing squared row norms')
            eligible = [i for i, born in enumerate(state['born']) if current_end//5-int(born) >= 2]
            need(bool(eligible), 'deletion probation eligibility')
            chosen_index = min(eligible, key=lambda i: (float(observed[i]), int(state['ids'][i])))
            equal(before, after)
        elif cat == 'deletion_copy':
            need(before_edit is not None and chosen_index is not None, 'norm precedes physical deletion')
            equal(before['current'], before_edit)
            source, deleted = materialize(raw, before_edit), materialize(raw, value)
            keep = [i for i in range(len(source['ids'])) if i != chosen_index]
            expected = {k: ({q: np.take(x, keep, axis=1 if q == 'w' else 0) if q != 'c' else x.copy()
                for q, x in v.items()} if k in ('p', 'm', 'v', 'age') else
                np.take(v, keep) if k in ('ids', 'born') else v) for k, v in source.items()}
            exact_state(deleted, expected, 'full physical deletion')
            equal(after, dict(current=before['current'], best=before['best'], alternatives=before['alternatives']+[value]))
            deletions.append(dict(end=current_end, deleted_stable_id=int(source['ids'][chosen_index]),
                physical_index=chosen_index, before_width=len(source['ids']), after_width=len(deleted['ids']), step=source['step']))
        elif cat == 'continuation_copy':
            exact_state(materialize(raw, value), materialize(raw, before['current']), 'full continuation clone')
            equal(after, dict(current=before['current'], best=before['best'], alternatives=before['alternatives']+[value]))
            need(len(after['alternatives']) == 2, 'challenger then continuation copy order')
            clones.append(current_end)
        elif cat == 'candidate_final_gate':
            index = len(pending_gates)
            need(index < 2, 'exactly two paired gates')
            state_ref = before['alternatives'][1-index]
            state = materialize(raw, state_ref)
            _, _, losses, _ = forward(state, data.gate_x, data.gate_y)
            same(losses, raw.array(value['losses']), 'independent paired gate losses')
            observed = float(raw.array(value['losses']).mean())
            need(observed == value['ce'], 'paired gate raw mean')
            need(req['width'] == len(state['ids']) and state['step'] == current_end, 'paired final epoch/width')
            equal(before, after)
            pending_gates.append(dict(kind='continue' if index == 0 else event_map[current_end]['kind'],
                state=state_ref, width=len(state['ids']), order=index, losses=value['losses'], ce=observed))
            gate_rows.append(dict(end=current_end, branch=pending_gates[-1]['kind'], ce=observed))
        elif cat == 'paired_selection':
            need(len(pending_gates) == 2, 'gates precede paired selection')
            continuation, challenger = pending_gates
            gain = raw.array(continuation['losses']) - raw.array(challenger['losses'])
            mean = float(np.sum(gain)/len(gain))
            se = float(np.sqrt(np.sum((gain-mean)**2)/(len(gain)-1))/np.sqrt(len(gain)))
            eligible = mean > .002 + .5*se if challenger['kind'] == 'grow' else -mean <= .002
            continuation.update(mean_gain=0., empirical_se=0., eligible=True, score=continuation['ce']+.001*continuation['width'])
            challenger.update(mean_gain=mean, empirical_se=se, eligible=bool(eligible), score=challenger['ce']+.001*challenger['width'])
            winner = min([continuation]+([challenger] if eligible else []), key=lambda r: (r['score'], r['width'], r['order']))
            need(set(value) == set(winner), 'full paired result fields')
            for key in ('mean_gain', 'empirical_se', 'score'):
                close(value[key], winner[key], 'paired '+key)
            for key in set(winner)-{'mean_gain', 'empirical_se', 'score'}:
                equal(value[key], winner[key])
            equal(before, after)
            equal(parsed['calls'][pos+1]['before'], dict(current=value['state'], best=after['best'], alternatives=[]))
            event = event_map[current_end]
            equal([event['action'], event['width_after']], [winner['kind'], winner['width']])
            close(event['paired_mean_gain'], mean, 'event paired gain')
            close(event['paired_se'], se, 'event paired SE')
            selections.append(dict(end=current_end, selected_kind=winner['kind'], selected_order=winner['order'],
                continuation_ce=continuation['ce'], challenger_ce=challenger['ce'], paired_mean_gain=mean,
                empirical_se=se, eligible=bool(eligible), continuation_score=continuation['score'], challenger_score=challenger['score'],
                exact_score_tie=continuation['score']==challenger['score'], after_width=winner['width'], alternatives_cleared=True))
        elif cat == 'checkpoint':
            largest = max(largest, len(raw.array(before['current']['ids'])))
    admitted = sum(e['admitted'] for e in events)
    need(len(update_rows) == path['actual_training_epochs'] and len(growths) == len(factor_checks) == 3
         and len(deletions) == path['admitted_deletion_contests']
         and len(clones) == len(selections) == admitted and len(gate_rows) == 2*admitted,
         'actual path branch operation counts')
    excluded = {ep for end in paired_epochs for ep in (end-2, end-1)}
    need(main_epochs == [e for e in range(120) if e not in excluded], 'ordinary/refused main epochs')
    for end, actual in paired_epochs.items():
        kind = event_map[end]['kind']
        equal(actual, [('continue', end-2), ('continue', end-1), (kind, end-2), (kind, end-1)])
    need([x['epoch'] for x in fit['checkpoints']] == list(range(0, 121, 5)), '25 actual checkpoint epochs')
    gate = []
    for cp, rec in zip(fit['checkpoints'], terminal['history']):
        state = materialize(raw, cp['state'])
        need(state['step'] == cp['epoch'], 'checkpoint step')
        _, _, losses, correct = forward(state, data.gate_x, data.gate_y)
        same(losses, raw.array(cp['gate_losses']), 'checkpoint gate losses')
        need(np.array_equal(correct, raw.array(cp['gate_correct'])), 'checkpoint correctness')
        observed = float(raw.array(cp['gate_losses']).mean())
        need(observed == rec['ce'] and float(raw.array(cp['gate_correct']).mean()) == rec['accuracy'], 'checkpoint reductions')
        gate.append(observed)
    best = min(range(25), key=lambda i: gate[i])
    epoch = fit['checkpoints'][best]['epoch']
    equal(fit['selected_state'], fit['checkpoints'][best]['state'])
    need(epoch == fit['selected_epoch'] == terminal['selected_epoch'] == returned.selected_epoch, 'earliest observed gate minimum')
    selected = materialize(raw, fit['selected_state'])
    exact_state(returned.selected_state, selected, 'returned full selected state')
    need(returned.terminal_step == fit['terminal_state']['step'] == 120, 'main terminal step 120')
    need(returned.history == terminal['history'] and returned.events == events, 'returned full history/events')
    _, _, losses, correct = forward(selected, data.dev_x, data.dev_y)
    same(losses, raw.array(fit['development']['losses']), 'development raw losses')
    need(np.array_equal(correct, raw.array(fit['development']['correct'])), 'development correctness')
    same(returned.development['losses'], raw.array(fit['development']['losses']), 'returned development losses')
    need(np.array_equal(returned.development['correct'], raw.array(fit['development']['correct'])), 'returned development correct')
    need(returned.development['ce'] == float(raw.array(fit['development']['losses']).mean())
         and returned.development['accuracy'] == float(raw.array(fit['development']['correct']).mean()), 'development reductions')
    selected_width = len(selected['ids'])
    options = [x for x in path['selected_width_variants'] if x['selected_width'] == selected_width]
    need(len(options) == 1 and parameters == path['parameter_updates']
         and returned.work == parsed['total'] == spent == options[0]['proxy'], 'actual path parameter/proxy accounting')
    need(extra_used == path['extra_used'] and largest == path['largest_checkpoint_width'], 'actual path extra/largest accounting')
    terminal_width = len(raw.array(fit['terminal_state']['ids']))
    need(terminal_width == path['terminal_width'], 'actual terminal width')
    need(path['metric_forward_checks'] == 26+len(gate_rows), 'metric-only forward count')
    return dict(independent_gradient_adam_checks=len(update_rows), parameter_updates=parameters,
        independent_forward_checks=26+len(gate_rows), proposal_residual_forward_checks=len(factor_checks),
        actual_main_epochs=120, unique_epoch_streams=120, physical_growths=growths, physical_deletions=deletions,
        factor_checks=factor_checks, continuation_clones=clones, paired_selections=selections,
        selected_growth_edits=actions.count('grow'), selected_deletion_edits=actions.count('delete'), width_path=actions,
        selected_width=selected_width, terminal_width=terminal_width, selected_epoch=epoch, terminal_step=120,
        exact_full_state_restoration=True, minimum_tie_count=sum(x == gate[best] for x in gate),
        actual_minimum_tie_covered=sum(x == gate[best] for x in gate)>1,
        exact_selection_score_ties=sum(x['exact_score_tie'] for x in selections),
        observed_clipped_batches=sum(x['clipped'] for x in update_rows), clipping_checks=update_rows,
        admitted_growth_contests=len(growths), admitted_deletion_contests=len(deletions), structure_refusals=6-admitted,
        admission_checks=admission_checks, proxy=returned.work, initial_rng_replayed=False,
        initial_rng_provenance='source-only; observed arrays checked for shapes, dtypes, finite values and required zeros',
        tolerance=dict(rtol=1e-13, atol=1e-14), audit_arithmetic_separately_charged=True,
        update_width_sequence=[x['width'] for x in update_rows])
