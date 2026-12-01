"""Execute marked-latent -> model wrappers -> guider sampling for all paths.

The tensors and denoiser are tiny CPU stand-ins; the actual Geiru attention
forwards, LongCaster path selection, PDD recovery/handoff and restoration run.
These tests establish wiring, not learned-model visual acceptance.
"""
import copy
import sys
from types import ModuleType, SimpleNamespace
import unittest
from unittest.mock import patch

import torch
import torch.nn.functional as F

import test_keystone as anchors
import test_pdd_warmup as pdd
from timeline_core import keystone
from timeline_core.continuation_evidence import capture_context, check_context


class Attention(torch.nn.Module):
    def __init__(self):
        super().__init__();self.heads=2;self.head_dim=4
        self.qkv_proj=torch.nn.Linear(8,24,bias=False)
        self.q_norm=self.k_norm=self.out_proj=torch.nn.Identity()
    def forward(self,x,**kwargs):
        q,k,v=[a.reshape(-1,2,4).transpose(0,1).unsqueeze(0) for a in self.qkv_proj(x).split(8,-1)]
        return F.scaled_dot_product_attention(q,k,v).transpose(1,2).reshape(-1,8)


class Model(pdd.Model):
    def get_model_object(self,path):
        return SimpleNamespace(blocks=self.blocks) if path=='diffusion_model' else super().get_model_object(path)
    def add_object_patch(self,key,fn):self.object_patches[key]=fn
    def set_model_unet_function_wrapper(self,fn):self.model_options['model_function_wrapper']=fn


class SamplingPathTests(unittest.TestCase):
    def setUp(self):
        self.anchor=anchors.AnchorTests();self.anchor.setUp();self.addCleanup(self.anchor.doCleanups)
        self.pdd=pdd.WarmupTests();self.pdd.setUp();self.addCleanup(self.pdd.doCleanups)
        blocks=[SimpleNamespace(attn=Attention()) for _ in range(48)]
        for model in (self.pdd.base,self.pdd.pdd,self.pdd.downstream):
            model.__class__=Model;model.blocks=blocks
        modules={}
        for name in ('comfy.ldm','comfy.ldm.modules','comfy.ldm.modules.attention',
                     'comfy.model_management','comfy.patcher_extension','comfy.quant_ops'):
            module=ModuleType(name);modules[name]=module
            parent,_,attr=name.rpartition('.')
            setattr(modules.get(parent,sys.modules.get(parent)),attr,module)
        modules['comfy.ldm.modules.attention'].optimized_attention=lambda q,k,v,h,**kw:F.scaled_dot_product_attention(q,k,v).transpose(1,2).flatten(2)
        modules['comfy.patcher_extension'].WrappersMP=SimpleNamespace(DIFFUSION_MODEL='diffusion_model')
        stub=patch.dict(sys.modules,modules);stub.start();self.addCleanup(stub.stop)
        self.rows=torch.randn(50,8)

    @torch.no_grad()
    def run_path(self,path,enabled,audio_mode='carry',bypass=None):
        f=self.anchor
        snap={**f.snap,'audio_context':{'mode':audio_mode}}
        snap['keystone']=keystone.freeze('every',snap,f.anchor,2,{'attention':enabled,'capstone':False,'context_noise':False})
        latent={**f.latent}
        if audio_mode=='fresh':
            latent['samples']=anchors.Joint((f.video,torch.zeros_like(f.audio)))
            latent['noise_mask']=anchors.Joint((latent['noise_mask'].unbind()[0],torch.ones_like(f.audio)))
            latent['longcaster_audio_context']='fresh'
        evidence=capture_context(latent,{'video_context_steps':12,'audio_context_steps':65 if audio_mode=='carry' else 0})
        with patch('timeline_core.engine.primary',return_value=(f.reference,{'id':'resource'},{})):
            marked,state,report=keystone.prepare(f.api,f.store,snap,latent)
        self.assertEqual(marked['clown_keyframe_slots'],[0])
        self.assertIs(state['marked_latent'],marked)
        source=self.pdd.base if path=='standard' else self.pdd.downstream
        original_patches={key:list(value) for key,value in source.patches.items()}
        original_options=dict(source.model_options)
        sigmas=torch.tensor([1.,.9,.5,.2,0.]) if path=='standard' else self.pdd.sigmas
        warmup,warmup_report=self.pdd.run_prepare() if path=='handoff' else (None,None)
        selected=warmup[0] if warmup is not None else source
        original_schedule=warmup[2] if warmup is not None else sigmas
        saved_schedule=original_schedule.clone()
        selected,warmup=keystone.install_sampling_models(selected,warmup,state,report)
        phases=['base','pdd'] if path=='handoff' else ['single']
        self.assertEqual(report['expected_phases'],phases)
        self.assertEqual(report['sampling_path'],{'standard':'standard_ref2va','pdd':'pdd_acc','handoff':'base_to_pdd'}[path])
        self.assertIs(warmup[2] if warmup is not None else sigmas,original_schedule)
        guider_models=[];schedules=[];calls={};sampler=object();conditioning=object()

        def guider(model,positive):
            self.assertIs(positive,conditioning);guider_models.append(model);return (model,)

        def sample(noise,model,selected_sampler,schedule,work):
            self.assertIs(selected_sampler,sampler);schedules.append(schedule.clone())
            phase=phases[len(schedules)-1]
            self.assertFalse(report['restored'])
            self.assertTrue(torch.all(work['samples'].unbind()[0][:,:,:1]==0))
            self.assertTrue(torch.equal(work['noise_mask'].unbind()[1],marked['noise_mask'].unbind()[1]))
            if path!='standard' and phase!='base':
                self.assertIs(model.object_patches[pdd.HEAD],self.pdd.downstream.object_patches[pdd.HEAD])
                self.assertEqual(model.patches,original_patches)
            parts=list(work['samples'].unbind())
            for sigma in schedule[:-1]:
                calls[phase]=calls.get(phase,0)+1
                value,shapes=anchors.pack(parts)
                def apply(value,timestep,**c):
                    v,a=anchors.unpack(value,c['latent_shapes'])
                    self.assertEqual(v.shape[2],47) # Capstone off
                    self.assertTrue(torch.all(v[:,:,:1]==0))
                    opts={}
                    def terminal(x,t,context,transformer_options,**kwargs):
                        transformer_options['minimax_h3_layout']=SimpleNamespace(seq_len=50,segments=[(0,47,'video'),(47,50,'audio')])
                        for b in report['attention']['blocks']:
                            if bypass==(phase,calls[phase],b):continue
                            attn=model.blocks[b].attn
                            fn=model.object_patches.get(f'diffusion_model.blocks.{b}.attn.forward',attn.forward)
                            fn(self.rows,transformer_options=transformer_options)
                        return x
                    execute=terminal
                    callbacks=[fn for group in model.wrappers.values() for functions in group.values() for fn in functions]
                    for callback in reversed(callbacks):
                        next_fn=execute
                        execute=lambda *args,_cb=callback,_next=next_fn,**kw:_cb(_next,*args,**kw)
                    execute([v,a],timestep,None,opts,denoise_mask=c['denoise_mask'])
                    return value
                output=model.model_options['model_function_wrapper'](apply,dict(input=value,timestep=sigma.reshape(1)*1000,c={
                    'latent_shapes':shapes,'denoise_mask':work['noise_mask'].unbind()[0][:,:1]}))
                parts=anchors.unpack(output,shapes)
            if float(schedule[-1])>0:
                parts=[p*.8 for p in parts] # public sampler's nonzero-sigma inverse scaling
            return ({**work,'samples':anchors.Joint(parts)},None)

        native=SimpleNamespace(BasicGuider=SimpleNamespace(execute=guider),
            RandomNoise=SimpleNamespace(execute=lambda seed:('noise',)),DisableNoise=SimpleNamespace(execute=lambda:('disabled',)),
            SamplerCustomAdvanced=SimpleNamespace(execute=sample))
        with patch.dict(sys.modules,{'comfy_extras.nodes_custom_sampler':native}):
            if warmup is not None:
                output=pdd.sample(warmup,warmup_report,conditioning,sampler,marked,42)
            else:
                output=sample('noise',guider(selected,conditioning)[0],sampler,sigmas,marked)[0]
        self.assertEqual(len(guider_models),len(phases))
        if path=='handoff':
            self.assertEqual(calls,{'base':8,'pdd':2})
            self.assertEqual([s.tolist() for s in schedules],[saved_schedule[:9].tolist(),saved_schedule[8:].tolist()])
            if audio_mode=='fresh':self.assertEqual(warmup_report['audio_restored_values'],0)
        else:
            self.assertTrue(torch.equal(schedules[0],saved_schedule))
        restored=keystone.finish(output,state,report,phases)
        self.assertTrue(torch.equal(restored['samples'].unbind()[0][:,:,:12],f.video[:,:,:12]))
        self.assertTrue(check_context(restored,evidence,{'video_context_steps':12,'audio_context_steps':65 if audio_mode=='carry' else 0})['passed'])
        self.assertNotIn('clown_keyframe_slots',restored)
        self.assertEqual(report['head_restoration']['after_phases'],phases)
        self.assertEqual(report['model_calls'],calls)
        self.assertEqual(report['attention']['verified_model_calls'],calls if enabled else {})
        self.assertEqual(source.patches,original_patches);self.assertEqual(source.model_options,original_options)
        self.assertTrue(torch.equal(original_schedule,saved_schedule))
        return report

    def test_off_on_each_actual_path_with_carry_and_fresh_audio(self):
        for path in ('standard','pdd','handoff'):
            for mode in ('carry','fresh'):
                for enabled in (False,True):
                    with self.subTest(path=path,audio=mode,attention=enabled):self.run_path(path,enabled,mode)

    def test_bypassed_late_call_or_handoff_phase_fails_visibly(self):
        for path,phase,call in (('standard','single',4),('pdd','single',8),('handoff','base',8),('handoff','pdd',2)):
            with self.subTest(path=path,phase=phase),self.assertRaisesRegex(RuntimeError,f'hook bypassed in phase {phase}'):
                self.run_path(path,True,bypass=(phase,call,47))
