import {Take} from './types';

export function TakeExecutionSummary({take}:{take:Take}){
 const receipt=take.receipt;
 const anchors=receipt.keystone;
 const active=anchors?.applied===true;
 const calls=anchors?.model_calls||{};
 const phases:string[]=anchors?.expected_phases||[];
 const attention=anchors?.attention;
 const expected=phases.reduce((sum,phase)=>sum+Number(calls[phase]||0),0);
 const verified=phases.reduce((sum,phase)=>sum+Number(attention?.verified_model_calls?.[phase]||0),0);
 const attentionPassed=phases.length>0&&phases.every(phase=>Number(calls[phase])>0&&attention?.verified_model_calls?.[phase]===calls[phase]);
 const hooksRan=phases.length>0&&phases.every(phase=>Number(calls[phase])>0);
 const skipped=anchors&&!active?'Not applied':null;
 const front=!anchors?'Not recorded':skipped||(anchors.restored===true&&hooksRan?'Restored ✓':'Not verified');
 const attentionStatus=!anchors?'Not recorded':skipped||(anchors.options?.attention===false||attention?.enabled===false?'Off':attentionPassed?`Ran ${verified}/${expected} ✓`:'Not verified');
 const capstone=!anchors?'Not recorded':skipped||(anchors.options?.capstone===false?'Off':anchors.capstone_removed===true&&hooksRan?'Ran; removed ✓':'Not verified');
 const protectedContext=receipt.continuation_check?.passed;
 const video=protectedContext===true?'Preserved ✓':protectedContext===false?'Check failed':!take.snapshot.source?'Independent start':'Not recorded';
 const audio=receipt.audio_context?.effective;
 const audioStatus=!take.snapshot.source?'Independent start':!audio?'Not recorded':audio.audio_context_mode==='fresh'&&audio.predecessor_audio_copied===false&&protectedContext===true?'Regenerated ✓':audio.audio_context_mode==='carry'&&protectedContext===true?'Carried ✓':'Not verified';
 return <section className="take-execution-summary" aria-label="Take execution summary">
  <h4>Execution checks</h4>
  <dl><dt>Keystone Front</dt><dd>{front}</dd><dt>Attention</dt><dd>{attentionStatus}</dd><dt>Capstone</dt><dd>{capstone}</dd><dt>Video context</dt><dd>{video}</dd><dt>Audio</dt><dd>{audioStatus}</dd></dl>
  <small>Execution checks confirm processing and preservation. Review picture and audio quality separately.</small>
  <details><summary>Sources and sampling phases</summary><pre>{JSON.stringify({capstone_override:take.snapshot.capstone_override,scene_anchor_options:take.snapshot.keystone_base_options,effective_anchor_options:anchors?.options,anchor:anchors?.anchor,motion_source:anchors?.motion_source,scene_segment:anchors?.scene_segment_number,cadence:anchors?.mode,front_source_index:anchors?.keystone_source_index,front_destination_index:anchors?.keystone_destination_index,capstone_source_index:anchors?.capstone_source_index,capstone_destination_index:anchors?.capstone_destination_index,phases,model_calls:calls,attention_verified_calls:attention?.verified_model_calls,head_restoration:anchors?.head_restoration,protected_context:receipt.continuation_check,audio},null,2)}</pre></details>
 </section>;
}
