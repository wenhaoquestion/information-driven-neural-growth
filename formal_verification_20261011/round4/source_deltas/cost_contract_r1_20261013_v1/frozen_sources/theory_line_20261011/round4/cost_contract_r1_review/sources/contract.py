"""R04-E02-R1 single-challenger COST contract, never a learner.

Only standard-library integers, scalar metadata and hypothetical decision flags.
This module must not import numerical learner code, load data/model arrays, or
use saved winning actions. Costs are the declared proxy, not hardware FLOPs.
"""
from dataclasses import dataclass, field
from fractions import Fraction
import math

D, C, N, G, V, BATCH, EPOCHS = 36, 6, 3102, 662, 671, 128, 120
EVENT_ENDS = (20, 40, 60, 80, 100, 120)
MIN_H, MAX_H = 4, 48
SCHEDULE = 'constant'


def parameters(h):
    return (D + 1 + C) * h + C


def forward_cost(h, n):
    """Scalar formula only; this function does not evaluate a model."""
    return n * (2 * (D * h + h * C) + 5 * h + 5 * C)


def ce(n):
    return n * (4 * C + 3)


def copy_cost(h, hp):
    # Inherited deepcopy/resize proxy including the two scalar state entries.
    return 4 * ((32 * parameters(h) + 16 * h) +
                (32 * parameters(hp) + 16 * hp)) // 8 + 16


def state_check(h):
    # p/m/v finite, age nonnegative; ID/birth/scalar metadata checks.
    return 8 * parameters(h) + 8 * h + 80


def epoch_cost(h):
    """Inherited epoch formula + explicit shared finite-check allowance."""
    nb = (N + BATCH - 1) // BATCH
    inherited = 3 * forward_cost(h, N) + 30 * nb * parameters(h) + 4 * N
    checks = 2 * N * (h + 2 * C) + nb * (2 * parameters(h) + state_check(h) + 12)
    return inherited + checks


def stream_epoch():
    # Original permutation/copy/rate proxy, plus scalar loop/budget-control work.
    return 5 * N + (1 if SCHEDULE == 'constant' else 12) + 64


def gate_checks(h, n):
    # Hidden/logit/probability/loss finite checks + scalar returned statistics.
    return 2 * n * (h + 2 * C + 1) + 12


def gate(h):
    return forward_cost(h, G) + ce(G) + G + 1 + gate_checks(h, G)


def checkpoint(h):
    # One shared forward for CE + accuracy, identical in all arms.
    return (forward_cost(h, G) + ce(G) + G * (C + 2) + 5 +
            gate_checks(h, G) + copy_cost(h, h))


def development(h):
    # Same generic shared-forward optimization as checkpoint, for every arm.
    return forward_cost(h, V) + ce(V) + V * (C + 2) + 3 + gate_checks(h, V)


def output_cost(h):
    return copy_cost(h, h) + state_check(h) + development(h)


def initialization(h):
    # Common per-fit input validation; preprocessing/discovery remain separate.
    validation = 2 * (N + G + V) * (D + 3) + 64
    return 8 * parameters(h) + state_check(h) + validation


def fixed_cost(h):
    return (initialization(h) + EPOCHS * (epoch_cost(h) + stream_epoch()) +
            25 * checkpoint(h) + output_cost(h))


def decision_cost(h):
    # Slot/legal/eligibility scan and all O(1) shape-bound/budget arithmetic.
    return 512 + 6 * h


def proposal_cost(h, hp, kind):
    if kind == 'grow':
        k = hp - h
        inherited = forward_cost(h, N) + 2 * N * D * C + 10 * C * C * D + 4 * C * k * k
        # Retain inherited QR/random draws even though SVD directions are used.
        # Add scale/norm operations and finite checks omitted by old proxy.
        extras = (8 * C * k + 2 * h * C + 2 * h + 12 +
                  2 * (N * (h + 2 * C) + C * D + C * C + C + 2 * k * C + h) + 8 + state_check(h))
        return inherited + extras
    if kind == 'delete':
        # Squared outgoing norms, their finite checks, linear min/stable-ID ties.
        # Eligibility metadata scan is already in decision_cost, not repeated.
        return 2 * h * C + 6 * h + 8 + state_check(h)
    raise ValueError(kind)


def contest_extra(h, hp, kind):
    # Above the two epochs continuation would run anyway. Both branch states
    # are copied/checked; no candidate-initial or midpoint gate evaluation.
    return (2 * epoch_cost(hp) + copy_cost(h, h) + copy_cost(h, hp) +
            state_check(h) + state_check(hp) + proposal_cost(h, hp, kind) +
            gate(h) + gate(hp) + 2 * (6 * G + 14) + 3)


def remaining_decision_bound(after_epoch):
    return sum(end > after_epoch for end in EVENT_ENDS) * decision_cost(MAX_H)


def tail_bound(h, after_epoch, largest_possible_selected_h):
    """Full continuation-only tail plus all future opportunity checks/output.

    Future edits need a fresh reservation that replaces this continuation-only
    bound. No permission to omit epochs or restrict checkpoint selection.
    """
    assert after_epoch % 5 == 0
    remaining = EPOCHS - after_epoch
    return (remaining * (epoch_cost(h) + stream_epoch()) +
            (remaining // 5) * checkpoint(h) +
            output_cost(largest_possible_selected_h) + remaining_decision_bound(after_epoch))


def challenger_shape(slot, event, units):
    """Pre-reservation metadata-only legality and shape; never computes norms."""
    h = len(units)
    if slot % 2 == 0:
        k = min(4, C - 1, MAX_H - h)
        return ('grow', k, None) if k > 0 else None
    if h <= MIN_H or not any(event - u['born'] >= 2 for u in units):
        return None
    return 'delete', 1, None


def choose_challenger(slot, event, units):
    """Executable pre-contest rule over current scalar metadata only.

    After metadata legality and budget admission, the future caller computes
    every current pre-refit outgoing-row norm2 in float64 as (V * V).sum(axis=1)
    in stored row order. Validate every computed row before eligibility filtering;
    ties use stable IDs. No future loss or winner information enters this rule.
    """
    h = len(units)
    if slot % 2 == 0:
        k = min(4, C - 1, MAX_H - h)
        return ('grow', k, None) if k > 0 else None
    if h <= MIN_H:
        return None
    if not all(math.isfinite(u['norm2']) and u['norm2'] >= 0 for u in units):
        raise FloatingPointError('Nonfinite/negative outgoing squared norm')
    eligible = [u for u in units if event - u['born'] >= 2]
    if not eligible:
        return None
    unit = min(eligible, key=lambda u: (u['norm2'], u['id']))
    return 'delete', 1, unit['id']


def accept_challenger(kind, h, hp, continuation_ce, challenger_ce,
                      paired_mean_gain, paired_se):
    """Post-fit selection over caller-supplied paired float64 loss statistics.

    On identically ordered gate rows, the future caller uses gain = base - loss,
    float(gain.mean()), float(gain.std(ddof=1) / sqrt(len(gain))) in the inherited
    NumPy subtraction/reduction order. Independent CE means are for score only.
    This scalar interface neither computes gate losses nor reconstructs gain.
    """
    if not all(math.isfinite(x) for x in (continuation_ce, challenger_ce,
                                        paired_mean_gain, paired_se)) or paired_se < 0:
        raise FloatingPointError('Invalid gate selection statistic')
    eligible = paired_mean_gain > .002 + .5 * paired_se if kind == 'grow' else -paired_mean_gain <= .002
    if not eligible:
        return False
    return (challenger_ce + .001 * hp, hp, 1) < (continuation_ce + .001 * h, h, 0)


def affordable(spent, full_reservation, cap, extra_used, new_extra, future_decisions, extra_cap):
    return spent + full_reservation <= cap and extra_used + new_extra + future_decisions <= extra_cap


@dataclass
class Ledger:
    cap: int
    by_category: dict = field(default_factory=dict)
    reservations: list = field(default_factory=list)
    failure: dict | None = None

    @property
    def total(self):
        return sum(self.by_category.values())

    def add(self, category, cost):
        assert self.failure is None and isinstance(cost, int) and cost >= 0
        assert self.total + cost <= self.cap
        self.by_category[category] = self.by_category.get(category, 0) + cost

    def fail(self, operation, reserved, completed_within_operation):
        """Scalar partial-call contract: stop; residual is unknown, never zero."""
        assert 0 <= completed_within_operation <= reserved
        assert self.total + reserved <= self.cap
        self.add('failed_operation_completed_lower_bound', completed_within_operation)
        self.failure = {'operation': operation, 'completed_lower_bound': self.total,
                        'unmetered_inflight_work': 'unknown',
                        'remaining_declared_proxy_reservation_upper': reserved - completed_within_operation,
                        'conservative_charged_total': self.total + reserved - completed_within_operation,
                        'automatic_retry': False, 'complete_case_claim': False}


def simulate(outcome_flags):
    """Project scalar costs for one hypothetical acceptance history.

    Flags are scenario inputs, NOT a decision rule or fitted winner labels.
    norm2=1 is an explicit hypothetical tie case. Output width choice is not
    supplied by outcomes: all 25 checkpoint choices are reported separately.
    """
    assert len(outcome_flags) == 6 and all(type(x) is bool for x in outcome_flags)
    reference = fixed_cost(16)
    cap = 115 * reference // 100
    extra_cap = 15 * reference // 100
    ledger = Ledger(cap)
    units = [dict(id=i, born=0, norm2=1.) for i in range(8)]
    next_id, largest_h, extra_used = 8, 8, 0
    ledger.add('initialization_validation', initialization(8))
    ledger.add('checkpoints', checkpoint(8))
    checkpoints = {0: 8}
    assert ledger.total + tail_bound(8, 0, 8) <= cap
    events = []
    e = 0
    while e < EPOCHS:
        h = len(units)
        if e + 2 in EVENT_ENDS:
            slot = EVENT_ENDS.index(e + 2)
            event = (e + 2) // 5  # original absolute 5-epoch probation clock
            dc = decision_cost(h)
            ledger.add('decision_detector', dc)
            extra_used += dc
            choice = challenger_shape(slot, event, units)
            hp = h + (choice[1] if choice and choice[0] == 'grow' else -1) if choice else h
            extra = contest_extra(h, hp, choice[0]) if choice else 0
            w = max(h, hp)
            reservation = (2 * (epoch_cost(h) + stream_epoch()) + extra + checkpoint(w) +
                           tail_bound(w, e + 2, max(largest_h, w)))
            extra_reservation = extra_used + extra + remaining_decision_bound(e + 2)
            permitted = bool(choice and affordable(ledger.total, reservation, cap, extra_used, extra, remaining_decision_bound(e + 2), extra_cap))
            record = {'slot': slot, 'end_epoch': e + 2, 'event_clock': event, 'width_before': h,
                      'proposed_width': hp, 'choice': choice,
                      'budget_permitted': permitted, 'hypothetical_acceptance_input': outcome_flags[slot],
                      'total_if_reserved_with_tail': ledger.total + reservation,
                      'extra_if_reserved_with_future_checks': extra_reservation,
                      'total_cap': cap, 'extra_cap': extra_cap,
                      'hypothetical_outcome_used_only_after_reservation': True}
            if permitted:
                choice = choose_challenger(slot, event, units)
                record['choice'] = choice
                ledger.add('proposal_or_deletion_norm', proposal_cost(h, hp, choice[0]))
                ledger.add('structure_copy_and_checks', copy_cost(h, h) + copy_cost(h, hp) + state_check(h) + state_check(hp))
                ledger.add('epoch_streams', 2 * stream_epoch())
                ledger.add('ordinary_and_continuation_training', 2 * epoch_cost(h))
                ledger.add('challenger_training', 2 * epoch_cost(hp))
                ledger.add('candidate_final_gates', gate(h) + gate(hp))
                ledger.add('candidate_selection', 2 * (6 * G + 14) + 3)
                extra_used += extra
                if outcome_flags[slot]:
                    if choice[0] == 'grow':
                        units += [dict(id=j, born=event, norm2=1.) for j in range(next_id, next_id + choice[1])]
                        next_id += choice[1]
                    else:
                        units = [u for u in units if u['id'] != choice[2]]
                    record['adopted'] = choice[0]
                else:
                    record['adopted'] = 'continue'
            else:
                ledger.add('epoch_streams', 2 * stream_epoch())
                ledger.add('ordinary_and_continuation_training', 2 * epoch_cost(h))
                record['adopted'] = 'continue'
                record['skip_reason'] = 'illegal' if not choice else (
                    'total_tail_budget' if ledger.total - 2 * (epoch_cost(h) + stream_epoch()) + reservation > cap
                    else 'extra_contest_budget')
            e += 2
            h = len(units)
            largest_h = max(largest_h, h)
            ledger.add('checkpoints', checkpoint(h))
            checkpoints[e] = h
            record.update(width_after=h, executed_total_before_output=ledger.total, extra_used=extra_used)
            events.append(record)
        else:
            ledger.add('epoch_streams', stream_epoch())
            ledger.add('ordinary_and_continuation_training', epoch_cost(h))
            e += 1
            if e % 5 == 0:
                ledger.add('checkpoints', checkpoint(h))
                checkpoints[e] = h
    assert len(checkpoints) == 25 and extra_used <= extra_cap
    options = []
    for epoch, h in checkpoints.items():
        total = ledger.total + output_cost(h)
        scratch = fixed_cost(h)
        assert total <= cap
        options.append({'selected_epoch': epoch, 'selected_width': h,
                        'projected_complete_fit_work': total, 'matched_scratch_work': scratch,
                        'ratio': float(Fraction(total, scratch)), 'passes_cost_only': 100 * total <= 115 * scratch})
    return {'flags': list(outcome_flags), 'events': events, 'checkpoint_widths': checkpoints,
            'terminal_width': len(units), 'retained_ids': [u['id'] for u in units],
            'next_id': next_id, 'executed_projected_before_output': ledger.total,
            'projected_ledger_before_output': ledger.by_category,
            'extra_used': extra_used, 'extra_cap': extra_cap, 'total_cap': cap,
            'selected_checkpoint_options': options,
            'quality_or_realized_trajectory_claim': False}
