"""Root-owned end-to-end synthetic checks; one serialized runner only."""
import json
import os
import signal
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ADAPTER = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ADAPTER))
import numpy as np
import engine
import numerics as num
from durability import Blocked, CallFailed
from synthetic import make_synthetic, require_synthetic, run_real_data, RolloutNotAuthorized


class EngineTests(unittest.TestCase):
    def setUp(self):
        output = Path(os.environ['ADAPTER_TEST_OUTPUT'])
        self.base = Path(tempfile.mkdtemp(prefix=self._testMethodName + '_', dir=output))
        self.control = self.base / 'control'; self.control.mkdir()
        (self.control / 'CONTROL.json').write_text('{"mode":"active","round":"round04"}')
        self.data = make_synthetic(n=2, g=2, v=2, d=5)

    def journal(self, **kw):
        return engine.make_journal(self.base / 'cohort', self.data, control_dir=self.control,
                                   deadline_seconds=450, **kw)

    def test_01_full_cohort_restoration_accounting_and_all_unit_utility(self):
        j = self.journal()
        c = engine.run_fit(self.data, j, 'candidate', test_extra_cap=0)
        self.assertEqual([e['end_epoch'] for e in c.events], list(engine.ENDS))
        self.assertEqual([e['event_clock'] for e in c.events], [4, 8, 12, 16, 20, 24])
        self.assertTrue(all(not e['admitted'] for e in c.events))
        self.assertEqual(c.work, engine.cost_model(self.data).fixed(8) + 6 * engine.cost_model(self.data).decision(8))
        self.assertLessEqual(c.work, engine.cost_model(self.data).candidate_fit_bound())
        with self.assertRaises(ValueError):
            engine.run_fit(self.data, j, 'scratch', initial_width=engine.width(c.selected_state) + 1)
        s = engine.run_fit(self.data, j, 'screened')
        r = engine.run_fit(self.data, j, 'scratch', initial_width=engine.width(c.selected_state))
        for fit in (c, s, r):
            self.assertEqual([row['epoch'] for row in fit.history], list(range(0, 121, 5)))
            self.assertEqual(fit.terminal_step, 120)
            best = min(fit.history, key=lambda row: row['ce'])
            self.assertEqual(fit.selected_epoch, best['epoch'])
            self.assertEqual(engine.state_digest(fit.selected_state), best['state_sha256'])
            self.assertEqual(int(fit.selected_state['step']), fit.selected_epoch)
            self.assertEqual(j.completed_stages[fit.name]['actual_charge'], fit.work)
        self.assertEqual(r.work, engine.cost_model(self.data).fixed(engine.width(r.selected_state)))
        self.assertEqual(len(s.events), 24)
        for event in s.events:
            self.assertEqual(event['screened_keep'], 1)
            self.assertEqual(event['survivor_orders'][0], 0)
            self.assertLessEqual(len(event['survivor_orders']), 2)
        with self.assertRaises(ValueError):
            engine.certify_complete_cohort(j, [c.name, r.name], feasibility_passed=False)
        receipt = engine.certify_complete_cohort(j, [c.name, s.name, r.name], feasibility_passed=False)
        self.assertFalse(receipt['feasibility_passed'])
        with self.assertRaises(ValueError):
            engine.run_fit(self.data, j, 'scratch', seed=18)
        units = engine.run_utilities(self.data, j)
        self.assertEqual({row['fit'] for row in units}, {c.name, r.name})
        for row, fit in zip(units, (c, r)):
            self.assertFalse(row['feasibility_passed'])
            self.assertEqual(row['complete_unit_count'], engine.width(fit.selected_state))
            self.assertEqual([u['id'] for u in row['units']], fit.selected_state['ids'].tolist())
            self.assertEqual(row['absolute_recovery_epochs'], [120, 121])
            self.assertEqual(row['work'], engine.cost_model(self.data).utility(engine.width(fit.selected_state)))
            self.assertTrue(all(np.isfinite([u['immediate_delta'], u['recovered_delta']]).all() for u in row['units']))
        self.assertTrue(j.guard()['complete'])
        summary = {'scope': 'tiny generated fixture; not development or quality evidence',
                   'fits': [{'arm': x.arm, 'width': engine.width(x.selected_state),
                             'selected_epoch': x.selected_epoch, 'work': x.work, 'events': x.events} for x in (c,s,r)],
                   'utility': units, 'total_proxy': j.total, 'io': j.io}
        (self.base / 'END_TO_END_RESULT.json').write_text(json.dumps(summary, indent=2))

    def test_02_refused_opportunity_runs_both_mandatory_epochs_without_proposal(self):
        j = self.journal(); f = engine.Fitter(self.data, j, 'candidate', 17, test_extra_cap=0)
        j.begin_stage(f.name, {'fixture': 'single-refusal-event'})
        f.ctx['current'] = f.simple('initialization', f.cost.init(8), lambda: num.init(17, 8, 5))
        before = engine.state_digest(f.ctx['current'])
        f.candidate_event(20)
        self.assertFalse(f.events[0]['admitted'])
        self.assertEqual(f.ctx['current']['step'], 2)
        self.assertNotEqual(engine.state_digest(f.ctx['current']), before)
        categories = [r['category'] for r in f.operations]
        self.assertNotIn('residual_svd_qr_proposal', categories)
        self.assertNotIn('all_row_deletion_norms', categories)
        self.assertEqual(categories.count('train_ordinary_after_refusal'), 2)
        j.call(f.name + '/fixture_complete', 0, {}, lambda p: ({'synthetic_partial_scenario': True}, 0))
        j.finish_stage(f.name, f.name + '/fixture_complete')
        with self.assertRaises(Blocked):
            engine.run_utilities(self.data, j)

    def test_03_partial_numerical_fit_blocks_every_engine_entry(self):
        def fault(point, context):
            if point == 'mid_call':
                raise RuntimeError('synthetic first completed minibatch fault')
        j = self.journal(fault_hook=fault)
        with self.assertRaises(CallFailed):
            engine.run_fit(self.data, j, 'candidate')
        for action in (lambda: engine.run_fit(self.data, j, 'screened'),
                       lambda: engine.certify_complete_cohort(j, [], feasibility_passed=False),
                       lambda: engine.run_utilities(self.data, j), lambda: self.journal()):
            with self.assertRaises(Blocked):
                action()
        failed = list((j.root / 'calls').glob('*/failure.json'))
        self.assertEqual(len(failed), 1)
        marker = json.loads(failed[0].read_text())
        self.assertGreater(marker['completed_lower_bound'], 0)
        self.assertLessEqual(marker['completed_lower_bound'], marker['conservative_call_charge'])
        self.assertTrue((failed[0].parent / 'partial.npz').exists())

    def test_04_rollout_and_fixture_boundaries(self):
        for action in (lambda: run_real_data(), lambda: make_synthetic(seed=20114300),
                       lambda: make_synthetic(n=3102), lambda: require_synthetic(self.data, 20114303),
                       lambda: engine.make_journal(self.base / 'bad', self.data, seeds=(20114300,))):
            with self.assertRaises(RolloutNotAuthorized):
                action()
        with self.assertRaises(ValueError):
            engine.run_fit(self.data, self.journal(), 'candidate', initial_width=12)
        with self.assertRaises(ValueError):
            engine.run_fit(make_synthetic(seed=92, n=2, g=2, v=2, d=5), self.journal(), 'candidate')
        with self.assertRaises(Blocked):
            engine.run_fit(self.data, self.journal(), 'scratch')

    def test_05_admitted_event_full_branch_state_and_checkpoint_tie(self):
        j = self.journal(); f = engine.Fitter(self.data, j, 'candidate', 17)
        j.begin_stage(f.name, {'fixture': 'single-admitted-event-and-tie'})
        f.ctx['current'] = f.simple('initialization', f.cost.init(8), lambda: num.init(17, 8, 5))
        f.checkpoint(0); original = engine.state_digest(f.ctx['best'])
        f.checkpoint(5)
        self.assertEqual(f.history[0]['ce'], f.history[1]['ce'])
        self.assertEqual(f.best_epoch, 0)
        self.assertEqual(engine.state_digest(f.ctx['best']), original)
        f.candidate_event(20)
        self.assertTrue(f.events[0]['admitted'])
        self.assertEqual(f.ctx['current']['step'], 2)
        self.assertEqual([r['category'] for r in f.operations].count('epoch_stream'), 2)
        self.assertEqual([r['category'] for r in f.operations].count('candidate_final_gate'), 2)
        self.assertIn('residual_svd_qr_proposal', [r['category'] for r in f.operations])
        self.assertEqual(f.ctx['alternatives'], [])
        j.call(f.name + '/fixture_complete', 0, {}, lambda p: ({'synthetic_partial_scenario': True}, 0))
        j.finish_stage(f.name, f.name + '/fixture_complete')

    def test_06_all_unit_utility_on_explicit_untrained_endpoint_fixture(self):
        # This tests the operational utility stage, not fitting-cohort completion.
        j = self.journal(); c = engine.cost_model(self.data); context = {}
        j.begin_stage('fixture', {'scope': 'untrained synthetic endpoint fixture; no completed-fit claim'})
        def init(p):
            context['state'] = num.init(17, 4, 5)
            return context['state'], c.init(4)
        state = j.call('fixture/init', c.init(4), {}, init, lambda: context)
        dev = j.call('fixture/development', c.development(4), {},
                     lambda p: (num.shared_metrics(state, self.data.dev_x, self.data.dev_y), c.development(4)),
                     lambda: context)
        j.call('fixture/complete', 0, {}, lambda p: ({'untrained_fixture': True}, 0))
        j.finish_stage('fixture', 'fixture/complete')
        fit = {'name': 'fixture', 'arm': 'candidate', 'seed': 17, 'selected_state': state, 'development': dev}
        result = engine._utility_model(self.data, j, c, fit, False)
        self.assertEqual([r['id'] for r in result['units']], [0, 1, 2, 3])
        self.assertEqual(result['work'], c.utility(4))
        self.assertEqual(result['absolute_recovery_epochs'], [120, 121])
        self.assertFalse(result['feasibility_passed'])
        self.assertTrue(all(np.isfinite([r['immediate_delta'], r['recovered_delta']]).all() for r in result['units']))
        (self.base / 'UTILITY_FIXTURE_RESULT.json').write_text(json.dumps(result, indent=2))

    def test_07_secondary_stage_dump_cannot_mask_primary_call_error(self):
        def fault(point, context):
            if point == 'before_call':
                raise ValueError('primary synthetic initialization failure')
        j = self.journal(fault_hook=fault)
        with patch.object(j, 'fail_stage', side_effect=RuntimeError('secondary dump failure')):
            with self.assertRaisesRegex(CallFailed, 'primary synthetic initialization failure'):
                engine.run_fit(self.data, j, 'candidate')
        with self.assertRaises(Blocked):
            j.guard()

    def test_08_worker_sigterm_preserves_mutated_state_and_original_timeout(self):
        def fault(point, context):
            if point == 'mid_call':
                signal.raise_signal(signal.SIGTERM)
        j = self.journal(fault_hook=fault)
        with self.assertRaisesRegex(CallFailed, 'TimeoutError.*Parent synthetic batch resource deadline'):
            engine.run_fit(self.data, j, 'candidate')
        failure = next((j.root / 'calls').glob('*/failure.json'))
        marker = json.loads(failure.read_text())
        self.assertEqual(marker['failure_class'], 'TimeoutError')
        self.assertGreater(marker['completed_lower_bound'], 0)
        self.assertTrue((failure.parent / 'partial.npz').exists())
        self.assertTrue(list((j.root / 'stages').glob('*/partial.npz')))
        with self.assertRaises(Blocked):
            j.guard()


if __name__ == '__main__':
    unittest.main()
