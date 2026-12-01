import copy
import itertools
import sys
from types import ModuleType, SimpleNamespace
import unittest
from unittest.mock import patch

import torch
import torch.nn.functional as F

import test_keystone as fixtures
from test_keystone import Joint, Model, pack, unpack
from timeline_core.keystone import freeze, prepare, install, finish, options
from timeline_core.continuation_evidence import capture_context, check_context


class OptionTests(unittest.TestCase):
    def setUp(self):
        fixture=fixtures.AnchorTests();fixture.setUp();self.addCleanup(fixture.doCleanups)
        for name in ('store','anchor','snap','video','audio','latent','reference','api','model_call'):
            setattr(self,name,getattr(fixture,name))

    def prepared_options(self, **extras):
        self.snap['keystone'] = freeze('every', self.snap, self.anchor, 2, extras)
        with patch('timeline_core.engine.primary', return_value=(self.reference, {'id':'resource'}, {})):
            return prepare(self.api, self.store, self.snap, self.latent)

    def test_keystone_without_capstone_does_not_extend_model_or_saved_shape(self):
        treated, state, report = self.prepared_options()
        self.assertIsNone(state['capstone'])
        self.assertIsNone(report['capstone_source_index'])
        model = install(Model(), state, report)
        value, shapes = pack(treated['samples'].unbind())
        seen=[]
        def call(x,t,**c):
            seen.append(c['latent_shapes']); return x
        output=model.model_options['model_function_wrapper'](call,dict(input=value,timestep=None,c={
            'latent_shapes':shapes,'denoise_mask':treated['noise_mask'].unbind()[0][:,:1]}))
        self.assertEqual(seen,[shapes]); self.assertTrue(torch.equal(output,value))
        restored=finish(treated,state,report)
        self.assertTrue(torch.equal(restored['samples'].unbind()[0],self.video))
        self.assertFalse(report['capstone_removed'])

    def test_context_noise_ramp_restoration_and_fresh_audio_independence(self):
        self.snap['audio_context']={'mode':'fresh'}
        self.latent['noise_mask'].unbind()[1].fill_(1)
        reference=capture_context(self.latent,{'video_context_steps':12,'audio_context_steps':0})
        treated,state,report=self.prepared_options(context_noise=True,capstone=True)
        mask=treated['noise_mask'].unbind()[0]
        self.assertTrue(torch.allclose(mask[0,0,:12,0,0],torch.tensor([0,1,.9,.8,.7,.6,.5,.4,.3,.2,.1,0])))
        self.assertTrue(torch.all(self.latent['noise_mask'].unbind()[0][:,:,:12]==0))
        self.assertTrue(torch.all(treated['noise_mask'].unbind()[1]==1))
        self.model_call(install(Model(),state,report),treated)
        changed=treated['samples'].unbind()[0].clone();changed[:,:,1:12]+=42
        restored=finish({**treated,'samples':Joint((changed,self.audio))},state,report)
        self.assertTrue(torch.equal(restored['samples'].unbind()[0][:,:,:12],self.video[:,:,:12]))
        self.assertTrue(torch.all(restored['noise_mask'].unbind()[0][:,:,:12]==0))
        self.assertTrue(check_context(restored,reference,{'video_context_steps':12,'audio_context_steps':0})['passed'])
        self.assertTrue(report['context_noise']['restored'])
        self.assertEqual(report['audio'],'regenerated_full_sample')

    def test_options_validation_cadence_and_handoff_rejection(self):
        self.assertTrue(options()['capstone']) # historical combined policy
        self.assertEqual(options({}),dict(capstone=False,attention=False,context_noise=False))
        for value in ('yes',{'attention':1},{'unknown':True}):
            with self.assertRaises(ValueError): options(value)
        for values in itertools.product((False,True),repeat=3):
            extras=dict(zip(('capstone','attention','context_noise'),values))
            for number in (2,3):
                result=freeze('every_third',self.snap,self.anchor,number,extras)
                self.assertEqual(result['options'],extras)
                self.assertEqual(result['applied'],number==3)
        for number in (2,3):
            with self.assertRaisesRegex(ValueError,'binary AV masks'):
                freeze('every_third',{**self.snap,'pdd_warmup':{'mode':'auto'}},self.anchor,number,{'context_noise':True})

    def test_context_noise_native_h3_quantization_keeps_protected_zeros_exact(self):
        treated,state,report=self.prepared_options(context_noise=True,capstone=True)
        raw=treated['noise_mask'].unbind()[0][:,:1]
        expected=torch.ceil(raw.float()*256)/256
        self.assertTrue(torch.equal(state['video_mask'],expected))
        self.assertFalse(torch.equal(raw,expected))
        self.assertTrue(torch.equal(raw[:,:,0],expected[:,:,0]))
        self.assertTrue(torch.equal(raw[:,:,11],expected[:,:,11]))
        model=install(Model(),state,report)
        self.model_call(model,treated)
        value,shapes=pack(treated['samples'].unbind())
        broken=expected.clone();broken[:,:,0]=1/256
        with self.assertRaisesRegex(RuntimeError,'protected video mask'):
            model.model_options['model_function_wrapper'](None,dict(input=value,timestep=None,c={
                'latent_shapes':shapes,'denoise_mask':broken}))
        restored=finish(treated,state,report)
        self.assertTrue(torch.equal(restored['samples'].unbind()[0][:,:,:12],self.video[:,:,:12]))

    def test_attention_must_run_on_all_blocks_and_all_phases(self):
        treated,state,report=self.prepared_options(attention=True)
        report['model_calls']={'base':8,'pdd':2}
        with self.assertRaisesRegex(RuntimeError,'Attention.*never ran'):
            finish(treated,state,report,('base','pdd'))
        blocks=report['attention']['blocks']
        report['attention']['block_calls']={'base':{str(b):8 for b in blocks},'pdd':{str(b):2 for b in blocks[:-1]}}
        with self.assertRaisesRegex(RuntimeError,'Attention.*never ran'):
            finish(treated,state,report,('base','pdd'))
        report['attention']['block_calls']['pdd'][str(blocks[-1])]=2
        with self.assertRaisesRegex(RuntimeError,'every model call'):
            finish(treated,state,report,('base','pdd'))
        report['attention']['verified_model_calls']={'base':8,'pdd':2}
        finish(treated,state,report,('base','pdd'))

    @torch.no_grad()
    def test_actual_upstream_attention_hooks_rebalance_only_anchor_context_share(self):
        # Execute the vendored attention forwards and diffusion wrapper against
        # tiny CPU tensors, with Comfy's attention backend represented by SDPA.
        comfy=sys.modules['comfy']
        modules={}
        for name in ('comfy.ldm','comfy.ldm.modules','comfy.ldm.modules.attention',
                     'comfy.model_management','comfy.patcher_extension','comfy.quant_ops'):
            module=ModuleType(name);modules[name]=module
            parent,_,attr=name.rpartition('.')
            setattr(modules.get(parent,sys.modules.get(parent)),attr,module)
        def optimized(q,k,v,heads,**kwargs):
            return F.scaled_dot_product_attention(q,k,v).transpose(1,2).flatten(2)
        modules['comfy.ldm.modules.attention'].optimized_attention=optimized
        modules['comfy.patcher_extension'].WrappersMP=SimpleNamespace(DIFFUSION_MODEL='diffusion_model')
        class Attention(torch.nn.Module):
            def __init__(self):
                super().__init__();self.heads=2;self.head_dim=4
                self.qkv_proj=torch.nn.Linear(8,24,bias=False)
                self.q_norm=self.k_norm=self.out_proj=torch.nn.Identity()
            def forward(self,*args,**kwargs): raise AssertionError('Selected attention hook was bypassed')
        class AttentionModel(Model):
            def __init__(self):
                super().__init__();self.blocks=[SimpleNamespace(attn=Attention()) for _ in range(48)]
            def clone(self):
                result=copy.copy(self);result.object_patches=dict(self.object_patches)
                result.wrappers=copy.deepcopy(self.wrappers);return result
            def get_model_object(self,name):
                return SimpleNamespace(blocks=self.blocks)
            def add_object_patch(self,key,fn):self.object_patches[key]=fn
            def add_wrapper_with_key(self,kind,key,fn):self.wrappers.setdefault(kind,{})[key]=[fn]
        treated,state,report=self.prepared_options(attention=True,context_noise=True,capstone=True)
        with patch.dict(sys.modules,modules):
            model=AttentionModel();patched=install(model,state,report)
            self.assertFalse(model.object_patches);self.assertFalse(model.wrappers)
            wrapper=patched.wrappers['diffusion_model']['geiru_keystone_balance'][0]
            v=torch.cat((treated['samples'].unbind()[0],state['capstone']),dim=2)
            mask=torch.cat((treated['noise_mask'].unbind()[0][:,:1],torch.zeros(1,1,1,2,2)),dim=2)
            x=torch.randn(51,8) # 48 video rows plus three untouched text/audio rows
            topts={}
            def executor(parts,t,context,transformer_options,**kwargs):
                transformer_options['minimax_h3_layout']=SimpleNamespace(seq_len=51,segments=[(0,48,'video'),(48,51,'audio')])
                for b in report['attention']['blocks']:
                    attn=model.blocks[b].attn
                    out=patched.object_patches[f'diffusion_model.blocks.{b}.attn.forward'](x,transformer_options=transformer_options)
                    # Direct softmax is an independent numerical oracle.
                    q,k,val=attn.qkv_proj(x).split(8,dim=-1)
                    q,k,val=[a.reshape(51,2,4).transpose(0,1) for a in (q,k,val)]
                    weights=torch.softmax(q@k.transpose(-1,-2)/2,dim=-1)
                    key=transformer_options['geiru_keystone_balance']['key']
                    ctx=transformer_options['geiru_keystone_balance']['ctx']
                    ki=torch.nonzero(key).flatten();ci=torch.nonzero(ctx).flatten()
                    pk=weights[:,:,ki].sum(-1,keepdim=True);pc=weights[:,:,ci].sum(-1,keepdim=True)
                    newpk=(pk+pc)*20*pk/(20*pk+pc)
                    adjusted=weights.clone()
                    adjusted[:,:,ki]*=newpk/pk
                    adjusted[:,:,ci]*=(pk+pc-newpk)/pc
                    oracle=(adjusted@val).transpose(0,1).reshape(51,8)
                    self.assertTrue(torch.allclose(out,oracle,atol=2e-6,rtol=2e-5))
                return parts
            wrapper(executor,[v,self.audio],None,None,topts,denoise_mask=mask)
            self.assertEqual(set(report['attention']['block_calls']['single']),set(map(str,report['attention']['blocks'])))


class OptionBindingTests(unittest.TestCase):
    def setUp(self):
        self.fixture=fixtures.BindingTests();self.fixture.setUp();self.addCleanup(self.fixture.doCleanups)
        self.f=self.fixture.f

    def finalize(self,job):
        return self.fixture.finalize(job)

    def test_options_inherit_and_retry_keeps_frozen_selection(self):
        _,job=self.f.queue();root=self.finalize(job)
        extras=dict(capstone=False,attention=True,context_noise=False)
        _,child=self.f.queue(mode='extend',source_take_id=root['id'],keystone='every',keystone_options=extras)
        self.f.store.fail(child['id'],'test')
        _,retry=self.f.queue(mode='extend',segment_id=child['segment_id'],source_take_id=root['id'],keystone='off',keystone_options={})
        self.assertEqual(retry['snapshot']['keystone'],child['snapshot']['keystone'])
        childtake=self.finalize(retry)
        _,third=self.f.queue(mode='extend',source_take_id=childtake['id'])
        self.assertEqual(third['snapshot']['keystone']['options'],extras)
        self.assertEqual(third['snapshot']['keystone']['anchor']['id'],root['id'])
