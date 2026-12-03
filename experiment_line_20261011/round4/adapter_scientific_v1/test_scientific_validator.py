"""Focused raw-record software tests; no numerical learner or scientific claim."""
from copy import deepcopy
import math
from pathlib import Path
import unittest

from scientific_validator import (Rejected, validate_evidence, paired_interval,
                                  decision_flags, derive_fit_calls, derive_utility_calls)
from synthetic_fixtures import make_fixture


class CohortEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original = make_fixture()

    def fixture(self):
        return deepcopy(self.original)

    def validate(self, fixture):
        project = Path(__file__).resolve().parents[3]
        if (project / 'research/continuous_20261012/STOP.json').exists():
            raise KeyboardInterrupt('Research STOP during synthetic test')
        return validate_evidence(fixture.bundle, fixture.admission, fixture.read_member)

    def rejected(self, change, *, rebind=True, metrics=True, match=None):
        fixture = self.fixture()
        change(fixture)
        if rebind:
            fixture.rebind(metrics=metrics)
        with self.assertRaises(Rejected) as caught:
            self.validate(fixture)
        if match:
            self.assertIn(match, str(caught.exception))

    def test_complete_fake_cohort_reconstructs_without_authority(self):
        f = self.fixture()
        result = self.validate(f)
        self.assertTrue(result['validation_passed'])
        self.assertFalse(result['scientific_acceptance'])
        self.assertFalse(result['grants_created'])
        self.assertEqual(result['validated_trial_roots'], [])
        self.assertEqual(len(result['fits']), 12)
        self.assertEqual(len(result['utilities']), 8)
        self.assertEqual(sum(x['unit_count'] for x in result['utilities']), 64)
        # Independent hand counts from the source topology, not helper output.
        self.assertEqual([len(x['calls']) for x in f.bundle['fits']], [322, 766, 268] * 4)
        self.assertTrue(all(len(x['checkpoints']) == 25 for x in f.bundle['fits']))
        self.assertTrue(all(len(x['calls']) == 48 for x in f.bundle['utilities']))
        self.assertEqual(sum(len(x['calls']) for x in f.bundle['fits']) +
                         sum(len(x['calls']) for x in f.bundle['utilities']) + 1, 5809)
        self.assertEqual(result['paired_candidate_minus_screened']['n'], 4)
        self.assertEqual(result['paired_scratch_minus_candidate']['df'], 3)
        self.assertAlmostEqual(result['fits'][0]['ce'], .30)
        self.assertAlmostEqual(result['fits'][0]['accuracy'], 335 / 671)
        self.assertEqual(result['cost']['prior_completed_proxy'], 19)
        self.assertEqual(result['cost']['prior_unknown_residual_reserved'], 10)
        self.assertTrue(result['cost']['prior_failures'])

    def test_feasibility_failure_still_requires_all_utilities(self):
        result = self.validate(self.fixture())
        self.assertFalse(result['decisions']['feasibility'])
        self.assertTrue(result['decisions']['candidate_rollout_closed'])
        self.assertEqual(len(result['utilities']), 8)
        self.rejected(lambda f: f.bundle['utilities'].pop())
        self.rejected(lambda f: f.bundle['utilities'][0]['units'].pop())

    def test_seed_and_arm_inventory(self):
        changes = [
            lambda f: f.bundle['fits'].pop(),
            lambda f: f.bundle['fits'][0].update(seed=17),
            lambda f: f.bundle['fits'][0].update(arm='scratch'),
            lambda f: f.bundle['fits'].reverse(),
            lambda f: f.bundle.update(seeds=[20114300] * 4),
        ]
        for i, change in enumerate(changes):
            with self.subTest(case=i): self.rejected(change)

    def test_engineering_and_unbound_admission_are_quarantined(self):
        for kind in ('engineering', 'cache', 'trace'):
            with self.subTest(kind=kind): self.rejected(lambda f, kind=kind: f.bundle.update(kind=kind))
        for key, value in [('purpose', 'engineering'), ('trusted_external_audit', False),
                           ('source_bound_operation_trace_audit', False), ('root_id', 'other-root'),
                           ('source_sha256', '0' * 64), ('data_sha256', '1' * 64),
                           ('receipt_inventory_sha256', '2' * 64)]:
            with self.subTest(key=key):
                self.rejected(lambda f, key=key, value=value: f.admission.update({key: value}), rebind=False)

    def test_incomplete_poisoned_or_unknown_outcomes(self):
        for key, value in [('exit_code', 1), ('exit_code', None), ('reaped', False),
                           ('poisoned', True), ('open_calls', ['unclosed']),
                           ('failed_calls', ['failed']), ('complete', False)]:
            with self.subTest(key=key, value=value):
                self.rejected(lambda f, key=key, value=value: f.bundle['execution'].update({key: value}))

    def test_missing_tail_checkpoint_or_wrong_selected_state(self):
        changes = [
            lambda f: f.bundle['fits'][0].update(terminal_epoch=115),
            lambda f: f.bundle['fits'][0]['checkpoints'].pop(),
            lambda f: f.bundle['fits'][0]['checkpoints'][1].update(epoch=0),
            lambda f: f.bundle['fits'][0].update(selected_epoch=120),
            lambda f: f.bundle['fits'][0].update(selected_state=f.bundle['fits'][0]['terminal_state']),
        ]
        for i, change in enumerate(changes):
            with self.subTest(case=i): self.rejected(change)

    def test_earliest_tied_gate_checkpoint(self):
        f = self.fixture()
        # Tie epoch10 with the earlier selected5; neither fit nor utility changes.
        f.bundle['fits'][0]['checkpoints'][2]['gate_losses'] = f.bundle['fits'][0]['checkpoints'][1]['gate_losses']
        f.rebind()
        self.assertEqual(self.validate(f)['fits'][0]['selected_epoch'], 5)
        f.bundle['fits'][0]['selected_epoch'] = 10
        f.bundle['fits'][0]['selected_state'] = f.bundle['fits'][0]['checkpoints'][2]['state']
        f.rebind()
        with self.assertRaises(Rejected): self.validate(f)

    def test_legacy_missing_raw_checkpoint_or_accuracy_witness(self):
        self.rejected(lambda f: f.bundle['fits'][0]['checkpoints'][0].pop('gate_losses'), metrics=False)
        self.rejected(lambda f: f.bundle['fits'][0]['development'].pop('correct'), metrics=False)

    def test_fresh_raw_hash_length_and_missing_member(self):
        def corrupt(f):
            identity = f.bundle['fits'][0]['development']['losses']['id']
            raw = f.members[identity]
            f.members[identity] = bytes([raw[0] ^ 1]) + raw[1:]
        self.rejected(corrupt, rebind=False)
        def truncate(f):
            identity = f.bundle['fits'][0]['development']['losses']['id']
            f.members[identity] = f.members[identity][:-1]
        self.rejected(truncate, rebind=False)
        def missing(f):
            del f.members[f.bundle['fits'][0]['development']['losses']['id']]
        self.rejected(missing, rebind=False)

    def test_loss_dtype_shape_nonfinite_and_negative(self):
        def integer_losses(f):
            f.bundle['fits'][0]['development']['losses'] = f.put([1] * 671, [671], '<i8')
        def wrong_shape(f):
            f.bundle['fits'][0]['development']['losses'] = f.put([.3] * 671, [1, 671])
        def nonfinite(f):
            f.bundle['fits'][0]['development']['losses'] = f.put([float('nan')] * 671, [671])
        def negative(f):
            f.bundle['fits'][0]['development']['losses'] = f.put([-.1] * 671, [671])
        for change in (integer_losses, wrong_shape, nonfinite, negative):
            with self.subTest(case=change.__name__): self.rejected(change)

    def test_correctness_witness_must_be_binary(self):
        self.rejected(lambda f: f.bundle['fits'][0]['development'].update(correct=f.put([2] * 671, [671], '<i8')))

    def test_state_ids_ages_and_second_moments(self):
        def duplicate_ids(f):
            f.bundle['fits'][0]['initial_state']['ids'] = f.put([0] * 8, [8], '<i8')
        def negative_age(f):
            f.bundle['fits'][0]['initial_state']['age']['b'] = f.put([-1] * 8, [8], '<i8')
        def negative_second(f):
            f.bundle['fits'][0]['initial_state']['v']['b'] = f.put([-.1] * 8, [8])
        for change in (duplicate_ids, negative_age, negative_second):
            with self.subTest(case=change.__name__): self.rejected(change)

    def test_physical_deletion_preserves_optimizer_not_just_parameters(self):
        def altered_survivor(f):
            state = f.bundle['utilities'][0]['units'][0]['initial_state']
            state['m']['b'] = f.put([.01] + [0.] * 6, [7])
        self.rejected(altered_survivor)
        self.rejected(lambda f: f.bundle['utilities'][0]['units'][0].update(id=1))

    def test_recovery_absolute_epochs_streams_and_full_horizon(self):
        changes = [
            lambda f: f.bundle['utilities'][0]['streams'][0].update(epoch=0),
            lambda f: f.bundle['utilities'][0]['units'][0]['states'].pop(),
            lambda f: f.bundle['utilities'][0]['continuation']['states'].pop(),
            lambda f: f.bundle['utilities'][0]['continuation'].update(initial_state=f.bundle['fits'][0]['terminal_state']),
            lambda f: f.bundle['utilities'][0]['streams'][0].update(indices=f.put([0] * 3102, [3102], '<i8')),
        ]
        for i, change in enumerate(changes):
            with self.subTest(case=i): self.rejected(change)

    def test_operation_omission_undercharge_and_fallback_charge(self):
        changes = [
            lambda f: f.bundle['fits'][0]['calls'].pop(50),
            lambda f: f.bundle['fits'][0]['calls'][0].update(cost=0),
            lambda f: f.bundle['utilities'][0]['calls'].pop(10),
            lambda f: f.bundle['fits'][1]['events'][1].update(fallback=True),
        ]
        for i, change in enumerate(changes):
            with self.subTest(case=i): self.rejected(change)

    def test_candidate_eligibility_cannot_be_forged(self):
        self.rejected(lambda f: f.bundle['fits'][0]['events'][1].update(eligible_count=0))
        def coherent_false_refusal(f):
            fit = f.bundle['fits'][0]
            fit['events'][1].update(eligible_count=0, admitted=False, branches=[], selected_order=0)
            fit['calls'] = derive_fit_calls(fit)
        self.rejected(coherent_false_refusal)

    def test_wrong_but_valid_permutation_is_not_the_declared_stream(self):
        def altered_stream(f):
            fit = f.bundle['fits'][0]
            fit['streams'][0]['indices'] = f.put(reversed(range(3102)), [3102], '<i8')
            fit['calls'] = derive_fit_calls(fit)
        self.rejected(altered_stream)

    def test_call_state_partition_metric_lineage_is_bound(self):
        def altered_lineage(f):
            f.bundle['metric_bindings'][0]['state_sha256'] = '0' * 64
        self.rejected(altered_lineage, metrics=False)
        self.rejected(lambda f: f.admission['partition_row_order_sha256'].update(gate='0' * 64), rebind=False)

    def test_boolean_integer_aliases_reject(self):
        changes = [
            lambda f: f.bundle['fits'][0]['streams'][0].update(epoch=False),
            lambda f: f.bundle['fits'][0]['checkpoints'][0].update(epoch=False),
            lambda f: f.bundle['fits'][0]['calls'][0].update(cost=True),
            lambda f: f.bundle['fits'][0]['calls'][-1].update(cost=False),
            lambda f: f.bundle['execution'].update(exit_code=False),
            lambda f: f.bundle['cohort_receipt'].update(cost=False),
        ]
        for i, change in enumerate(changes):
            with self.subTest(case=i): self.rejected(change)

    def test_unknown_prior_work_cannot_disappear_or_become_zero(self):
        self.rejected(lambda f: f.bundle.pop('prior_attempts'), rebind=False)
        self.rejected(lambda f: f.admission.update(prior_attempt_inventory_sha256='0' * 64), rebind=False)
        self.rejected(lambda f: f.bundle['prior_attempts'][0]['receipts'][0].update(completed_proxy=-1))

    def test_unused_complete_reservation_is_not_charged_as_work(self):
        f = self.fixture()
        f.bundle['prior_attempts'][0]['receipts'][1]['reserved_proxy'] = 50
        f.rebind()
        result = self.validate(f)
        self.assertEqual(result['cost']['prior_completed_proxy'], 19)
        self.assertEqual(result['cost']['prior_unknown_residual_reserved'], 10)

    def test_unit_threshold_descriptive_reconstruction(self):
        result = self.validate(self.fixture())
        for model in result['utilities']:
            self.assertAlmostEqual(model['fraction_immediate_above_002'], 1.)
            self.assertAlmostEqual(model['fraction_recovered_above_002'], .5)
            self.assertTrue(model['every_retained_unit_above_002_refuted'])
            self.assertAlmostEqual(model['units'][0]['immediate_delta'], .004)
            self.assertAlmostEqual(model['units'][0]['recovered_delta'], .001)


class PrespecifiedInferenceTests(unittest.TestCase):
    def flags(self, c=100, s=100, r=200, d=None, q=None, both=2):
        return decision_flags(paired_interval([0.] * 4) if d is None else d,
                              paired_interval([.006] * 4) if q is None else q,
                              c, s, r, 100, 100, both)

    def test_prescribed_four_seed_t_interval(self):
        values = [-.01, 0., .01, .02]
        result = paired_interval(values)
        # Independently written direct hand formula, df3 and SE=s/sqrt(4).
        mean = .005
        variance = (.015**2 + .005**2 + .005**2 + .015**2) / 3
        half = 3.182446305284263 * math.sqrt(variance) / 2
        self.assertEqual((result['n'], result['df']), (4, 3))
        self.assertAlmostEqual(result['mean'], mean)
        self.assertAlmostEqual(result['lower'], mean - half)
        self.assertAlmostEqual(result['upper'], mean + half)
        for values in ([0.] * 3, [0.] * 8, [0., 0., 0., float('inf')]):
            with self.subTest(values=values):
                with self.assertRaises(Rejected): paired_interval(values)

    def test_quality_margin_exact_strictness(self):
        at_margin = paired_interval([.005] * 4)
        result = self.flags(d=at_margin, q=at_margin)
        self.assertTrue(result['feasibility_components']['quality'])
        self.assertFalse(result['useful_dynamic_route'])
        scratch = self.flags(c=20, s=17, r=100, q=at_margin)
        self.assertTrue(scratch['scratch_margin_noninferiority_cost_route'])
        self.assertFalse(scratch['feasibility'])

    def test_mutually_exclusive_cost_routes_and_gap(self):
        ordinary = self.flags(c=23, s=20, r=100)
        self.assertTrue(ordinary['useful_dynamic_route'])
        gap = self.flags(c=116, s=100, r=200, q=paired_interval([0.] * 4))
        self.assertFalse(gap['feasibility_components']['candidate_scratch_cost'])
        self.assertFalse(gap['scratch_margin_noninferiority_cost_route'])
        scratch = self.flags(c=20, s=17, r=100, q=paired_interval([0.] * 4))
        self.assertTrue(scratch['scratch_margin_noninferiority_cost_route'])
        self.assertFalse(scratch['feasibility_components']['candidate_scratch_cost'])
        for c in range(1, 51):
            for s in range(1, 51):
                self.assertFalse(20*c <= 23*s and 20*s <= 17*c)

    def test_ratios_of_sums_and_screened_strictness(self):
        candidate = [1, 1, 1, 100]
        scratch = [2, 2, 2, 80]
        # Mean individual ratios=.6875 would pass; sum ratio103/86 must fail.
        result = self.flags(c=sum(candidate), s=sum(scratch), r=200)
        self.assertLess(sum(c/s for c, s in zip(candidate, scratch))/4, 1.15)
        self.assertFalse(result['feasibility_components']['candidate_scratch_cost'])
        equality = self.flags(c=100, s=100, r=100)
        self.assertFalse(equality['feasibility_components']['candidate_screened_cost'])

    def test_scratch_directional_margin_does_not_impose_lower_bound(self):
        result = self.flags(c=20, s=17, r=100, q=paired_interval([-.1] * 4), both=0)
        self.assertTrue(result['scratch_margin_noninferiority_cost_route'])
        self.assertFalse(result['feasibility'])
        self.assertFalse(result['useful_dynamic_route'])


if __name__ == '__main__':
    raise SystemExit('Run only through the independently reviewed frozen batch runner')
