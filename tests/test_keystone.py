import copy
import math
from pathlib import Path
import sys
import tempfile
from types import ModuleType, SimpleNamespace
import unittest
from unittest.mock import patch

import torch

from timeline_core.keystone import freeze, prepare, install, finish, validate
from timeline_core.store import Store, digest, uid, atomic_json, duration
from timeline_core.continuation_evidence import capture_context, check_context


class Joint:
    def __init__(self, parts): self.parts = list(parts)
    def unbind(self): return self.parts


def pack(parts):
    return torch.cat([p.reshape(p.shape[0], 1, -1) for p in parts], dim=-1), [p.shape for p in parts]


def unpack(value, shapes):
    result = []
    for shape in shapes:
        count = math.prod(shape[1:])
        result.append(value[..., :count].reshape(shape))
        value = value[..., count:]
    return result


class Model:
    def __init__(self): self.model_options = {}; self.wrappers = {}; self.object_patches = {}
    def clone(self): return copy.copy(self)
    def set_model_unet_function_wrapper(self, fn): self.model_options['model_function_wrapper'] = fn


class AnchorTests(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[1] / '.test-tmp'; root.mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=root); self.addCleanup(self.temp.cleanup)
        self.store = Store(self.temp.name, uid()); self.store.path.mkdir()
        path = self.store.asset('root.mmh3'); path.write_bytes(b'root')
        self.anchor = dict(id='root', latent_path='root.mmh3', latent_sha256=digest(path), latent_resource_id='resource', width=64, height=64)
        self.snap = dict(source=dict(id='previous', latent_sha256='predecessor-hash'), profile='ref2va', continuation_method='latent', plan=duration(5, 39))
        self.video = torch.randn(1, 2, 47, 2, 2); self.audio = torch.randn(1, 2, 2, 263)
        mask = torch.ones_like(self.video); mask[:, :, :12] = 0
        audio_mask = torch.ones_like(self.audio); audio_mask[..., :65] = 0
        self.latent = dict(samples=Joint((self.video, self.audio)), noise_mask=Joint((mask, audio_mask)))
        # Distinct index values detect selecting the wrong single-frame source.
        self.reference = dict(samples=Joint((torch.arange(37.).view(1, 1, 37, 1, 1).expand(1, 2, 37, 2, 2).clone(), self.audio)))
        self.api = SimpleNamespace(load_archive=lambda *a, **kw: None, validate_h3_continuation_compatibility=lambda c: None)
        comfy = ModuleType('comfy'); utils = ModuleType('comfy.utils'); utils.pack_latents = pack; utils.unpack_latents = unpack; comfy.utils = utils
        self.modules = patch.dict(sys.modules, {'comfy': comfy, 'comfy.utils': utils}); self.modules.start(); self.addCleanup(self.modules.stop)

    def prepared(self, mode='every', number=2):
        self.snap['keystone'] = freeze(mode, self.snap, self.anchor, number)
        with patch('timeline_core.engine.primary', return_value=(self.reference, {'id': 'resource'}, {})):
            return prepare(self.api, self.store, self.snap, self.latent)

    def test_cadence_independent_and_defaults(self):
        for mode in ('off', 'every', 'every_third'):
            for number in range(1, 11):
                snap = {**self.snap, 'source': self.snap['source'] if number > 1 else None}
                result = freeze(mode, snap, self.anchor, number)
                self.assertEqual(result['applied'], number > 1 and (mode == 'every' or mode == 'every_third' and number % 3 == 0))
        self.assertFalse(freeze(None, self.snap, None, 2)['applied'])
        with self.assertRaises(ValueError): freeze('sometimes', self.snap, self.anchor, 2)

    def test_reject_combinations_even_on_cadence_skip(self):
        for change in ({'profile': 'fl2va'}, {'continuation_method': 'last_frame'}, {'plan': duration(5, 90)},
                       {'continuation_protection': {'applied': True}}, {'refine': {'applied': True}},
                       {'anti_burn': {'applied': True}}, {'decode_edge': {'frames': 1}},
                       {'loras': [{'filename': 'h3_antiburn_universal_v1.safetensors'}]}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                freeze('every_third', {**self.snap, **change}, self.anchor, 2)

    def test_extraction_restore_shape_duration_audio_and_untouched_source(self):
        before = self.video.clone(); original_reference = self.reference['samples'].unbind()[0].clone()
        expected = capture_context(self.latent, {'video_context_steps': 12, 'audio_context_steps': 65})
        treated, state, report = self.prepared()
        self.assertEqual(report['capstone_source_index'], 35); self.assertEqual(report['capstone_source_frame'], 119)
        self.assertTrue(torch.all(treated['samples'].unbind()[0][:, :, :1] == 0))
        self.assertTrue(torch.all(state['capstone'] == 35))
        model = Model(); patched = install(model, state, report)
        self.assertEqual(model.model_options, {})
        self.model_call(patched, treated)
        restored = finish(treated, state, report)
        self.assertTrue(torch.equal(restored['samples'].unbind()[0], before))
        self.assertIs(restored['samples'].unbind()[1], self.audio)
        self.assertTrue(torch.equal(self.reference['samples'].unbind()[0], original_reference))
        self.assertTrue(check_context(restored, expected, {'video_context_steps': 12, 'audio_context_steps': 65})['passed'])
        self.assertEqual(self.snap['plan']['delivery'], {'start': 39, 'end': 158})
        self.assertEqual(self.snap['plan']['new_frames'], 119)
        self.assertTrue(report['restored']); self.assertTrue(report['capstone_removed'])

    def model_call(self, model, latent):
        parts = latent['samples'].unbind(); value, shapes = pack(parts)
        # Native H3 extra_conds rounds fractional token-grid mask labels up.
        mask = torch.ceil(latent['noise_mask'].unbind()[0][:, :1].float()*256)/256
        conditions = dict(latent_shapes=shapes, denoise_mask=mask, audio_denoise_mask=latent['noise_mask'].unbind()[1], minimax_payload={'refs': ['preserved']})
        def apply(x, t, **c):
            v, a = unpack(x, c['latent_shapes'])
            self.assertEqual(v.shape[2], 48)
            self.assertTrue(torch.all(v[:, :, -1:] == 35))
            self.assertTrue(torch.all(v[:, :, :1] == 0))
            self.assertTrue(torch.equal(a, parts[1]))
            self.assertTrue(torch.all(c['denoise_mask'][:, :, -1:] == 0))
            self.assertIs(c['audio_denoise_mask'], conditions['audio_denoise_mask'])
            self.assertIs(c['minimax_payload'], conditions['minimax_payload'])
            return x
        output = model.model_options['model_function_wrapper'](apply, dict(input=value, timestep=torch.tensor([.8]), c=conditions))
        self.assertTrue(torch.equal(output, value))
        self.assertEqual(conditions['latent_shapes'], shapes)
        self.assertEqual(conditions['denoise_mask'].shape[2], 47)
        return {**latent, 'samples': Joint(unpack(output, shapes))}

    def test_split_handoff_keystone_survives_both_phases_and_restores_once(self):
        # Exercise the real handoff implementation, including its clean masked
        # reference restoration, with phase model calls at the native boundary.
        from timeline_core.pdd_warmup import sample
        treated, state, report = self.prepared()
        base = install(Model(), state, report, 'base'); pdd = install(Model(), state, report, 'pdd')
        calls = []
        def execute(noise, model, sampler, sigmas, work):
            calls.append(noise)
            result = self.model_call(model, work)
            # Simulate inverse scaling at a nonzero sigma. The actual handoff
            # must recover the substituted clean head before PDD begins.
            if noise == 'noise': result['samples'] = Joint([p * .8 for p in result['samples'].unbind()])
            return (result, None)
        native = SimpleNamespace(BasicGuider=SimpleNamespace(execute=lambda m, c: (m,)),
            RandomNoise=SimpleNamespace(execute=lambda seed: ('noise',)), DisableNoise=SimpleNamespace(execute=lambda: ('disabled',)),
            SamplerCustomAdvanced=SimpleNamespace(execute=execute))
        warmup_report = {'base_calls': 1, 'pdd_calls': 1}
        with patch.dict(sys.modules, {'comfy_extras.nodes_custom_sampler': native}):
            # The core sampler is mocked; phase call accounting is seeded, while
            # masks, boundary reconstruction and anchor wrappers run unchanged.
            output = sample((base, pdd, torch.tensor([1., .8, 0]), 1), warmup_report, None, None, treated, 42)
        self.assertEqual(calls, ['noise', 'disabled'])
        self.assertFalse(report['restored'])
        restored = finish(output, state, report, ('base', 'pdd'))
        self.assertTrue(torch.equal(restored['samples'].unbind()[0][:, :, :1], self.video[:, :, :1]))
        self.assertEqual(report['model_calls'], {'base': 1, 'pdd': 1})

    def test_missing_hook_capstone_leak_and_changed_archive_fail(self):
        treated, state, report = self.prepared()
        with self.assertRaisesRegex(RuntimeError, 'never ran'): finish(treated, state, report)
        report['model_calls']['single'] = 1
        leaked = {**treated, 'samples': Joint((torch.cat((self.video, state['capstone']), dim=2), self.audio))}
        with self.assertRaisesRegex(RuntimeError, 'shape'): finish(leaked, state, report)
        self.store.asset('root.mmh3').write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, 'archive'): self.prepared()

    def test_missing_av_mask_and_existing_wrapper_fail(self):
        treated, state, report = self.prepared()
        model = Model(); model.model_options['model_function_wrapper'] = lambda *a: None
        with self.assertRaises(ValueError): install(model, state, report)
        model = Model(); model.wrappers = {'diffusion_model': {'unknown_cache': [lambda *a: None]}}
        with self.assertRaisesRegex(ValueError, 'unknown_cache'): install(model, state, report)
        patched = install(Model(), state, report)
        with self.assertRaisesRegex(RuntimeError, 'latent_shapes'):
            patched.model_options['model_function_wrapper'](None, dict(input=None, timestep=None, c={}))

    def test_plain_pdd_keeps_diffusion_wrapper_and_crops_capstone(self):
        from test_pdd_warmup import WarmupTests, Model as PddModel, KEY
        fixture = WarmupTests(); fixture.setUp(); self.addCleanup(fixture.doCleanups)
        treated, state, report = self.prepared()
        original = fixture.downstream.wrappers['diffusion_model'][KEY][0]
        def setter(model, fn): model.model_options['model_function_wrapper'] = fn
        with patch.object(PddModel, 'set_model_unet_function_wrapper', setter, create=True):
            patched = install(fixture.downstream, state, report)
        self.assertIs(patched.wrappers['diffusion_model'][KEY][0], original)
        self.assertNotIn('model_function_wrapper', fixture.downstream.model_options)
        self.model_call(patched, treated)
        restored = finish(treated, state, report)
        self.assertEqual(report['runtime_paths'], {'single': 'pdd_acc'})
        self.assertTrue(report['anchors_ran'])
        self.assertTrue(torch.equal(restored['samples'].unbind()[0], self.video))

    def test_real_warmup_preparation_retains_recognizable_pdd_hooks(self):
        from test_pdd_warmup import WarmupTests, Model as PddModel
        fixture = WarmupTests(); fixture.setUp(); self.addCleanup(fixture.doCleanups)
        prepared, _ = fixture.run_prepare()
        treated, state, report = self.prepared()
        def setter(model, fn): model.model_options['model_function_wrapper'] = fn
        with patch.object(PddModel, 'set_model_unet_function_wrapper', setter, create=True):
            base = install(prepared[0], state, report, 'base')
            pdd = install(prepared[1], state, report, 'pdd')
        self.model_call(base, treated); self.model_call(pdd, treated)
        finish(treated, state, report, ('base', 'pdd'))
        self.assertEqual(report['runtime_paths'], {'base': 'standard_ref2va', 'pdd': 'pdd_acc'})


class BindingTests(unittest.TestCase):
    def setUp(self):
        from test_core import StoreTests
        self.fixture = StoreTests(); self.fixture.setUp(); self.addCleanup(self.fixture.tearDown)
        self.f = self.fixture

    def finalize(self, job):
        take = self.f.finish(job); self.f.ready_preview(take); self.f.command('finalize', take_id=take['id']); return take

    def test_scene_inheritance_frozen_retry_and_replacement(self):
        _, job = self.f.queue(); root = self.finalize(job)
        _, child = self.f.queue(mode='extend', source_take_id=root['id'], keystone='every_third')
        snap = copy.deepcopy(child['snapshot'])
        self.assertFalse(snap['keystone']['applied'])
        self.assertEqual(snap['keystone']['anchor']['id'], root['id'])
        self.f.store.fail(child['id'], 'test failure')
        # Try to change policy on retry: first snapshot wins.
        _, retry = self.f.queue(mode='extend', segment_id=child['segment_id'], source_take_id=root['id'], keystone='every')
        self.assertEqual(retry['snapshot']['keystone'], snap['keystone'])
        child_take = self.finalize(retry)
        _, replacement = self.f.queue(mode='regenerate', segment_id=child_take['segment_id'], keystone='off')
        self.assertEqual(replacement['snapshot']['keystone'], snap['keystone'])
        self.assertEqual(replacement['snapshot']['source'], snap['source'])
        self.finalize(replacement)
        _, third = self.f.queue(mode='extend', source_take_id=self.f.store.load()['scenes'][0]['segments'][1]['active_output']['take_id'])
        self.assertTrue(third['snapshot']['keystone']['applied'])
        self.assertEqual(third['snapshot']['keystone']['scene_segment_number'], 3)
        self.assertEqual(third['snapshot']['keystone']['anchor']['latent_sha256'], root['latent_sha256'])

    def test_legacy_default_off_and_backend_conflict(self):
        _, job = self.f.queue(); root = self.finalize(job)
        with self.assertRaisesRegex(ValueError, 'requires'):
            self.f.queue(mode='extend', source_take_id=root['id'], keystone='every', decode_edge_frames=1)
        _, child = self.f.queue(mode='extend', source_take_id=root['id'])
        self.assertEqual(child['snapshot']['keystone']['mode'], 'off')
