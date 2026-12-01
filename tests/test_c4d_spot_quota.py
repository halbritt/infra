import runpy
import unittest
from pathlib import Path

watch = runpy.run_path(str(Path(__file__).resolve().parents[1]
                          / 'providers/gcp/c4d-spot-quota/watch.py'))
plan = watch['plan']


class RegionalQuotaTests(unittest.TestCase):
    def test_limits_and_increment(self):
        for current, target in [(0, 32), (96, 128), (500, 512), (512, None), (-1, None)]:
            with self.subTest(current=current):
                self.assertEqual(plan(current, {}, {}, 100000)[1], target)

    def test_global_step_depends_on_effective_pool(self):
        self.assertIsNone(plan(512, {}, {}, 100000, ceiling=192)[1])
        self.assertEqual(plan(512, {}, {}, 100000, ceiling=768)[1], 544)
        self.assertEqual(plan(512, {}, {}, 100000, ceiling=520)[1], 520)

    def test_pending_and_propagating_grants(self):
        self.assertIsNone(plan(96, {'reconciling': True}, {}, 100000)[1])
        pref = {'quotaConfig': {'grantedValue': '128', 'preferredValue': '128'}}
        self.assertIsNone(plan(96, pref, {}, 100000)[1])

    def test_denied_step_is_not_resubmitted(self):
        cfg = {'preferredValue': '128', 'grantedValue': '96', 'stateDetail': 'Quota request denied'}
        self.assertEqual(plan(96, {'quotaConfig': cfg}, {}, 100000), ('Quota request denied', None))
        cfg['preferredValue'] = '512'
        self.assertEqual(plan(96, {'quotaConfig': cfg}, {}, 100000)[1], 128)

    def test_retry_spacing_includes_uncertain_attempt(self):
        last = {'time': 100000, 'target': 32}
        self.assertIsNone(plan(0, {}, last, 186399)[1])
        self.assertEqual(plan(0, {}, last, 186400)[1], 32)

    def test_gpu_increments_and_daily_retry_after_decision(self):
        for limit, expected in [(0, 1), (1, 2), (2, None), (-1, None)]:
            self.assertEqual(plan(limit, {}, {}, 100000, 2, 1, True)[1], expected)
        denial = {'updateTime': '1970-01-02T00:00:00.000000001Z',
                  'quotaConfig': {'grantedValue': '1', 'preferredValue': '2',
                                  'stateDetail': 'Quota request denied'}}
        self.assertIsNone(plan(1, denial, {}, 172799, 2, 1, True)[1])
        self.assertEqual(plan(1, denial, {}, 172800, 2, 1, True)[1], 2)
        self.assertIsNone(plan(1, denial, {'time':172700}, 172800, 2, 1, True)[1])
        self.assertIsNone(plan(1, dict(denial, reconciling=True), {}, 172800, 2, 1, True)[1])

    def test_gpu_dimension_group_and_override(self):
        info = {'dimensionsInfos': [
            {'applicableLocations': ['us-west1'], 'dimensions': {'region':'us-west1'},
             'details': {'value':'2'}},
            {'applicableLocations': ['us-west1', 'us-east1'], 'details': {'value':'1'}},
        ]}
        self.assertEqual(watch['gpu_limits'](info), {'us-east1': {'limit':1}, 'us-west1': {'limit':2}})
