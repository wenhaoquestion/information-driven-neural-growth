"""Standard-library shape checks; run only in the root's coordinated lease."""
from dataclasses import replace
from itertools import product
from pathlib import Path
import json
import os
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from costs import Costs, scan, VERSION


class CostTests(unittest.TestCase):
    def test_state_geometry_and_checked_allowance(self):
        c = Costs()
        self.assertEqual(c.P(8), 350)
        self.assertEqual(c.state_bytes(8), 11344)
        self.assertEqual(c.K(8, 12), 14128)
        self.assertEqual(c.A(8), 4578)
        self.assertEqual(c.copy_state(8, 8), 15922)
        self.assertGreater(c.copy_state(8, 12), c.K(8, 12) + c.A(8) + c.A(12))
        self.assertGreater(c.copy_state(12, 8), c.K(12, 8) + c.A(12) + c.A(8))
        self.assertEqual(scan(0), 1)  # Empty gap predicate remains an executed call.

    def test_independently_expanded_main_shape_polynomials(self):
        # Derived from the public-call scan inventory, not imported learner code.
        c = Costs()
        for h in (4, 5, 8, 12, 16, 20, 47, 48):
            for m in (1, 30, 128):
                self.assertEqual(c.train_batch(h, m), m * (279 * h + 174) + 3882 * h + 971)
            self.assertEqual(c.epoch(h), 963036 * h + 800192)
            self.assertEqual(c.gate(h), 62094 * h + 144723)
            self.assertEqual(c.checkpoint(h), 64014 * h + 149926)
            self.assertEqual(c.output(h), 64851 * h + 151949)
            self.assertEqual(c.init(h), 872 * h + 346412)
            self.assertEqual(c.fixed(h), 117230393 * h + 102138551)
        self.assertEqual(c.fixed(16), 1977824839)
        self.assertEqual(c.candidate_fit_bound(), 2274498564)

    def test_short_final_batch_and_once_per_epoch_entry_validation(self):
        c = Costs(d=4, c=3, n=7, g=5, v=4, batch=3, epochs=20)
        expected = c.epoch_preamble(8) + c.train_batch(8, 3) + c.train_batch(8, 3) + c.train_batch(8, 1)
        self.assertEqual(c.epoch(8), expected)
        exact = replace(c, n=6)
        self.assertEqual(exact.epoch(8), exact.epoch_preamble(8) + 2 * exact.train_batch(8, 3))
        self.assertGreater(c.epoch(8), c.epoch_preamble(8) + 3 * c.train_batch(8, 1))

    def test_schedule_only_changes_shared_stream_cost(self):
        a, b = Costs(), Costs(schedule="cosine")
        self.assertEqual(b.stream() - a.stream(), 11)
        self.assertEqual(b.fixed(8) - a.fixed(8), 1320)
        self.assertEqual(b.epoch(8), a.epoch(8))

    def test_selection_includes_width_dependent_state_validation(self):
        c = Costs()
        self.assertEqual(c.selection_pair(8, 12), 12 * 662 + 200 + c.A(8) + c.A(12))
        self.assertGreater(c.selection_pair(8, 12), 7975)
        self.assertEqual(c.selection_pair(8, 16) - c.selection_pair(8, 12), c.A(16) - c.A(12))
        self.assertGreater(c.selection_screened([8, 12]), c.selection_pair(8, 12))
        self.assertEqual(c.selection_screened(2), c.selection_screened([48, 48]))

    def test_rank_cache_is_not_a_credit_against_executed_fallback(self):
        c = Costs(d=4, c=3, n=7, g=5, v=4, batch=3, epochs=20)
        self.assertGreater(c.rank_cached(8, 0), 0)
        self.assertGreater(c.rank_fallback(8, 0), 0)  # Explicit fallback computes baseline.
        for e in range(1, 9):
            self.assertGreater(c.rank_cached(8, e), c.rank_cached(8, e - 1))
            self.assertGreater(c.rank_fallback(8, e), c.rank_fallback(8, e - 1))
        both = c.rank_cached(8, 8) + c.rank_fallback(8, 8)
        self.assertGreater(both, c.rank_cached(8, 8))
        self.assertGreater(both, c.rank_fallback(8, 8))

    def test_full_tail_keeps_widest_possible_selected_restore(self):
        c = Costs()
        self.assertEqual(c.candidate_tail(8, 120, 20), c.output(20))
        self.assertGreater(c.candidate_tail(8, 20, 20), c.candidate_tail(8, 20, 8))
        delta = c.candidate_tail(8, 115, 20) - c.candidate_tail(8, 120, 20)
        self.assertEqual(delta, 5 * (c.epoch(8) + c.stream()) + c.checkpoint(8) + c.decision(48))

    def test_edit_copy_envelope_covers_all_main_width_pairs(self):
        c = Costs()
        upper = c.copy_bound(48)
        for h in range(4, 49):
            for hp in range(4, 49):
                self.assertLessEqual(c.copy_state(h, hp), upper)

    def test_actual_unit_diagnostics_include_every_deleted_unit(self):
        c = Costs()
        for h in (5, 8, 20):
            one_deleted = c.copy_state(h, h - 1) + 2 * c.epoch(h - 1) + 2 * c.evaluate(h - 1, c.v, False)
            common = 2 * c.stream() + c.copy_state(h, h) + 2 * c.epoch(h) + c.evaluate(h, c.v, False)
            self.assertEqual(c.utility(h) - common - c.utility_bookkeeping(h), h * one_deleted)
        self.assertGreater(c.utility(20), c.utility(8))

    def test_bound_reporting_does_not_silently_raise_requested_ceilings(self):
        c = Costs()
        b = c.cohort_bounds()
        self.assertEqual(b['version'], VERSION)
        self.assertEqual(b['fitting_12_upper'], 4 * (c.screened_fit_bound() + c.candidate_fit_bound() + c.fixed(20)))
        self.assertEqual(b['utility_8_upper'], 8 * c.utility(20))
        self.assertEqual(b['fitting_request_needed'], b['fitting_12_upper'] > 200_000_000_000)
        self.assertEqual(b['utility_request_needed'], b['utility_8_upper'] > 20_000_000_000)
        self.assertFalse(b['real_data_execution_authorized'])
        self.assertFalse(b['wall_time_or_storage_proved'])

    def test_all_64_scalar_histories_under_explicit_amended_costs(self):
        """No predictions: enumerate hypothetical flags and all checkpoint widths.

        The control recurrence follows the frozen six-slot R1 shape protocol;
        primitive charges come from the new adapter. Real numerical tests are
        separate and this enumeration says nothing about outcome probability.
        """
        c = Costs()
        cap, extra_cap = 115 * c.fixed(16) // 100, 15 * c.fixed(16) // 100
        ends = (20, 40, 60, 80, 100, 120)
        records = []
        for flags in product((False, True), repeat=6):
            units = [(i, 0) for i in range(8)]
            next_id, largest, extra_used = 8, 8, 0
            spent = c.init(8) + c.checkpoint(8)
            checkpoints = [(0, 8)]
            events = []
            epoch = 0
            while epoch < 120:
                h = len(units)
                if epoch + 2 in ends:
                    end = epoch + 2
                    slot, event_clock = ends.index(end), end // 5
                    kind = 'grow' if slot % 2 == 0 else 'delete'
                    hp = h + 4 if kind == 'grow' else h - 1
                    eligible = [uid for uid, born in units if event_clock - born >= 2]
                    legal = (hp <= 48) if kind == 'grow' else (h > 4 and bool(eligible))
                    decision = c.decision(h)
                    spent += decision; extra_used += decision
                    extra = c.contest_extra(h, hp, kind) if legal else 0
                    future = sum(q > end for q in ends) * c.decision(48)
                    w = max(h, hp)
                    reserve = (2 * (c.epoch(h) + c.stream()) + extra + c.checkpoint(w) +
                               c.candidate_tail(w, end, max(largest, w)))
                    permitted = legal and spent + reserve <= cap and extra_used + extra + future <= extra_cap
                    before = spent
                    spent += 2 * (c.epoch(h) + c.stream())
                    if permitted:
                        spent += extra; extra_used += extra
                        if flags[slot]:
                            if kind == 'grow':
                                units.extend((i, event_clock) for i in range(next_id, next_id + 4))
                                next_id += 4
                            else:
                                # Hypothetical equal norms: deterministic stable-ID tie.
                                drop = min(eligible)
                                units = [u for u in units if u[0] != drop]
                    epoch = end
                    h = len(units); largest = max(largest, h)
                    spent += c.checkpoint(h)
                    checkpoints.append((epoch, h))
                    events.append({'slot': slot, 'end_epoch': end, 'kind': kind,
                                   'admitted': permitted, 'hypothetical_accept': flags[slot],
                                   'width_after': h, 'spent_after_decision': before,
                                   'reserved_contest_tail': reserve, 'spent_after_checkpoint': spent})
                    self.assertLessEqual(extra_used, extra_cap)
                else:
                    spent += c.epoch(h) + c.stream()
                    epoch += 1
                    if epoch % 5 == 0:
                        spent += c.checkpoint(h)
                        checkpoints.append((epoch, h))
                self.assertLessEqual(spent + c.output(largest), cap)
            self.assertEqual(len(checkpoints), 25)
            options = []
            for selected_epoch, h in checkpoints:
                total, scratch = spent + c.output(h), c.fixed(h)
                self.assertLessEqual(total, cap)
                options.append({'selected_epoch': selected_epoch, 'selected_width': h,
                                'projected_complete_work': total, 'matched_scratch_work': scratch,
                                'ratio': total / scratch, 'passes_cost_only': 100 * total <= 115 * scratch})
            records.append({'hypothetical_flags': list(flags), 'events': events,
                            'terminal_width': len(units), 'extra_used': extra_used,
                            'projected_before_output': spent, 'selected_checkpoint_options': options})
        options = [o for r in records for o in r['selected_checkpoint_options']]
        self.assertEqual(len(records), 64)
        self.assertEqual(len(options), 1600)
        payload = {'cost_version': VERSION, 'fixed16': c.fixed(16), 'total_cap': cap,
                   'extra_cap': extra_cap, 'histories': records,
                   'terminal_pass_count': sum(r['selected_checkpoint_options'][-1]['passes_cost_only'] for r in records),
                   'checkpoint_pass_count': sum(o['passes_cost_only'] for o in options),
                   'minimum_ratio': min(o['ratio'] for o in options),
                   'maximum_ratio': max(o['ratio'] for o in options),
                   'cohort_bounds': c.cohort_bounds(), 'storage_bounds': c.storage_bounds(),
                   'outcome_scope': '64 hypothetical flag histories; no model/data/outcome replay; not probabilities',
                   'old_r1_records_modified': False, 'real_data_execution_authorized': False}
        destination = os.environ.get('ADAPTER_TEST_OUTPUT')
        if destination:
            path = Path(destination)
            path.mkdir(parents=True, exist_ok=True)
            (path / 'AMENDED_SCALAR64.json').write_text(json.dumps(payload, indent=2) + '\n')

    def test_invalid_shape_or_incomplete_horizon_fails_before_work(self):
        for kwargs in ({'g': 1}, {'n': 0}, {'epochs': 119}, {'batch': 0}, {'schedule': 'reset_refit'}):
            with self.assertRaises(ValueError):
                Costs(**kwargs)
        c = Costs()
        for m in (0, 129):
            with self.assertRaises(ValueError):
                c.train_batch(8, m)
        with self.assertRaises(ValueError):
            c.candidate_tail(8, 119, 8)
        with self.assertRaises(ValueError):
            c.rank_cached(8, 9)


if __name__ == '__main__':
    unittest.main()
