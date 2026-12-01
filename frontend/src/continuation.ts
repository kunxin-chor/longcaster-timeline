import {Settings,Configuration} from './types';

export type ContinuationMethod=NonNullable<Settings['continuation_method']>;
export type ContinuationOptions=Pick<Settings,'context'|'image_motion_frames'|'decode_edge_frames'|'continuation_protection'|'refine'|'keystone'|'keystone_options'|'audio_context'|'capstone_override'>;
export type HandoffSupport='pdd'|'unsupported'|'unknown';

export function handoffSupport(configuration:Configuration|null):HandoffSupport {
 const nodes=Object.values(configuration?.upstream||{}) as {class_type?:string;inputs?:Record<string,unknown>}[];
 if(nodes.some(node=>node.class_type==='LongCasterTimelineFastH3Omni'||node.class_type==='MMH3FastH3V2Model'))return 'unsupported';
 if(nodes.some(node=>node.class_type==='MiniMaxH3PDDAccApply'&&node.inputs?.enabled!==false))return 'pdd';
 return 'unknown';
}

function options(settings:Settings):ContinuationOptions {
 return {capstone_override:settings.capstone_override,audio_context:settings.audio_context,context:settings.context,image_motion_frames:settings.image_motion_frames,decode_edge_frames:settings.decode_edge_frames,
  keystone:settings.keystone,keystone_options:settings.keystone_options,continuation_protection:settings.continuation_protection,refine:settings.refine?{...settings.refine}:undefined};
}

export function applicableContinuation(settings:Settings):Settings {
 const next={...settings};
 const independent=!next.source_take_id&&next.mode!=='extend';
 if(independent)next.continuation_method='latent';
 if((next.continuation_method&&next.continuation_method!=='latent')||independent){
  next.capstone_override='inherit';next.audio_context='carry';next.context=0;next.decode_edge_frames=0;next.continuation_protection='off';next.keystone='off';
  next.refine={...next.refine,enabled:false,steps:next.refine?.steps||2};
 }else{
  next.context=next.context||39;next.image_motion_frames=0;
  if(next.refine?.mode==='noembryo_stats')next.refine={...next.refine,model:'received'};
 }
 if(next.continuation_method!=='last_frame'||next.profile!=='ref2va'||independent)next.image_motion_frames=0;
 return next;
}

export function changeContinuation(settings:Settings,method:ContinuationMethod,sourceProfile:Settings['profile']):Settings {
 const previous=settings.continuation_method||'latent';
 const saved={...settings.continuation_options,[previous]:options(settings)};
 const defaults:ContinuationOptions={context:method==='latent'?39:0,image_motion_frames:0,decode_edge_frames:0,
  capstone_override:'inherit',audio_context:'fresh',keystone:'every',keystone_options:{capstone:true,attention:true,context_noise:false},continuation_protection:'off',refine:{enabled:false,steps:2,mode:'h3_refine',model:'received'}};
 return applicableContinuation({...settings,...defaults,...saved[method],continuation_options:saved,continuation_method:method,
  profile:method==='video_reference'?'ref2va':method==='latent'?sourceProfile:settings.profile});
}


export type ContinuationPreset='steady'|'camera'|'plain'|'custom';
export function effectiveCapstone(settings:Settings):boolean {
 return settings.capstone_override==='on'||(settings.capstone_override!=='off'&&(settings.keystone_options?.capstone??settings.keystone!=='off'));
}
export function continuationPreset(settings:Settings):ContinuationPreset {
 if(settings.audio_context==='carry'||(settings.context||39)!==39||settings.continuation_protection&&settings.continuation_protection!=='off'||settings.refine?.enabled||settings.decode_edge_frames||settings.anti_burn?.mode==='on')return 'custom';
 const options=settings.keystone_options;
 if((settings.keystone||'off')==='off')return 'plain';
 if(settings.keystone!=='every'||!options?.attention||options.context_noise)return 'custom';
 return effectiveCapstone(settings)?'steady':'camera';
}
export function applyContinuationPreset(settings:Settings,preset:Exclude<ContinuationPreset,'custom'>):Settings {
 return {...settings,context:39,audio_context:'fresh',keystone:preset==='plain'?'off':'every',
  keystone_options:{capstone:settings.keystone_options?.capstone??true,attention:preset!=='plain',context_noise:false},
  capstone_override:preset==='steady'?'on':preset==='camera'?'off':'inherit',
  continuation_protection:'off',refine:{...settings.refine,enabled:false,steps:settings.refine?.steps||2},
  anti_burn:{mode:'off'},decode_edge_frames:0};
}
