import unittest
import test_core


class CapstoneOverrideTests(unittest.TestCase):
    def setUp(self):
        self.f = test_core.StoreTests()
        self.f.setUp()
        self.addCleanup(self.f.tearDown)
        _, job = self.f.queue()
        self.root = self.finalize(job)

    def finalize(self, job):
        take = self.f.finish(job)
        self.f.ready_preview(take)
        self.f.command('finalize', take_id=take['id'])
        return take

    def test_segment_override_does_not_change_scene_default_and_retry_is_frozen(self):
        base = {'capstone': True, 'attention': True, 'context_noise': False}
        state, job = self.f.queue(mode='extend', source_take_id=self.root['id'],
            keystone='every', keystone_options=base, capstone_override='off')
        snap = job['snapshot']
        self.assertFalse(snap['keystone']['options']['capstone'])
        self.assertEqual(snap['capstone_override'], 'off')
        self.assertEqual(snap['keystone_base_options'], base)
        self.assertTrue(state['scenes'][0]['keystone_options']['capstone'])
        draft = state['scenes'][0]['segments'][1]['working_draft']
        self.assertEqual(draft['capstone_override'], 'off')
        self.assertTrue(draft['keystone_options']['capstone'])
        self.f.store.fail(job['id'], 'fixture')
        _, retry = self.f.queue(mode='extend', segment_id=job['segment_id'],
            source_take_id=self.root['id'], keystone='every', capstone_override='on')
        self.assertEqual(retry['snapshot']['keystone'], snap['keystone'])
        self.assertEqual(retry['snapshot']['capstone_override'], 'off')
        child = self.finalize(retry)
        _, replacement = self.f.queue(mode='regenerate', segment_id=child['segment_id'], capstone_override='on')
        self.assertEqual(replacement['snapshot']['capstone_override'], 'off')
        self.assertFalse(replacement['snapshot']['keystone']['options']['capstone'])
        child = self.finalize(replacement)
        _, next_job = self.f.queue(mode='extend', source_take_id=child['id'])
        self.assertEqual(next_job['snapshot']['capstone_override'], 'inherit')
        self.assertTrue(next_job['snapshot']['keystone']['options']['capstone'])

    def test_on_override_and_every_third_cadence(self):
        state, job = self.f.queue(mode='extend', source_take_id=self.root['id'],
            keystone='every_third', keystone_options={'capstone': False, 'attention': True, 'context_noise': False},
            capstone_override='on')
        self.assertFalse(job['snapshot']['keystone']['applied'])
        self.assertTrue(job['snapshot']['keystone']['options']['capstone'])
        self.assertFalse(state['scenes'][0]['keystone_options']['capstone'])
        child = self.finalize(job)
        _, third = self.f.queue(mode='extend', source_take_id=child['id'], capstone_override='on')
        self.assertTrue(third['snapshot']['keystone']['applied'])
        self.assertEqual(third['snapshot']['keystone']['scene_segment_number'], 3)
        self.assertTrue(third['snapshot']['keystone']['options']['capstone'])

    def test_invalid_override_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Capstone override'):
            self.f.queue(mode='extend', source_take_id=self.root['id'], capstone_override='automatic')
