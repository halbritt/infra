import runpy
import unittest
from pathlib import Path

plan = runpy.run_path(str(Path(__file__).resolve().parents[1]
                          / 'providers/gcp/c4d-spot-quota/watch.py'))['plan']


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
